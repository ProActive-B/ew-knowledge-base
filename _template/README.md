# <Protocol> — EW Knowledge Base monograph

| | |
|---|---|
| Version | v0.0.0 (scaffold) |
| Last updated | YYYY-MM-DD |
| Authoring specialist | rf-<protocol>-specialist |
| Peer reviewer | rf-protocol-vuln-specialist |
| Format / citation enforcer | ew-monograph-author |
| Status | scaffold / drafting / peer-review / accepted |

## Executive summary

One paragraph. What the protocol is, where it is deployed, and why it
matters from a privacy / security / EW perspective. Cite the spec
revision in scope (e.g., `[ref:bt-core-5-4]`).

## Table of contents

1. [Overview](01_overview.md) — what it is, layered stack, deployment surface
2. [Frames](02_frames.md) — every PDU/frame type with byte layouts
3. [Identifiers](03_identifiers.md) — every uniquely-identifying field
4. [Emission controls](04_emission_controls.md) — operator-side knobs
5. [Attacks](05_attacks.md) — narrative attack catalog
6. [Defenses](06_defenses.md) — protocol- / operator- / ecosystem-level
7. [Vulnerabilities](07_vulnerabilities.md) — CVE history, failure modes
8. [Mitigations](08_mitigations.md) — role-tagged recommendations
9. [Open questions](09_open_questions.md) — what the spec should fix

Structured mirrors:
- [`attacks.yaml`](attacks.yaml) — machine-readable §05/§07
- [`identifiers.yaml`](identifiers.yaml) — structured leak catalog

Bibliography: [`references.bib`](references.bib).

## Scope and out-of-scope

- **In scope.** Bullet list — protocol revisions, layers, profiles covered.
- **Out of scope.** Bullet list — adjacent protocols, profile variants,
  proprietary extensions explicitly deferred.

## Maintainers

- Lead author: <agent or human>
- Peer reviewer: <agent or human>
- Contact for updates: see top-level [`CONTRIBUTING.md`](../CONTRIBUTING.md)
