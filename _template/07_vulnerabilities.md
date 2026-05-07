# 7. Vulnerabilities

Published CVEs, advisories, and categorized failure modes affecting
this protocol or its widely-deployed implementations. Distinct from §5
(narrative attack catalog) — this section is a CVE-anchored record.

## CVE index

| CVE | Name | Severity (CVSS) | Year | Affected |
|---|---|---|---|---|
| CVE-YYYY-NNNNN | <short name> | <score> | <year> | <vendor / product / spec rev> |

## Failure-mode taxonomy

Group the CVEs by failure mode (this is the analytical contribution —
CVEs alone are noise, the categorization is the signal).

### <Failure mode>

Description of the class. Why it is hard to fix. Why it keeps
recurring. Cross-reference §5 attack IDs that exploit this class.

CVEs in this class:
- CVE-YYYY-NNNNN — <short note on the specific instance> `[ref:tag]`
- CVE-YYYY-NNNNN — ...

(Repeat for each failure-mode class.)

## Open vulnerabilities

CVEs without effective vendor-shipped fixes as of last update. Note
the date — this section ages quickly. The structured mirror in
[`attacks.yaml`](attacks.yaml) is the canonical record.

## Vendor-advisory vs. spec-level

For each major failure-mode class, indicate whether the fix lives in
vendor patches (downgrade-resistant only with broad patch coverage)
or in a spec revision (downgrade-resistant only when both peers
support the new spec).
