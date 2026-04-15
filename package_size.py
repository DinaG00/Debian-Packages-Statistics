import typer
import requests
import gzip

app = typer.Typer()

BASE_URL = "http://archive.ubuntu.com/ubuntu/dists/jammy"
#build URL dynamically
def build_url(section: str) -> str:
    return(f"{BASE_URL}/{section}/binary-amd64/Packages.gz")

#download+stream+decompress
def stream_packages(url: str):
    response = requests.get(url, stream=True)
    response.raise_for_status()

    with gzip.GzipFile(fileobj=response.raw) as f:
        for line in f:
            yield line.decode("utf-8", errors="ignore")

#create dictionary with all packages and their corresponding size
def parse_packages(lines):
    packages = {}
    current_package = None
    current_size = None

    for line in lines:
        line = line.strip()

        if not line:
            if current_package and current_size:
                packages[current_package] = int(current_size)

            current_package = None
            current_size = None
            continue

        if line.startswith("Package:"):
            current_package = line.split(":",1)[1].strip()

        elif line.startswith("Installed-Size:"):
            current_size = int(line.split(":",1)[1].strip())

    return packages

#sort and return top 10 packages with their corresponding size
def top_packages(packages: dict[str, int], limit: int = 10):
    return sorted(packages.items(), key = lambda x: x[1], reverse = True)[:limit]

#print the packages and their size as a table
def print_results(results):
    for name, size in results:
        print(f"{name:<40} {size}")

#typer command

@app.command()
def stats(section: str):
    typer.echo(f"Processing section: {section}")

    url = build_url(section)

    try:
        lines = stream_packages(url)
        packages = parse_packages(lines)
        results = top_packages(packages)

        print_results(results)

    except requests.RequestException as e:
        typer.echo(f"Download error: {e}")
        raise typer.Exit(1)


if __name__=="__main__":
    app()