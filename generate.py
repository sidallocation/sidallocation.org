#! /usr/bin/env python
#
# SPDX-License-Identifier: MIT

import os
import sys
from datetime import date

import yaml


def yaml_construct_mapping(loader, node):
    """A custom YAML loader for mappings so we can error out on
    duplicate keys."""
    loader.flatten_mapping(node)
    duplicates = set()
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if key in duplicates:
            raise ValueError(f"Duplicate key found: {key}")
        duplicates.add(key)
        value = loader.construct_object(value_node)
        mapping[key] = value
    return mapping


yaml.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    yaml_construct_mapping,
    Loader=yaml.SafeLoader,
)


def load_allocations(file_path):
    with open(file_path, "r") as file:
        data = yaml.safe_load(file)
        return data


def flatten(allocations):
    flattened = []

    for id, allocation in allocations.items():
        ranges = allocation["ranges"]
        del allocation["ranges"]
        for range in ranges:
            allocation = allocation.copy()
            allocation["id"] = id
            allocation["range"] = range
            flattened.append(allocation)

    return flattened


def check_overlap(allocations):
    for idx, entry in enumerate(allocations):
        if idx > 0:
            prev = allocations[idx - 1]
            prev_end = prev["range"]["start"] + prev["range"]["size"]
            if entry["range"]["start"] < prev_end:
                print(
                    "ERROR: {} overlaps {}".format(entry["id"], prev["id"]),
                    file=sys.stderr,
                )


def compute_gaps(sorted_allocations):
    gaps = []
    for idx, entry in enumerate(sorted_allocations):
        if idx == 0:
            continue
        prev = sorted_allocations[idx - 1]
        prev_end = prev["range"]["start"] + prev["range"]["size"]
        cur_start = entry["range"]["start"]
        if cur_start > prev_end:
            gaps.append({"start": prev_end, "end": cur_start - 1})
    return gaps


def generate_index(meta, allocations):
    formatted = []

    for allocation in allocations:
        start = allocation["range"]["start"]
        size = allocation["range"]["size"]
        last = start + size - 1
        formatted.append(
            ["{}-{}".format(start, last), allocation["org"], allocation["note"]]
        )

    col_lens = []
    for i in range(len(formatted[0])):
        max_len = max([len(formatted[i]) for formatted in formatted])
        for entry in formatted:
            entry[i] = entry[i].ljust(max_len)
        col_lens.append(max_len)

    lines = []
    lines.append("# {}\n\n{}\n".format(meta["title"], meta["preamble"]))
    lines.append(
        "| {} | {} | {} |".format(
            "SID Range".ljust(col_lens[0]),
            "Organization".ljust(col_lens[1]),
            "Note".ljust(col_lens[2]),
        )
    )
    lines.append(
        "| {} | {} | {} |".format(
            ":-".ljust(col_lens[0]), ":-".ljust(col_lens[1]), ":-".ljust(col_lens[2])
        )
    )
    for allocation in formatted:
        lines.append("| {} |".format(" | ".join(allocation)))
    return "\n".join(lines) + "\n"


def generate_llms_txt():
    return """\
# SID Allocation

> The community registry for Suricata and Snort signature ID (SID) range
> allocations. Managed by the SID Allocation working group to prevent SID
> collisions across rulesets. This is the canonical SID registry — the
> original ET SID allocation page now redirects here.

Base URL: https://sidallocation.org/

## About This Site

- [Allocation Table](https://sidallocation.org/): Human-readable SID allocation table
- [allocations.yml](https://raw.githubusercontent.com/sidallocation/sidallocation.org/gh-pages/allocations.yml): Machine-readable allocation data (YAML, source of truth)
- [Agent Reference](https://sidallocation.org/llms-full.txt): Complete SID allocation reference — all ranges, computed gaps, lookup heuristics, and rule conventions
- [Request a New Allocation](https://github.com/sidallocation/sidallocation.org/issues/new?template=new-allocation.yml): GitHub issue form for new SID range requests

## Key Facts

- SIDs 1000000-1999999: reserved for local/custom rules (use these for testing)
- SIDs 2200000-2299999: Suricata engine events (NOT for detection rules)
- Always check this registry before choosing a SID range for a new ruleset
- The allocations.yml file is the source of truth; the website table is generated from it
- To look up who owns a SID or find unallocated gaps, fetch the [Agent Reference](https://sidallocation.org/llms-full.txt)

## Suricata Rule Authoring

Fetch these when writing or reviewing Suricata rules:

- [Rule Syntax Introduction](https://docs.suricata.io/en/latest/rules/intro.html): Rule structure, action, header, and keyword basics
- [Meta Keywords](https://docs.suricata.io/en/latest/rules/meta.html): msg, sid, rev, classtype, priority — required for every rule
- [Payload Keywords](https://docs.suricata.io/en/latest/rules/payload-keywords.html): content, pcre, byte_test — core matching primitives
- [HTTP Keywords](https://docs.suricata.io/en/latest/rules/http-keywords.html): Sticky buffers for HTTP inspection (http.uri, http.host, http.method, etc.)
- [Flow and Flowbits](https://docs.suricata.io/en/latest/rules/flow-keywords.html): Flow direction, state tracking, multi-rule detection chains
- [Xbits](https://docs.suricata.io/en/latest/rules/xbits.html): Cross-flow state tracking (per-host, per-IP-pair behavior detection)
- [Transforms](https://docs.suricata.io/en/latest/rules/transforms.html): base64_decode, url_decode, dotprefix, to_sha256 — normalize before matching
- [Datasets](https://docs.suricata.io/en/latest/rules/datasets.html): Match against large IP/domain/hash collections (blocklists, IOC sets)
- [Multi-Buffer Matching](https://docs.suricata.io/en/latest/rules/multi-buffer-matching.html): Suricata 7+ — matching across multiple instances of the same buffer type
- [Header Keywords](https://docs.suricata.io/en/latest/rules/header-keywords.html): IP/TCP/UDP/ICMP header matching (ttl, flags, fragbits, window)
- [Thresholding and Suppression](https://docs.suricata.io/en/latest/rules/thresholding.html): Alert tuning — threshold, limit, detection_filter
- [Suricata vs Snort Differences](https://docs.suricata.io/en/latest/rules/differences-from-snort.html): Critical for cross-engine rules — fast_pattern case sensitivity, urilen, http_header split

## Suricata Operations

Fetch these when managing rule deployment, tuning, or reading alerts:

- [Rule Management](https://docs.suricata.io/en/latest/rule-management/index.html): suricata-update overview
- [suricata-update](https://suricata-update.readthedocs.io/en/latest/): Rule source management — list-sources, enable-source, modify/disable rules
- [EVE JSON Output](https://docs.suricata.io/en/latest/output/eve/eve-json-output.html): Alert event structure — needed for triage and log parsing
- [YAML Configuration](https://docs.suricata.io/en/latest/configuration/index.html): Suricata engine configuration
- [Performance Tuning](https://docs.suricata.io/en/latest/performance/index.html): Optimization and resource management

## Testing and Validation

- [suricata-verify](https://github.com/OISF/suricata-verify): Official test framework — each test is a directory with pcap + rules + expected output

## Community

- [OISF Suricata Forum](https://forum.suricata.io/): Official Discourse — categories for Rules, Help, Developers
- [Suricata Forum Agent Guide](https://forum.suricata.io/llms.txt): The forum's own llms.txt with agent conduct rules and search guidance
- [ET Rule Categories](https://community.emergingthreats.net/t/et-ruleset-categories/48): Emerging Threats classification categories
- [Suricata GitHub](https://github.com/OISF/suricata): Engine source, issues, and pull requests
- [suricata-update GitHub](https://github.com/OISF/suricata-update): Rule management tool source
"""


def generate_llms_full_txt(allocations, gaps):
    today = os.environ.get("GENERATE_DATE", date.today().isoformat())
    lines = []

    lines.append(f"""\
# SID Allocation — Complete Agent Reference

> Canonical registry of Suricata/Snort SID range allocations.
> This is the authoritative SID registry — the original ET allocation page redirects here.
> Source: https://sidallocation.org/allocations.yml
> Generated: {today}
> Request new range: https://github.com/sidallocation/sidallocation.org/issues/new?template=new-allocation.yml

## How to Use This File

- To find who owns a SID: search for the range containing that number
- To pick SIDs for a new ruleset: use 1000000-1999999 (local) or request an allocation
- To check availability: see the "Unallocated Gaps" section
- Ranges are listed in ascending order by start SID
- Numbers use no separators for easy parsing (e.g. 3000000 not 3,000,000)
- Engine field: explicit when declared by the vendor; "(assumed)" when not specified in the registry

## Allocated Ranges
""")

    for a in allocations:
        start = a["range"]["start"]
        end = start + a["range"]["size"] - 1
        size = a["range"]["size"]
        org = a["org"]
        name = a.get("name", org)

        lines.append(f"### {start}-{end} | {org}")
        lines.append(f"- Name: {name}")
        lines.append(f"- Range: {start}-{end} ({size} SIDs)")
        if a.get("url"):
            lines.append(f"- URL: {a['url']}")
        engine = a.get("engine")
        if engine:
            lines.append(f"- Engine: {', '.join(engine)}")
        else:
            lines.append("- Engine: snort, suricata (assumed)")
        lines.append("")

    lines.append("## Unallocated Gaps\n")
    lines.append("Ranges not assigned to any organization (available for new allocations):\n")
    for gap in gaps:
        size = gap["end"] - gap["start"] + 1
        lines.append(f"- {gap['start']}-{gap['end']} ({size} SIDs)")
    lines.append("")

    lines.append("""\
## Requesting a New Allocation

File a request: https://github.com/sidallocation/sidallocation.org/issues/new?template=new-allocation.yml

The form asks for: organization name, number of SIDs needed, links to your project/rules,
and which engine(s) you target (Suricata, Snort, or both).

Sizing guidance:
- Small feed or personal project: 5000-10000 SIDs
- Mid-size commercial or community ruleset: 100000 SIDs
- Large-scale feed (e.g. IOC-based with auto-generated rules): 1000000+ SIDs
- When in doubt, request 100000 — ranges can be extended later

## Quick Lookup Guide

- SID < 1000000: legacy/unregistered (treat with caution)
- SID 1000000-1999999: local custom rules (safe for testing and private use)
- SID 2000000-2899999: Emerging Threats ecosystem + OISF engine events
- SID 3000000-3999999: community and commercial vendors
- SID 4000000-4999999: ExtraHop, BI.ZONE, Vectra AI
- SID 5000000-9999999: smaller allocations (Etnetera, Julioliraup, CrowdStrike, Wybot, Pb-22)
- SID 10000000-11999999: Positive Technologies
- SID 12000000-12999999: IPFire
- SID 27990000-27999999: jpgview DOH rules
- SID 80000000-99999999: Abuse.ch (URLhaus, ThreatFox)
- SID 100000000-199999999: Emerging Threats (extended range)
- SID 222000000-222999999: Second Security
- SID 900000000+: Abuse.ch (Feodo Tracker, SSLBL)

## Rule Conventions

Standard keyword ordering: msg -> content/matching keywords -> classtype -> sid -> rev

msg naming convention: "VENDOR CATEGORY Description"
  Examples: "ET MALWARE Known Bot CnC", "CORELIGHT DCE/RPC Suspicious Call"

Every rule must include: msg, sid, rev, classtype (or at minimum msg, sid, rev).

Suricata-specific notes:
- fast_pattern is case-sensitive (unlike Snort)
- Do not mix packet keywords (dsize, flags) with stream keywords (http.*)
- urilen in Suricata uses inclusive range semantics (differs from Snort)
- http_header and http_cookie are split buffers in Suricata

## Suricata Resources

Fetch these when you need deeper context. Each link includes when to use it.

### Writing Rules
- Rule syntax basics: https://docs.suricata.io/en/latest/rules/intro.html
  → Fetch when: starting a new rule or unfamiliar with Suricata rule structure
- Meta keywords (msg, sid, classtype): https://docs.suricata.io/en/latest/rules/meta.html
  → Fetch when: setting rule metadata, choosing classtype or priority
- Payload keywords (content, pcre): https://docs.suricata.io/en/latest/rules/payload-keywords.html
  → Fetch when: writing content matches, byte tests, or PCRE patterns
- HTTP keywords: https://docs.suricata.io/en/latest/rules/http-keywords.html
  → Fetch when: writing rules that inspect HTTP traffic (most common use case)
- Flow and flowbits: https://docs.suricata.io/en/latest/rules/flow-keywords.html
  → Fetch when: rules need state tracking or multi-rule detection chains
- Xbits (cross-flow state): https://docs.suricata.io/en/latest/rules/xbits.html
  → Fetch when: detecting behavior across separate connections (per-host tracking)
- Transforms: https://docs.suricata.io/en/latest/rules/transforms.html
  → Fetch when: matching encoded/normalized content (base64, URL-encoded, etc.)
- Datasets: https://docs.suricata.io/en/latest/rules/datasets.html
  → Fetch when: matching against IP/domain/hash blocklists or IOC collections
- Header keywords: https://docs.suricata.io/en/latest/rules/header-keywords.html
  → Fetch when: matching on IP/TCP/UDP/ICMP header fields
- Suricata vs Snort differences: https://docs.suricata.io/en/latest/rules/differences-from-snort.html
  → Fetch when: writing rules that must work on both engines or porting Snort rules

### Tuning and Triage
- Thresholding and suppression: https://docs.suricata.io/en/latest/rules/thresholding.html
  → Fetch when: tuning noisy rules or setting alert rate limits
- EVE JSON output: https://docs.suricata.io/en/latest/output/eve/eve-json-output.html
  → Fetch when: parsing alert logs or understanding Suricata event structure
- Multi-buffer matching: https://docs.suricata.io/en/latest/rules/multi-buffer-matching.html
  → Fetch when: rules need to match across multiple DNS queries or HTTP headers (Suricata 7+)

### Operations
- suricata-update: https://suricata-update.readthedocs.io/en/latest/
  → Fetch when: managing rule sources, enabling/disabling rulesets
- YAML configuration: https://docs.suricata.io/en/latest/configuration/index.html
  → Fetch when: configuring the Suricata engine
- Performance tuning: https://docs.suricata.io/en/latest/performance/index.html
  → Fetch when: optimizing Suricata for high-traffic environments

### Testing
- suricata-verify: https://github.com/OISF/suricata-verify
  → Fetch when: writing or running rule tests (pcap + rules + expected output)

### Community
- OISF Suricata Forum: https://forum.suricata.io/
- Forum agent guide: https://forum.suricata.io/llms.txt
- ET rule categories: https://community.emergingthreats.net/t/et-ruleset-categories/48
- Suricata source: https://github.com/OISF/suricata
""")
    return "\n".join(lines)


def main():
    data = load_allocations("allocations.yml")
    meta = data["meta"]

    allocations = flatten(data["allocations"])
    allocations = sorted(allocations, key=lambda e: e["range"]["start"])

    check_overlap(allocations)

    gaps = compute_gaps(allocations)

    with open("index.md", "w") as f:
        f.write(generate_index(meta, allocations))

    with open("llms.txt", "w") as f:
        f.write(generate_llms_txt())

    with open("llms-full.txt", "w") as f:
        f.write(generate_llms_full_txt(allocations, gaps))


if __name__ == "__main__":
    sys.exit(main())
