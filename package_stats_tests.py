from package_stats import count_files, top_packages


def test_count_files_single_package():
    lines = [
        "usr/bin/ls coreutils",
        "usr/bin/cp coreutils",
    ]

    result = count_files(lines)

    assert result["coreutils"] == 2


def test_count_files_multiple_packages():
    lines = [
        "usr/bin/python3 python3.11,python3-minimal",
    ]

    result = count_files(lines)

    assert result["python3.11"] == 1
    assert result["python3-minimal"] == 1


def test_count_files_ignores_empty_lines():
    lines = [
        "",
        "   ",
        "usr/bin/bash bash",
    ]

    result = count_files(lines)

    assert result["bash"] == 1


def test_top_packages_limit():
    data = {
        "a": 5,
        "b": 10,
        "c": 3,
    }

    result = top_packages(data, limit=2)

    assert result == [("b", 10), ("a", 5)]