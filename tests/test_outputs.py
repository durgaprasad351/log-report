import json
import re
from collections import Counter
from pathlib import Path


REPORT = Path("/app/report.json")
LOG = Path("/app/access.log")
EXPECTED_KEYS = {"total_requests", "unique_ips", "top_path"}


def expected_report():
    paths = Counter()
    ips = set()
    total = 0
    request = re.compile(r'^\S+ \S+ \S+ \[[^]]+\] "\S+ (\S+) HTTP/[^\"]+" \d{3} \S+$')

    for raw_line in LOG.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        match = request.fullmatch(line)
        assert match is not None, f"invalid fixture log record: {line!r}"
        total += 1
        ips.add(line.split(maxsplit=1)[0])
        paths[match.group(1)] += 1

    assert paths, "fixture contains no requests"
    top_count = max(paths.values())
    top_paths = sorted(path for path, count in paths.items() if count == top_count)
    assert len(top_paths) == 1, "fixture must have one unambiguous top path"
    return {
        "total_requests": total,
        "unique_ips": len(ips),
        "top_path": top_paths[0],
    }


def load_report():
    assert REPORT.is_file(), "/app/report.json does not exist"
    try:
        value = json.loads(REPORT.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise AssertionError(f"report is not valid UTF-8 JSON: {exc}") from exc
    assert isinstance(value, dict), "report must be a JSON object"
    return value


def test_criterion_1_report_exists_and_is_json_object():
    """Success criterion 1: report.json exists and is a valid JSON object."""
    load_report()


def test_criterion_2_report_has_exact_keys():
    """Success criterion 2: the report object has exactly the specified keys."""
    report = load_report()
    assert set(report) == EXPECTED_KEYS, (
        f"expected exactly {sorted(EXPECTED_KEYS)}, got {sorted(report)}"
    )


def test_criterion_3_request_and_client_counts_are_correct():
    """Success criterion 3: request and distinct-client counts are exact integers."""
    report = load_report()
    expected = expected_report()
    for key in ("total_requests", "unique_ips"):
        value = report.get(key)
        assert type(value) is int, (
            f"{key} must be an integer, got {type(value).__name__}"
        )
        assert value == expected[key], f"{key}: expected {expected[key]}, got {value}"


def test_criterion_4_top_path_is_correct():
    """Success criterion 4: top_path is the most frequent request path string."""
    report = load_report()
    expected = expected_report()["top_path"]
    value = report.get("top_path")
    assert isinstance(value, str), (
        f"top_path must be a string, got {type(value).__name__}"
    )
    assert value == expected, f"top_path: expected {expected!r}, got {value!r}"
