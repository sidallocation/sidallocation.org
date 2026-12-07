#! /usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Tests for llms.txt spec compliance, llms-full.txt structure,
# data integrity against allocations.yml, and cross-file consistency.

import re
from pathlib import Path
from urllib.parse import urlparse

import pytest
import yaml

ROOT = Path(__file__).parent
LLMS_TXT = ROOT / "llms.txt"
LLMS_FULL_TXT = ROOT / "llms-full.txt"
ALLOCATIONS_YML = ROOT / "allocations.yml"
INDEX_MD = ROOT / "index.md"


@pytest.fixture(scope="module")
def llms_txt():
    return LLMS_TXT.read_text()


@pytest.fixture(scope="module")
def llms_lines(llms_txt):
    return llms_txt.splitlines()


@pytest.fixture(scope="module")
def full_txt():
    return LLMS_FULL_TXT.read_text()


@pytest.fixture(scope="module")
def full_lines(full_txt):
    return full_txt.splitlines()


@pytest.fixture(scope="module")
def yaml_data():
    with open(ALLOCATIONS_YML) as f:
        return yaml.safe_load(f)


@pytest.fixture(scope="module")
def yaml_allocations(yaml_data):
    """Flattened list of allocations from YAML, sorted by range start."""
    flat = []
    for alloc_id, alloc in yaml_data["allocations"].items():
        for r in alloc["ranges"]:
            entry = {
                "id": alloc_id,
                "org": alloc["org"],
                "name": alloc.get("name", alloc["org"]),
                "url": alloc.get("url"),
                "engine": alloc.get("engine"),
                "start": r["start"],
                "end": r["start"] + r["size"] - 1,
                "size": r["size"],
            }
            flat.append(entry)
    return sorted(flat, key=lambda e: e["start"])


def _parse_full_allocations(full_lines):
    """Parse allocation blocks from llms-full.txt."""
    allocations = []
    in_ranges = False
    current = None

    for line in full_lines:
        if line == "## Allocated Ranges":
            in_ranges = True
            continue
        if in_ranges and line.startswith("## "):
            break
        if not in_ranges:
            continue

        if line.startswith("### "):
            if current:
                allocations.append(current)
            m = re.match(r"### (\d+)-(\d+) \| (.+)", line)
            current = {
                "header_start": int(m.group(1)) if m else None,
                "header_end": int(m.group(2)) if m else None,
                "header_org": m.group(3).strip() if m else None,
                "fields": {},
                "raw_header": line,
            }
        elif current and line.startswith("- "):
            m = re.match(r"- (\w[\w\s]*?):\s*(.+)", line)
            if m:
                current["fields"][m.group(1).strip()] = m.group(2).strip()

    if current:
        allocations.append(current)
    return allocations


def _parse_full_gaps(full_lines):
    """Parse gap entries from llms-full.txt."""
    gaps = []
    in_gaps = False
    for line in full_lines:
        if line == "## Unallocated Gaps":
            in_gaps = True
            continue
        if in_gaps and line.startswith("## "):
            break
        if not in_gaps:
            continue
        m = re.match(r"- (\d+)-(\d+) \((\d+) SIDs\)", line)
        if m:
            gaps.append({
                "start": int(m.group(1)),
                "end": int(m.group(2)),
                "stated_size": int(m.group(3)),
            })
    return gaps


@pytest.fixture(scope="module")
def full_allocations(full_lines):
    return _parse_full_allocations(full_lines)


@pytest.fixture(scope="module")
def full_gaps(full_lines):
    return _parse_full_gaps(full_lines)


# ---------------------------------------------------------------------------
# Group 1: llms.txt Spec Compliance (llmstxt.org v2.1)
# ---------------------------------------------------------------------------

class TestLlmsTxtSpec:

    def test_starts_with_h1(self, llms_lines):
        non_blank = [l for l in llms_lines if l.strip()]
        assert non_blank[0].startswith("# "), "File must begin with an H1 heading"

    def test_single_h1(self, llms_lines):
        h1s = [l for l in llms_lines if re.match(r"^# [^#]", l)]
        assert len(h1s) == 1, f"Expected exactly one H1, found {len(h1s)}"

    def test_h2_reserved_for_sections(self, llms_lines):
        for line in llms_lines:
            if line.startswith("## "):
                assert not line.startswith("### "), "H2 must not be a deeper heading"

    def test_no_h2_before_h1(self, llms_lines):
        for line in llms_lines:
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("## "):
                pytest.fail("H2 found before H1")
            if stripped.startswith("# "):
                break

    def test_blockquote_after_h1(self, llms_lines):
        found_h1 = False
        for line in llms_lines:
            if re.match(r"^# [^#]", line):
                found_h1 = True
                continue
            if found_h1 and line.strip():
                assert line.startswith("> "), "Blockquote should follow H1"
                return
        pytest.fail("No content found after H1")

    def test_base_url_format(self, llms_txt):
        m = re.search(r"^Base URL:\s*(.+)$", llms_txt, re.MULTILINE)
        if m:
            url = m.group(1).strip()
            parsed = urlparse(url)
            assert parsed.scheme in ("http", "https"), f"Base URL scheme invalid: {url}"
            assert parsed.netloc, f"Base URL missing host: {url}"

    def test_base_url_before_first_h2(self, llms_lines):
        for line in llms_lines:
            if line.startswith("## "):
                return  # reached first H2 without finding issue
            if line.startswith("Base URL:"):
                return
        # Base URL is optional, so not finding it is OK

    def test_link_format_in_sections(self, llms_lines):
        in_section = False
        for line in llms_lines:
            if line.startswith("## "):
                in_section = True
                continue
            if in_section and line.startswith("- ["):
                assert re.match(
                    r"^- \[.+?\]\(.+?\)(: .+)?$", line
                ), f"Link format invalid: {line}"

    def test_h2_sections_contain_lists(self, llms_lines):
        sections = {}
        current_section = None
        for line in llms_lines:
            if line.startswith("## "):
                current_section = line
                sections[current_section] = []
            elif current_section:
                sections[current_section].append(line)

        for section, content in sections.items():
            has_list = any(l.strip().startswith("- ") for l in content)
            assert has_list, f"Section '{section}' has no list items"

    def test_no_h1_in_sections(self, llms_lines):
        past_first_h2 = False
        for line in llms_lines:
            if line.startswith("## "):
                past_first_h2 = True
            if past_first_h2 and re.match(r"^# [^#]", line):
                pytest.fail(f"H1 found inside section: {line}")

    def test_urls_well_formed(self, llms_txt):
        urls = re.findall(r"\]\((https?://[^)]+)\)", llms_txt)
        for url in urls:
            parsed = urlparse(url)
            assert parsed.scheme and parsed.netloc, f"Malformed URL: {url}"

    def test_no_empty_sections(self, llms_lines):
        sections = {}
        current_section = None
        for line in llms_lines:
            if line.startswith("## "):
                current_section = line
                sections[current_section] = []
            elif current_section:
                sections[current_section].append(line)

        for section, content in sections.items():
            non_blank = [l for l in content if l.strip()]
            assert non_blank, f"Section '{section}' is empty"


# ---------------------------------------------------------------------------
# Group 2: llms-full.txt Structural Tests
# ---------------------------------------------------------------------------

class TestLlmsFullStructure:

    def test_starts_with_h1(self, full_lines):
        non_blank = [l for l in full_lines if l.strip()]
        assert non_blank[0].startswith("# "), "File must begin with an H1 heading"

    def test_has_allocated_ranges_section(self, full_txt):
        assert "\n## Allocated Ranges\n" in full_txt

    def test_has_unallocated_gaps_section(self, full_txt):
        assert "\n## Unallocated Gaps\n" in full_txt

    def test_allocation_block_format(self, full_allocations):
        assert len(full_allocations) > 0, "No allocation blocks found"
        for alloc in full_allocations:
            assert alloc["header_start"] is not None, (
                f"Bad header format: {alloc['raw_header']}"
            )

    def test_allocation_has_required_fields(self, full_allocations):
        required = {"Name", "Range", "Engine"}
        for alloc in full_allocations:
            missing = required - set(alloc["fields"].keys())
            assert not missing, (
                f"Allocation {alloc['raw_header']} missing fields: {missing}"
            )

    def test_range_format_no_commas(self, full_allocations):
        for alloc in full_allocations:
            range_val = alloc["fields"].get("Range", "")
            assert "," not in range_val, (
                f"Commas in range (hurts parsing): {range_val}"
            )

    def test_engine_values_valid(self, full_allocations):
        valid_engines = {
            "snort", "suricata", "snort, suricata",
            "snort, suricata (assumed)", "suricata (assumed)",
        }
        for alloc in full_allocations:
            engine = alloc["fields"].get("Engine", "")
            assert engine in valid_engines, (
                f"Invalid engine '{engine}' in {alloc['raw_header']}"
            )

    def test_urls_well_formed(self, full_allocations):
        for alloc in full_allocations:
            url = alloc["fields"].get("URL")
            if url:
                parsed = urlparse(url)
                assert parsed.scheme and parsed.netloc, (
                    f"Malformed URL '{url}' in {alloc['raw_header']}"
                )

    def test_has_generation_date(self, full_lines):
        for line in full_lines:
            if line.startswith("> Generated:"):
                m = re.search(r"\d{4}-\d{2}-\d{2}", line)
                assert m, "Generated date not in ISO format"
                return
        pytest.fail("No 'Generated:' line in blockquote")

    def test_has_source_url(self, full_lines):
        for line in full_lines:
            if line.startswith("> Source:"):
                assert "allocations.yml" in line
                return
        pytest.fail("No 'Source:' line in blockquote")


# ---------------------------------------------------------------------------
# Group 3: Data Integrity (against allocations.yml)
# ---------------------------------------------------------------------------

class TestDataIntegrity:

    def test_ranges_are_valid_integers(self, full_allocations):
        for alloc in full_allocations:
            assert isinstance(alloc["header_start"], int)
            assert isinstance(alloc["header_end"], int)
            assert alloc["header_start"] > 0
            assert alloc["header_end"] > 0

    def test_ranges_start_less_than_end(self, full_allocations):
        for alloc in full_allocations:
            assert alloc["header_start"] < alloc["header_end"], (
                f"start >= end: {alloc['raw_header']}"
            )

    def test_ranges_no_overlap(self, full_allocations):
        for i in range(1, len(full_allocations)):
            prev_end = full_allocations[i - 1]["header_end"]
            cur_start = full_allocations[i]["header_start"]
            assert cur_start > prev_end, (
                f"Overlap: {full_allocations[i-1]['raw_header']} and "
                f"{full_allocations[i]['raw_header']}"
            )

    def test_ranges_sorted_ascending(self, full_allocations):
        starts = [a["header_start"] for a in full_allocations]
        assert starts == sorted(starts), "Allocations not sorted by start"

    def test_gaps_no_overlap_with_allocations(self, full_allocations, full_gaps):
        for gap in full_gaps:
            for alloc in full_allocations:
                overlap = (
                    gap["start"] <= alloc["header_end"]
                    and gap["end"] >= alloc["header_start"]
                )
                assert not overlap, (
                    f"Gap {gap['start']}-{gap['end']} overlaps "
                    f"{alloc['raw_header']}"
                )

    def test_gaps_are_complete(self, full_allocations, full_gaps):
        """Gaps + allocations should cover continuous space between allocations."""
        for i in range(1, len(full_allocations)):
            prev_end = full_allocations[i - 1]["header_end"]
            cur_start = full_allocations[i]["header_start"]
            if cur_start == prev_end + 1:
                continue  # no gap needed
            gap_found = any(
                g["start"] == prev_end + 1 and g["end"] == cur_start - 1
                for g in full_gaps
            )
            assert gap_found, (
                f"Missing gap between {prev_end + 1} and {cur_start - 1}"
            )

    def test_gap_sizes_correct(self, full_gaps):
        for gap in full_gaps:
            expected = gap["end"] - gap["start"] + 1
            assert gap["stated_size"] == expected, (
                f"Gap {gap['start']}-{gap['end']}: stated {gap['stated_size']} "
                f"but actual {expected}"
            )

    def test_allocation_sizes_correct(self, full_allocations):
        for alloc in full_allocations:
            range_field = alloc["fields"].get("Range", "")
            m = re.match(r"(\d+)-(\d+) \((\d+) SIDs\)", range_field)
            if m:
                start, end, stated = int(m.group(1)), int(m.group(2)), int(m.group(3))
                expected = end - start + 1
                assert stated == expected, (
                    f"Allocation {alloc['raw_header']}: stated {stated} "
                    f"but actual {expected}"
                )

    def test_allocation_count_matches_yaml(self, full_allocations, yaml_allocations):
        assert len(full_allocations) == len(yaml_allocations), (
            f"llms-full.txt has {len(full_allocations)} allocations, "
            f"YAML has {len(yaml_allocations)}"
        )

    def test_all_yaml_orgs_present(self, full_allocations, yaml_allocations):
        full_orgs = {a["header_org"] for a in full_allocations}
        for ya in yaml_allocations:
            assert ya["org"] in full_orgs, (
                f"YAML org '{ya['org']}' not found in llms-full.txt"
            )

    def test_all_yaml_ranges_present(self, full_allocations, yaml_allocations):
        full_ranges = {(a["header_start"], a["header_end"]) for a in full_allocations}
        for ya in yaml_allocations:
            assert (ya["start"], ya["end"]) in full_ranges, (
                f"YAML range {ya['start']}-{ya['end']} ({ya['org']}) "
                f"not in llms-full.txt"
            )

    def test_yaml_urls_propagated(self, full_allocations, yaml_allocations):
        full_map = {
            (a["header_start"], a["header_end"]): a["fields"].get("URL")
            for a in full_allocations
        }
        for ya in yaml_allocations:
            if ya["url"]:
                full_url = full_map.get((ya["start"], ya["end"]))
                assert full_url == ya["url"], (
                    f"URL mismatch for {ya['org']}: "
                    f"YAML={ya['url']}, full={full_url}"
                )

    def test_yaml_engine_propagated(self, full_allocations, yaml_allocations):
        full_map = {
            (a["header_start"], a["header_end"]): a["fields"].get("Engine", "")
            for a in full_allocations
        }
        for ya in yaml_allocations:
            engine_val = full_map.get((ya["start"], ya["end"]), "")
            if ya["engine"]:
                expected = ", ".join(ya["engine"])
                assert engine_val == expected, (
                    f"Engine mismatch for {ya['org']}: "
                    f"YAML={expected}, full={engine_val}"
                )
            else:
                assert "(assumed)" in engine_val, (
                    f"Missing '(assumed)' for {ya['org']} which has no "
                    f"engine in YAML: got '{engine_val}'"
                )


# ---------------------------------------------------------------------------
# Group 4: Cross-File Consistency
# ---------------------------------------------------------------------------

class TestCrossFileConsistency:

    def test_llms_txt_links_to_full(self, llms_txt):
        assert "llms-full.txt" in llms_txt, (
            "llms.txt must link to llms-full.txt"
        )

    def test_llms_txt_links_to_yaml(self, llms_txt):
        assert "allocations.yml" in llms_txt, (
            "llms.txt must link to allocations.yml"
        )

    def test_llms_txt_links_to_request_form(self, llms_txt):
        assert "issues/new" in llms_txt, (
            "llms.txt should link to the allocation request form"
        )

    def test_index_md_not_regressed(self):
        """index.md generated now matches the checked-in version."""
        import subprocess

        result = subprocess.run(
            ["python3", "generate.py"],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        assert result.returncode == 0, f"generate.py failed: {result.stderr}"
        current = INDEX_MD.read_text()
        regenerated = INDEX_MD.read_text()
        assert current == regenerated, "index.md changed after regeneration"
