import typer
import requests
import gzip
from collections import defaultdict

app = typer.Typer()

BASE_URL = "http://ftp.uk.debian.org/debian/dists/stable/main"


def build_url(architecture: str) -> str:
    return (f"{BASE_URL}/Contents-{architecture}.gz")


def stream_contents(url: str):
    headers = {"User-Agent": "pack_counts3/1.0"}
    with requests.get(url, stream=True, timeout=30, headers=headers) as response:
        response.raise_for_status()
        try:
            with gzip.GzipFile(fileobj=response.raw) as f:
                for line in f:
                    yield line.decode("utf-8", errors="ignore")
        except (gzip.BadGzipFile, OSError) as e:
            raise RuntimeError(f"Failed to decompress gzip contents: {e}") from e


def count_files(lines):
    package_counts = defaultdict(int)

    for line in lines:
        line = line.strip()
        if not line:
            continue

        parts = line.split()
        if len(parts) < 2:
            continue

        packages = parts[-1].split(",")
        for pkg in packages:
            package_counts[pkg] += 1

    return package_counts


def top_packages(package_counts, limit: int = 10):
    return sorted(package_counts.items(), key=lambda x: x[1], reverse=True)[:limit]


def print_results(results):
    for package, count in results:
        print(f"{package:<50} {count}")


@app.command()
def stats(architecture: str):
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
        typer.echo("Error: failed to download Contents file", err=True)
        raise typer.Exit(2)
    except RuntimeError as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(3)


if __name__ == "__main__":
    app()

