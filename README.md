# EW Protocol Knowledge Base

Per-protocol monographs documenting the radio-frequency electromagnetic-warfare
attack surface of widely-deployed wireless protocols. Each monograph explains
the protocol fully, enumerates the identifiers it leaks, catalogs published
attacks and defenses, and recommends mitigations across vendor, integrator,
operator, and end-user roles.

**Audience.** Government technical staff (NIST, CISA, FCC, FAA), privacy
advocacy groups (EFF, ACLU, AccessNow, Privacy International, Citizen Lab),
standards-body working groups (IETF, IEEE 802, 3GPP, Bluetooth SIG, ETSI),
and the broader security-research community.

**License.** Prose and figures: [CC-BY 4.0](LICENSE-PROSE). Schemas and tooling:
[Apache 2.0](LICENSE-CODE). See [`CITATION.cff`](CITATION.cff) for how to cite
this work.

## Status

| # | Protocol | Status |
|---|---|---|
| 1 | [Bluetooth (BR/EDR + LE + LE Audio)](bluetooth/) | **v0.1.1 accepted** (2026-05-08) |
| 2 | TPMS (315/433 MHz) | queued |
| 3 | Wi-Fi (802.11 + WPA2/3 + 802.11w/k/v/r) | queued |
| 4 | Cellular (NR / LTE NAS, IMSI/SUPI/SUCI, paging) | queued |
| 5 | RKE / passive-entry key fobs | queued |
| 6 | Drone Remote ID (Wi-Fi NAN + BT5LR) | queued |
| 7 | GPS L1 C/A | queued |
| 8 | ADS-B (1090ES + UAT 978) | queued |
| 9 | AIS (marine) | queued |
| 10 | V2X (DSRC + C-V2X PC5) | queued |
| 11 | Zigbee / Thread / Matter (802.15.4) | queued |
| 12 | LoRaWAN | queued |
| 13 | Z-Wave | queued |
| 14 | Iridium / Inmarsat | queued |

## Per-protocol structure

Every protocol folder follows the canonical skeleton at [`_template/`](_template/):

```
<protocol>/
├── README.md                # exec summary + ToC + last-updated + maintainers
├── 01_overview.md           # what it is, layered stack, deployment surface
├── 02_frames.md             # every PDU/frame type with byte layouts + diagrams
├── 03_identifiers.md        # MAC, addresses, names, UUIDs, sequence nums — every leak
├── 04_emission_controls.md  # operator-side knobs: tx power, advertising, addr rotation
├── 05_attacks.md            # narrative attack catalog (preconditions → impact → cite)
├── 06_defenses.md           # protocol-level + operator-level + ecosystem-level
├── 07_vulnerabilities.md    # CVE history, categorized failure modes
├── 08_mitigations.md        # role-tagged: vendor / integrator / operator / end-user
├── 09_open_questions.md     # what the spec should fix → standards-body asks
├── attacks.yaml             # machine-readable mirror of §05/§07
├── identifiers.yaml         # structured leak catalog
├── references.bib           # BibTeX — every cite resolves
└── figures/                 # state diagrams, frame layouts, attack flows (CC-BY 4.0)
```

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the citation policy, the source-quality
rules, the peer-review workflow, and how new protocols are added to the queue.

Authoring is currently agent-assisted: a per-RAT specialist drafts, a peer
specialist cross-checks, and the `ew-monograph-author` agent enforces format /
citation discipline. Pull requests from outside contributors are welcome and
follow the same rules.

## Public-only boundary

This repository is a public-facing knowledge base. It contains no engagement
data, no customer artifacts, no field-captured RF observations. Every example
is synthetic, drawn from public datasets, or a sanitized-and-cited third-party
example. The pre-commit lint at [`_tools/lint.py`](_tools/lint.py) enforces this
boundary.
