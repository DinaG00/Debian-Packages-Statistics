"""
A CLI tool to analyze Debian Contents files.

Given an architecture, it downloads the Contents file,
counts how many files belong to each package, and prints the top 10 packages
with the most files.
"""

import gzip
from collections import defaultdict

import requests
import typer

app = typer.Typer()

# base URL for Debian mirror
BASE_URL = "http://ftp.uk.debian.org/debian/dists/stable/main"


def build_url(architecture: str) -> str:
    """
    Construct the URL for the Contents file for a given architecture.

    Args:
        architecture (str): Architecture name.

    Returns:
        str: Full URL to the Contents.gz file.
    """
    return f"{BASE_URL}/Contents-{architecture}.gz"


def stream_contents(url: str):
    """
    Stream a gzip-compressed file and read it line by line.

    Each line is returned as a normal string (UTF-8).

    Any weird or invalid characters are skipped.

    Raises an error if the download fails or the gzip file is corrupted.
    """
    with requests.get(url, stream=True, timeout=30) as response:
        # turning HTTP errors into exceptions.
        response.raise_for_status()
        try:
            with gzip.GzipFile(fileobj=response.raw) as f:
                for line in f:
                    # decoding line-by-line
                    yield line.decode("utf-8", errors="ignore")
        except (gzip.BadGzipFile, OSError) as e:
            # covering bad gzip data
            raise RuntimeError(f"Failed to decompress gzip contents: {e}") from e


def count_files(lines):
    """
    Count how many files belong to each package.

    We read each line, find the packages associated with that file, and count them.

    Return a dictionary: package name, number of files.
    """
    package_counts = defaultdict(int)

    for line in lines:
        line = line.strip()
        if not line:
            continue  # skip empty lines

        parts = line.split()
        if len(parts) < 2:
            continue  # skip incomplete lines

        packages = parts[-1].split(",")
        for pkg in packages:
            package_counts[pkg] += 1

    return package_counts


def top_packages(package_counts, limit: int = 10):
    """
    Return the top packages with the most files.

    Sort the packages by file count in descending order and return the top N.
    """
    return sorted(package_counts.items(), key=lambda x: x[1], reverse=True)[:limit]


def print_results(results):
    """Print the top packages in a table format."""
    i = 1
    for package, count in results:
        print(f"{i:>2}.   {package:<50} {count}")
        i+=1


@app.command()
def stats(architecture: str):
    """
    This is the main CPI command.

    Full pipeline:
        1. Downloads the appropriate Contents.gz file from the Debian mirror
        2. Streams and decompresses it line by line
        3. Counts how many files belong to each package
        4. Prints the top 10 packages with the most files
    """
    typer.echo(f"Processing architecture {architecture}")
    url = build_url(architecture)

    try:
        lines = stream_contents(url)
        package_count = count_files(lines)
        results = top_packages(package_count)
        print_results(results)
    except requests.Timeout:
        typer.echo("Error: download timed out", err=True)
        raise typer.Exit(2)
    except requests.RequestException:
        typer.echo("Error: failed to download the file", err=True)
        raise typer.Exit(2)
    except RuntimeError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(3)


if __name__ == "__main__":
    app()
