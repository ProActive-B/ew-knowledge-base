# Bluetooth — EW Knowledge Base monograph

| | |
|---|---|
| Version | v0.1.1 |
| Last updated | 2026-05-08 |
| Authoring specialist | rf-bluetooth-specialist |
| Peer reviewer | rf-protocol-vuln-specialist |
| Format / citation enforcer | ew-monograph-author |
| Status | accepted |

## Executive summary

This monograph documents Bluetooth — both classic Bluetooth (BR/EDR) and
Bluetooth Low Energy (LE), as standardized in Bluetooth Core
Specification 5.4 — from an electromagnetic-warfare and privacy
perspective. It catalogs every uniquely-identifying field a passive or
semi-passive observer can extract from a Bluetooth-emitting device,
enumerates published attacks against the protocol stack and
implementations, and recommends mitigations across vendor, integrator,
operator, end-user, and regulator roles.

## Table of contents

1. [Overview](01_overview.md) — what Bluetooth is, the layered stack, deployment surface
2. [Frames](02_frames.md) — every PDU type with byte layouts (BR/EDR + LE)
3. [Identifiers](03_identifiers.md) — every uniquely-identifying field
4. [Emission controls](04_emission_controls.md) — operator-side knobs
5. [Attacks](05_attacks.md) — KNOB, BIAS, BleedingTooth, BlueBorne, BRAKTOOTH, SweynTooth, InjectaBLE, RPA tracking, etc.
6. [Defenses](06_defenses.md) — protocol-, implementation-, and operator-level
7. [Vulnerabilities](07_vulnerabilities.md) — CVE history, failure-mode taxonomy
8. [Mitigations](08_mitigations.md) — role-tagged recommendations
9. [Open questions](09_open_questions.md) — Bluetooth SIG / IETF / regulatory asks

Structured mirrors:
- [`attacks.yaml`](attacks.yaml)
- [`identifiers.yaml`](identifiers.yaml)

Bibliography: [`references.bib`](references.bib).

## Scope and out-of-scope

**In scope.**

- Classic Bluetooth (BR/EDR), all profiles defined in Core 5.4.
- Bluetooth Low Energy (LE), including Extended Advertising, LE Audio
  (Auracast / BIS / CIS), Direction Finding (AoA / AoD), Periodic
  Advertising with Responses, Encrypted Advertising Data, and Channel
  Sounding to the extent introduced through Core 5.4.
- HCI (Host Controller Interface) where it affects what gets emitted
  over the air.
- Pairing, bonding, and key-management subsystems (LE Legacy, LE Secure
  Connections, BR/EDR Secure Connections).
- Bluetooth Mesh (Mesh Profile 1.1) at a summary level — referenced
  where relevant but not exhaustively profiled. A separate monograph
  may be warranted.

**Out of scope.**

- Apple Find-My, Samsung SmartThings Find, Google Find My Device, and
  Tile / Chipolo-specific commercial tracking ecosystems beyond their
  use of standard Bluetooth advertising. These are referenced where
  relevant but each warrants its own ecosystem-level monograph.
- Proprietary vendor profiles not published in Core (e.g., DJI's
  vendor-specific advertising payloads — covered in the drone-rid
  monograph).
- Bluetooth-over-cellular / Bluetooth-over-IP bridging.

## Status notes

- 2026-05-07: scaffold created; references.bib seeded; §01 authoring
  dispatched to rf-bluetooth-specialist.
- 2026-05-07: §01 drafted by rf-bluetooth-specialist, 6 distinct citations
  (bt-core-5-4, bt-assigned-numbers, bt-sig-market-2024, haartsen2000bluetooth,
  becker2019ble, antonioli2019knob), 2815 words, 0 open TODOs.
- 2026-05-07: §02 drafted by rf-bluetooth-specialist, 9 citations, 4 open TODOs.
- 2026-05-07: §03 drafted by rf-bluetooth-specialist, 38 identifiers cataloged, 13 distinct citations, 2 open TODOs (BD_ADDR/Wi-Fi MAC cross-chipset offset citation; §02 CTEInfo errata verification).
- 2026-05-07: §04 drafted by rf-bluetooth-specialist, 36 controls, 10 distinct citations, 8 open TODOs. 4 §03 control-id mismatches flagged (non-discoverable-mode redundancy; le-rpa-enable misnomer; hci-set-rpa-timeout shorthand; ll-privacy-mode LL prefix) — not corrected pending user review.
- 2026-05-07: §05 drafted by rf-bluetooth-specialist, 15 attacks cataloged, 16 distinct citations (12 pre-seeded: bt-core-5-4, bt-assigned-numbers, bt-sig-market-2024, haartsen2000bluetooth, becker2019ble, antonioli2019knob, antonioli2020bias, garbelini2020sweyntooth, garbelini2021braktooth, seri2017blueborne, cayre2021injectable, heinrich2021openhaystack, heinrich2022airguard, rfc7844; 4 new: ryan2013ble, nguyen2020bleedingtooth, antonioli2023bluffs, cauquil2018btlejack), 5 open TODOs, 4 new BibTeX entries added.
- 2026-05-07: §06 drafted by rf-bluetooth-specialist, 18 defenses (protocol 8, impl 5, operator 5, ecosystem 1 [dult-compliance with sub-defenses tracker-detection-policy and tscm-ble-scanning]), 13 distinct citations, 5 open TODOs, 0 defense-id mismatches with attacks.yaml flagged. 1 new BibTeX entry added (dult-spec-2024). 3 cross-section consistency flags raised (bleedingtooth missing enforce-bt-enable-on-demand in attacks.yaml; bluffs / enforce-min-key-entropy partial-coverage note; segment-ble-medical-devices not in injectable defenses array).
- 2026-05-07: §07 drafted by rf-bluetooth-specialist, 20 CVEs cataloged, 7 failure-mode classes, 14 distinct citations, 1 open TODO.
- 2026-05-07: §08 drafted by rf-bluetooth-specialist, 50 recommendations across 6 roles (10 vendor, 8 integrator, 9 operator, 7 end-user, 9 regulator/standards-body, 7 advocacy), matrix with 49 rows × 21 columns, 0 open TODOs.
- 2026-05-07: §09 drafted by rf-bluetooth-specialist, 10 open questions, 12 distinct citations (bt-core-5-4, becker2019ble, ryan2013ble, antonioli2019knob, antonioli2020bias, antonioli2023bluffs, garbelini2021braktooth, garbelini2020sweyntooth, seri2017blueborne, heinrich2022airguard, dult-spec-2024, bt-sig-market-2024, bt-assigned-numbers, rfc7844), 10 open TODOs (one per open question). Bluetooth monograph v0.1.0 first-pass DRAFT complete.
- 2026-05-08: peer-review pass complete (Path A). Content peer-review by rf-protocol-vuln-specialist + format/citation sweep by ew-monograph-author (audit trail in `_review/`). 3 MUST + 6 SHOULD + 3 NIT applied as commit `631e69d`. 4 v0.1.0 carry-forward TODOs all resolved or scoped to §09. Schema extended once (`severity_rationale` optional field). Vulns DB seed sync (separate workspace tree): SweynTooth CVE corrections, BlueBorne CVE additions, BrakTooth entry added; vulns.duckdb rebuilt. Status: drafting → peer-review → **accepted**. Version: v0.1.0 → **v0.1.1**.

## Maintainers

- Lead author: `rf-bluetooth-specialist`
- Peer reviewer: `rf-protocol-vuln-specialist`
- Format / citation enforcer: `ew-monograph-author`
- Pre-mirror sentinel: `ew-mirror-vetter`
