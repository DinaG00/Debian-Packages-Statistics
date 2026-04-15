# Debian Package Contents Analyzer

A Python CLI tool to analyze Debian Contents files and show the top packages with the most files for a given architecture.

---

## Description

This tool downloads the Debian "Contents" file for a specified architecture (e.g., `amd64`, `arm64`, `i386`), counts how many files belong to each package, and outputs the top 10 packages with the most files.  

It is designed to be memory-efficient by **streaming the gzip file line by line** instead of downloading the whole file at once. The tool also includes error handling for network issues and corrupted gzip files.

---

## Thought Process and Approach

The goal of this project was to build a CLI tool that efficiently processes Debian Contents files and extracts useful statistics.

I approached the problem by breaking it down into smaller steps:
- Constructing the correct URL for the desired architecture
- Streaming and decompressing the gzip file to handle large data efficiently
- Parsing each line to extract package information
- Counting the number of files per package
- Sorting and displaying the top 10 packages

Special attention was given to performance by streaming the file instead of loading it entirely into memory. I also focused on writing clean, maintainable code with proper structure, docstrings, and error handling.

---

## Requirements

- Python 3.9+
- [Typer](https://typer.tiangolo.com/) for CLI handling
- [Requests](https://requests.readthedocs.io/) for HTTP requests

---

## Usage

Run the script from the command line:

```bash
python package_statistics.py stats amd64
```
Example output:
```bash
Processing architecture amd64
 1.   devel/piglit                                       54424
 2.   math/acl2-books                                    20287
 3.   science/esys-particle                              18127
 4.   libdevel/libboost1.88-dev                          16001
 ...
```

---

## Implementation

- The script builds the URL for the Debian Contents file based on the given architecture.
- It streams and decompresses the gzip file line by line to avoid loading large files into memory.
- Each line is parsed to count which packages contain which files.
- The top 10 packages by file count are then displayed.
- Errors such as HTTP issues or corrupted gzip files are handled.

---

## Code Quality and Tooling

To ensure the code is clean, consistent, and maintainable, I used several standard Python development tools:

- **black** – for automatic code formatting
- **flake8** – for linting and style checks
- **pydocstyle** – for enforcing proper docstring conventions
- **pytest** – for writing and running tests

---
