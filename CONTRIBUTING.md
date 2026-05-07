# Contributing to the EW Knowledge Base

This is a curated reference work, not a discussion forum. Contributions are
welcome and follow a strict source-and-citation policy because the audience
includes government and standards bodies that require provenance.

## Citation policy

Every technical claim must resolve to a primary source. Cites use the
`[ref:tag]` form inline; `tag` must exist as an entry in the protocol's
`references.bib`.

### What counts as primary

- **Standards specifications** — IETF RFCs and I-Ds (`datatracker.ietf.org`),
  IEEE 802 specifications, 3GPP TS / TR documents, Bluetooth Core
  Specification, ETSI EN / TS, FCC 47 CFR, FAA 14 CFR, ISO standards.
- **Peer-reviewed papers** — USENIX Security, IEEE S&P (Oakland), NDSS,
  ACM CCS, PETs, IEEE INFOCOM, ACM MobiCom, ACM SIGCOMM, IEEE
  Transactions on Information Theory / Networking, peer-reviewed journals.
- **Refereed conference talks** — Black Hat USA / EU / Asia, DEF CON
  (with published whitepaper), CCC (with published whitepaper), Recon,
  Troopers (when accompanied by a published whitepaper).
- **Vulnerability records** — NIST NVD CVE, CISA advisories, vendor
  security advisories (with version pin and date).
- **Government publications** — NIST SP / IR, CISA reports, FCC ENFs,
  FTC reports.

### What does not count as primary

- Personal blogs and Substack posts (even from credible researchers — find
  the conference talk or whitepaper instead).
- Twitter / Mastodon / Bluesky threads.
- Vendor marketing materials.
- News articles (though they may be cited as evidence of public awareness
  in §09 — open questions).
- Wikipedia.
- LLM-generated summaries of any of the above.

If a researcher's blog is the only public source, the contribution should
either email the researcher for a published artifact or wait until one
exists.

## File-naming and format

- Markdown files use ATX-style headings (`# `, `## `, `### `).
- Code spans use single backticks; inline literals (BSSIDs, addresses,
  field names) likewise. Code blocks use triple-backtick with a language
  tag.
- YAML files validate against the JSON Schema under `_schema/`. Run
  `_tools/lint.py` before committing.
- BibTeX entries use the citation key as the inline tag: an entry with
  key `becker2019ble` is cited as `[ref:becker2019ble]`.

## Public-only boundary (read carefully)

This repository is mirrored to a public-facing remote. **Nothing from any
adjacent operational workspace may enter this tree.** No customer aliases,
no engagement codenames, no MAC / BSSID / IP addresses from field-captured
observations, no figures rendered from operational data.

Examples in this knowledge base must be **synthetic, drawn from public
datasets, or sanitized-and-cited third-party examples**. Public datasets
include the IEEE OUI registry, FCC ULS, public CVE records, academic
datasets released with papers, and protocol-spec example values.

The pre-commit lint at `_tools/lint.py` enforces this rule. The
`ew-mirror-vetter` agent runs a clean-room review before any push.

## Workflow

### Adding a new protocol

1. Open an issue (or, if working internally, a TaskCreate) proposing the
   protocol with a one-paragraph rationale: who's affected, what's the
   public-coverage gap, what's the standards-body leverage.
2. Once accepted, copy `_template/` to `<protocol>/`.
3. Stub each section with the minimum content required to validate
   against the schema.
4. Author each numbered section in order; do not skip ahead.
5. As you author, populate `attacks.yaml`, `identifiers.yaml`, and
   `references.bib` continuously — these are not afterthoughts.
6. Submit for peer review.

### Section authoring

The canonical author for a protocol's monograph is the corresponding
specialist agent (e.g., `rf-bluetooth-specialist` for `bluetooth/`). The
peer reviewer is `rf-protocol-vuln-specialist`, which cross-checks the
attack catalog against `vulns.duckdb`. Format and citation enforcement
is `ew-monograph-author`.

For external (human) contributions, the same review chain applies:
maintainers run the agent reviewers before merge.

### Pre-mirror review

Before any push to a public mirror, `ew-mirror-vetter` reads every file
in the tree, runs the lint, and produces a clean-room report. Pushes are
blocked until the report is clean.

## Versioning and releases

Each protocol monograph gets a SemVer-like version in its `README.md`:
`v0.1.0` for first authoring, minor increments for new sections or
substantive updates, major increments for re-authoring (e.g., when a
protocol's spec revision lands). Releases are tagged in git and preserved
in `CHANGELOG.md` per protocol.

## Code of conduct

Be civil. Cite, don't speculate. Disagreements about technical content
are settled by adding both readings with their citations and letting the
reader judge.
