# Bluetooth monograph v0.1.0 — format and citation sweep

**Reviewer:** ew-monograph-author (acting via general-purpose)
**Date:** 2026-05-08
**Scope:** citation primary-source policy, template adherence, cross-section ID consistency, prose quality.

## Result: ACCEPT-WITH-MINOR-FIXES

The monograph is structurally sound, citation discipline is high, and template adherence is good. A small number of must-fix items (one missing matrix column; two unresolved §03 self-flagged TODOs that the §03 author wrote into the document and which the lint will not catch as TODO-text but which are clearly marked) and a larger should-fix backlog (mostly self-flagged TODOs the author already inventoried, plus tone/intro polish) are listed below. The single most important fix is the missing `bluesnarf-bluejack-historical` column in the §08 cross-reference matrix.

---

## Citation primary-source audit

- **Total distinct cites in references.bib:** 19 entries.
- **Primary-source-clean:** 17 entries.
- **Borderline (recommend keep, document rationale):** 2 entries.
- **Fails policy:** 0 entries.

### Per-entry assessment

| BibTeX key | Type | Source class | Verdict |
|---|---|---|---|
| `bt-core-5-4` | misc | Bluetooth SIG Core Specification 5.4 (2023-01-31) | Primary — standards spec |
| `bt-assigned-numbers` | misc | Bluetooth SIG Assigned Numbers (living doc) | Primary — standards-body registry |
| `haartsen2000bluetooth` | article | IEEE Personal Communications 2000, DOI 10.1109/98.824570 | Primary — peer-reviewed journal |
| `bt-sig-market-2024` | misc | Bluetooth SIG 2024 Market Update (annual industry forecast) | **Borderline** — industry trade-association forecast, not peer-reviewed. CONTRIBUTING.md does not explicitly cover trade-association statistics. Cited only for deployment-volume claims in §01, which is the appropriate use case. **Recommend keep**; the SIG is the authoritative source for Bluetooth shipment statistics and no peer-reviewed equivalent exists. Cite is honest about its category. |
| `becker2019ble` | inproceedings | PETs 2019, DOI 10.2478/popets-2019-0036 | Primary — peer-reviewed conference (PETs is in CONTRIBUTING.md's allowlist) |
| `antonioli2019knob` | inproceedings | USENIX Security 2019 | Primary — peer-reviewed (USENIX Security is in CONTRIBUTING.md's allowlist) |
| `antonioli2020bias` | inproceedings | IEEE S&P 2020, DOI 10.1109/SP40000.2020.00093 | Primary — peer-reviewed (IEEE S&P / Oakland is in CONTRIBUTING.md's allowlist) |
| `garbelini2020sweyntooth` | inproceedings | USENIX ATC 2020 | Primary — peer-reviewed conference |
| `garbelini2021braktooth` | misc | ASSET Research Group / SUTD disclosure (2021), howpublished = vendor research group page | **Borderline** — academic-research-group disclosure with associated CVEs and vendor advisories. Functionally equivalent to a peer-reviewed disclosure given the CVE coordination but is hosted as a research-group whitepaper rather than a refereed venue paper. CONTRIBUTING.md's "vulnerability records — vendor security advisories" allowlist applies via the per-vendor advisories tied to the BrakTooth CVEs (CVE-2021-28139 etc.). **Recommend keep**; supplement note in references.bib indicating the CVE list and the associated vendor advisories would strengthen primary-source posture without changing the entry. |
| `seri2017blueborne` | misc | Armis Labs Technical White Paper (2017), howpublished = vendor whitepaper | **Borderline by strict reading**, but practically primary because: (a) the BlueBorne whitepaper is the original technical disclosure with full PoC details for 8 CVEs; (b) all 8 CVEs are in NIST NVD with vendor advisories (Apple, Google, Microsoft, Linux); (c) the disclosure is technically detailed and was coordinated through the standard CVE/CVD process. CONTRIBUTING.md treats "vendor security advisories (with version pin and date)" as primary; the BlueBorne whitepaper is the primary source for the per-CVE technical detail those advisories reference. **Recommend keep with clarifying note** in the BibTeX entry: "Original disclosure whitepaper for CVE-2017-0781/0782/0783/0785/1000250/1000251/8628/14315; coordinated disclosure October 2017." A peer-reviewed analysis of BlueBorne specifically does not appear to exist in CONTRIBUTING.md's preferred venue list as of 2026-05; the whitepaper remains the canonical technical record. |
| `cayre2021injectable` | inproceedings | IEEE/IFIP DSN 2021, DOI 10.1109/DSN48987.2021.00050 | Primary — peer-reviewed |
| `heinrich2021openhaystack` | inproceedings | PETs 2021, DOI 10.2478/popets-2021-0045 | Primary — peer-reviewed |
| `heinrich2022airguard` | inproceedings | ACM WiSec 2022, DOI 10.1145/3507657.3528546 | Primary — peer-reviewed |
| `ryan2013ble` | inproceedings | USENIX WOOT 2013 | Primary — peer-reviewed workshop. WOOT is associated with USENIX Security and accepted in the published-whitepaper category. |
| `nguyen2020bleedingtooth` | misc | Google Project Zero advisory + Intel SA-00435 (2020), howpublished includes both | **Borderline by strict reading**, but qualifies as primary under CONTRIBUTING.md's "vulnerability records — vendor security advisories (with version pin and date)" allowance: Intel SA-00435 is a numbered vendor security advisory; the Google P0 entry is a coordinated-disclosure advisory tied to CVE-2020-12351/12352/24490. The cite explicitly records both. **Recommend keep**; the entry is honest about its dual nature and the CVE record is authoritative. |
| `antonioli2023bluffs` | inproceedings | ACM CCS 2023, DOI 10.1145/3576915.3623066 | Primary — peer-reviewed (ACM CCS is in CONTRIBUTING.md's allowlist) |
| `cauquil2018btlejack` | misc | DEF CON 26 / Hardwear.io 2018 + project repo | Primary by CONTRIBUTING.md's "Refereed conference talks — DEF CON (with published whitepaper)" allowance. The DEF CON 26 talk has associated published slides and the project repo provides the technical implementation record. |
| `dult-spec-2024` | misc | Bluetooth SIG DULT Specification (2024) | Primary — standards-body specification |
| `rfc7844` | misc | IETF RFC 7844 (2016) | Primary — IETF RFC |

### Recommended actions on citations

1. **`seri2017blueborne`** (`references.bib:101–107`) — augment the `note` field to record the CVE list (CVE-2017-0781 / 0782 / 0783 / 0785 / 1000250 / 1000251 / 8628 / 14315) and reference the per-vendor advisories that incorporate the disclosure (Android Security Bulletin 2017-09; Linux kernel BlueZ patches; MS17-025; Apple iOS 10). This converts the entry from "vendor whitepaper" to "vendor whitepaper coupled with multiple vendor advisories" — fully compliant with CONTRIBUTING.md.
2. **`nguyen2020bleedingtooth`** (`references.bib:158–169`) — note already records "INTEL-SA-00435" and the three CVEs. **No change required.** The entry is honest about its dual-source nature.
3. **`garbelini2021braktooth`** (`references.bib:93–99`) — augment `note` to enumerate the 16 CVEs and their CVSS scores and to point at the per-vendor advisories. This is the same pattern as the BlueBorne fix.

### Operational-rule cross-references (supplementary check)

The `tools/rules/` ID cross-references (`BT-PERSISTENT-NAMED-IN-SL1`, `BT-PERSISTENT-RANDOM-IN-SL1`, `BT-MEDICAL-DEVICE`, `BT-TRACKER-NAME`, `BT-CUSTOMER-NAME`) appear 38 times across §05, §08, and `attacks.yaml`. Each reference is **ID + brief description only** — no rule contents are pasted. This complies with hard rule 5 of `.claude/agents/ew-monograph-author.md` ("Cross-reference them by ID and a brief description, but the rule contents stay private").

---

## Template adherence

### §01 Overview — `01_overview.md`
**Required headers per `_template/01_overview.md`:** What this protocol is / Where it is deployed / Layered stack / Roles in the protocol / Deployment surface relevant to EW / Out of scope.
**Present:** All six headers, in order. Each is substantive (not stub).
**Notable strengths:** Layered-stack diagram is rendered as ASCII (not screenshotted from the spec). Two stacks shown (BR/EDR + LE) which is correct because they are independent radios.
**Divergences:** None of consequence. The "Roles in the protocol" section includes a typical-flow numbered sequence (5 steps) which is a Mermaid-equivalent narrative — within the template's intent.

### §02 Frames — `02_frames.md`
**Required:** frame-index table at top, then per-frame subsections with byte-layout ASCII + field tables + identifiers exposed + notes.
**Present:** Frame index at lines 18–55 (33 frame types). Per-frame subsections all use the prescribed shape — Layer / Direction / Spec reference / Byte layout / Field table / Identifiers exposed / Notes.
**Divergences:** Section orders BR/EDR Baseband → LE Link Layer → Extended Advertising → LE Coded PHY → Isochronous → Host-side. Reasonable; not in the template, but better than alphabetical.
**Open TODOs the §02 author left at lines 1054–1070:** four self-flagged items (LL_ENC_REQ/RSP byte layout, Extended Header Flags errata, CTE PDU body, LL_FEATURE bitmask). These are legitimate forward-references and the author was correct to flag rather than guess. Carry to v0.2.0.
**Notable strengths:** ASCII diagrams use the RFC 793 32-bits-per-row convention consistently.

### §03 Identifiers — `03_identifiers.md`
**Required:** identifier-index table, then per-identifier subsections with Encoding / Stability / Linkability / Privacy class / Operator control / Known leakage incidents.
**Present:** Identifier index at lines 14–53 (38 identifiers). Per-identifier subsections all carry the prescribed sub-headers; spot-checked `bd-addr` (lines 59–113), `le-rpa` (522–574), `eir-manufacturer-data` (337–365), `mesh-network-id` (1287–1313). Compliant.
**Divergences:** Adds two final subsections — "Cross-protocol linkages" (1421–1457) and "§02 inconsistencies noted during §03 authoring" (1461–1488). Both are useful additions; neither breaks the template. The §02-inconsistencies block is an honest forward-flag — keep.
**Two embedded TODO blocks** at lines 92–96 and 1438–1443 about the BD_ADDR / Wi-Fi MAC offset citation. The §03 author is honest that no primary source has been located. Status is correctly held — should not be promoted to "accepted" until either the source is found or the claim is softened.

### §04 Emission controls — `04_emission_controls.md`
**Required:** control-index table, then per-control subsections with What it controls / Spec ref / Default per spec / Real-world default / Operator API / Effectiveness against passive listeners / Effectiveness against active attackers / Failure modes / Related identifiers.
**Present:** Control index at lines 22–59 (36 controls). Per-control subsections compliant; spot-checked `discoverable-mode-control` (65–127), `hci-set-rpa-timeout` (592–649), `payload-rotation-discipline` (700–756). All carry the full prescribed sub-header set.
**Divergences:** Closing "Cross-cutting notes" (1763–1796) and "Flags" (1799–1829) sections are useful editorial additions; the "Flags" section is the author's self-audit raising four control-ID style concerns that the user should resolve. Carry forward.
**Notable item:** §04 closes with an 8-item "TODO list" (1833–1865) that is the author's running inventory. Consistent with the workflow.

### §05 Attacks — `05_attacks.md`
**Required:** attack-index table, then per-attack subsections with Class / Severity / First disclosed / Affected revisions / Preconditions / Technique / Impact / Detection signature / Real-world reports / Defenses.
**Present:** Attack index at lines 17–35 (15 attacks). Per-attack subsections all carry the full prescribed sub-header set; spot-checked `knob` (39–142), `injectable` (750–853), `airtag-stalking` (1052–1146). Compliant.
**Divergences:** None structural. The closing "TODO items" block (1484–1519) is the author's running inventory.

### §06 Defenses — `06_defenses.md`
**Required:** per-layer subsections (Protocol / Implementation / Operator / Ecosystem) each with defense-index table and per-defense subsections (Mechanism / Spec ref / Threats addressed / Bypass conditions / Adoption rate / Operational cost or Standardization status).
**Present:** Single top-level defense index at lines 18–40 (18 defenses), then layer-grouped subsections: Protocol-level (43–379), Implementation-level (381–688), Operator-level (689–910), Ecosystem / regulatory (912–969). Per-defense subsections compliant.
**Divergence (minor):** The template prescribes a per-layer index. §06 uses a single combined index up front and labels each row's Layer column. This is a *better* organization for the reader and is not template-violating in spirit. **Recommend keep as-is.**
**Closing self-audit at lines 971–1035:** explicit defense-ID consistency check against `attacks.yaml` (clean) plus three flagged cross-section consistency observations. This is exactly the discipline the §06 author was supposed to do — keep.

### §07 Vulnerabilities — `07_vulnerabilities.md`
**Required:** CVE index → failure-mode taxonomy → open vulnerabilities → vendor-advisory vs spec-level matrix.
**Present:** CVE index at lines 22–43 (20 CVEs across 6 attack families). Failure-mode taxonomy at 49–423 (7 classes — extends template's "few classes" into a numbered taxonomy). Open vulnerabilities at 426–490. Vendor-advisory vs spec-level matrix at 494–529.
**Divergences:** Adds a "Class 4 — Identifier-rotation inadequacy by design" and a "Class 5 — Connection-state injection" that have *no assigned CVEs*. This is the right call (the §07 author writes "Including it alongside CVE-bearing classes is deliberate. The CVE index captures what has been formally cataloged. The taxonomy should also capture what has been formally demonstrated to cause privacy harm through published research, even when the CVE process declines to assign an identifier") and is honestly framed in section text at 290–297. Compliant in spirit.
**Notable item:** Closing "Key observation on bilateral fix requirements" and "Key observation on spec vs. vendor responsibility" prose at 510–529 are the analytical contribution; this is what the template asks for.

### §08 Mitigations — `08_mitigations.md`
**Required:** 6 role subsections (Vendor / Integrator / Operator / End-user / Regulator / standards body / Privacy-advocacy / policy) plus cross-reference matrix.
**Present:** All 6 role subsections (lines 30–207, 210–340, 344–485, 488–574, 578–727, 730–836). Cross-reference matrix at 839–905.
**Divergences:** The §08 framing paragraph at lines 12–26 makes an explicit pre-section statement about which classes belong to which roles' fix surfaces. This is a useful addition; not template-required but template-compatible.
**Critical issue:** see "MUST-FIX 1" below — the §08 cross-reference matrix is missing the column for `bluesnarf-bluejack-historical`. The matrix preamble at line 848 abbreviates 14 attack IDs in column headers, but §05 catalogs **15 attacks**.

### §09 Open questions — `09_open_questions.md`
**Required:** discrete numbered subsections each with Symptom / Root cause / Why not fixed / Proposed remediation / Standards-body venue / Open question; standing items at end.
**Present:** 10 numbered subsections (OQ-01 through OQ-10) plus three standing items (A, B, C) at the end. Each OQ entry carries all prescribed sub-headers; spot-checked OQ-01, OQ-04, OQ-07. Compliant.
**Divergences:** None. The "Standing items" section at lines 697–807 mirrors the template's "Standing items" exactly.
**Notable strength:** Each OQ ends with a concrete "Open question" statement formatted as a research / measurement question — easy to lift into IETF I-Ds, NIST comments, or EFF policy briefs as the template intent describes.

---

## Cross-section ID consistency

### Defense IDs (`attacks.yaml` ↔ §06)

Extracted defense IDs from `attacks.yaml` `attacks[].defenses` arrays (15 attack entries scanned):
```
apply-bt-security-patches, dult-compliance, encrypted-advertising-data,
enforce-ble-link-encryption, enforce-bt-enable-on-demand,
enforce-min-key-entropy, enforce-mutual-auth, enforce-secure-connections-mode,
hci-access-control, monitor-ll-control-anomalies, name-omission-policy,
payload-rotation-concurrent-with-rpa, prefer-lesc-pairing,
reject-legacy-pairing-fallback, restrict-obex-unauthenticated-access,
segment-ble-medical-devices, tracker-detection-policy, tscm-ble-scanning
```
Total: 18 unique IDs.

§06 defines exactly these 18 IDs in its index (lines 22–39). **Zero mismatches.** §06's own self-audit at lines 976–988 confirms the same enumeration. ✓

### Control IDs (`identifiers.yaml` ↔ §04)

Extracted control IDs from `identifiers.yaml` `identifiers[].emission_controls` arrays:
```
adv-type-selection, advertising-disable, broadcast-code-out-of-band-distribution,
broadcast-code-rotation-policy, broadcast-id-session-refresh,
connection-lifetime-control, connection-parameter-negotiation,
connection-required, discoverable-mode-control, ext-adv-set-minimization,
hci-access-control, hci-le-set-connectionless-cte-transmit-enable,
hci-le-set-host-channel-classification, hci-set-advertising-data,
hci-set-random-address, hci-set-rpa-timeout, hci-write-cod,
hci-write-extended-inquiry-response, hci-write-local-name,
irk-distribution-flag, le-address-type-selection, le-audio-bis-controls,
le-rpa-enable, le-secure-connections-pairing, ll-privacy-mode,
manufacturer-data-omission-policy, mesh-iv-update-control, mesh-key-refresh,
mesh-reprovisioning, name-omission-policy, non-discoverable-mode,
passive-scan-mode, payload-rotation-discipline, service-uuid-omission-policy,
tx-power-omission-policy, vendor-hci-command-restriction
```
(36 unique control IDs.)

§04 defines all 36 in its index at lines 22–59. **Zero mismatches.**

**Style observations (§04 author already flagged these at lines 1799–1829):**
1. `non-discoverable-mode` is structurally the same HCI command (`HCI_Write_Scan_Enable`) as `discoverable-mode-control`. Both control IDs exist because `identifiers.yaml` references both. **SHOULD-FIX:** in v0.2.0, consolidate to a single `discoverable-mode-control` with sub-states, OR rename `non-discoverable-mode` to `inquiry-scan-suppression` to make the distinction sharper. The §04 author flagged this at lines 1805–1810 — surface their flag here, do not re-litigate.
2. `le-rpa-enable` collapses two conceptually separate functions (own-RPA generation + peer-RPA resolution). §04 author flagged at 1812–1819. Consider splitting in v0.2.0.
3. `hci-set-rpa-timeout` is shorthand for `HCI_LE_Set_Resolvable_Private_Address_Timeout`. Acceptable as a shorthand; §04 author flagged at 1821–1824. No action.
4. `ll-privacy-mode` is a host-issued HCI command, not an LL primitive. Mild misnomer; §04 author flagged at 1826–1829. Consider rename to `peer-privacy-mode` in v0.2.0 to match HCI command name `HCI_LE_Set_Privacy_Mode`.

### §08 matrix columns ↔ §05 attacks + §07 failure-mode classes

§05 catalogs **15 attacks**:
```
knob, bias, ble-legacy-tk-recovery, blueborne, bleedingtooth, braktooth,
sweyntooth, injectable, rpa-cross-payload-correlation, findmy-anon-tracking,
airtag-stalking, bluffs, btlejack, e0-cipher-deprecated,
bluesnarf-bluejack-historical
```

§08 matrix preamble at lines 848 enumerates **14 attack abbreviations**:
```
knob, bias, tk, bborne, btooth, brktooth, swntooth, inj, rpa-corr,
findmy, airtag, bluffs, btlejack, e0
```

**Missing: `bluesnarf-bluejack-historical`** — no abbreviation listed in the legend, no column in the matrix table.

§07 failure-mode classes: **C1, C2, C3, C4, C5, C6, C7** (7 classes). §08 matrix abbreviation legend at line 850 enumerates all 7. ✓

### §08 mitigation-ID style consistency

All 50 mitigation row labels follow `<role>-<descriptive-kebab-case>` consistently:
- Vendor: `vendor-memory-safe-firmware`, `vendor-fuzz-testing`, ... (10 rows)
- Integrator: `integrator-bt-off-by-default`, ... (8 rows)
- Operator: `operator-bt-off-policy`, ... (9 rows)
- End-user: `enduser-bt-off-habit`, ... (7 rows)
- Regulator: `reg-sig-fuzz-gate`, ... (9 rows)
- Advocacy: `adv-dult-mandate-advocacy`, ... (7 rows)

Style is **internally consistent**. No fixes required.

---

## Prose quality

### Tone consistency

§01 establishes a measured, technical-explainer voice ("two air interfaces with distinct PHY/MAC designs that share a brand name and a governance body but are otherwise independent radio systems"). This tone is sustained reliably across §02–§07.

§08 shifts to a more prescriptive register ("Vendors should..." / "Integrators must..."). This is appropriate for a Mitigations section and the §08 framing paragraph at lines 12–26 makes the shift explicit.

§09 returns to the measured register and sustains it. The "Open question" sub-blocks frame each ask as a research question rather than an advocacy demand — appropriate for the standards-body audience.

**No tone drift observed worth flagging.**

### Section intros (orientation paragraphs)

| Section | Intro paragraph present? | Quality |
|---|---|---|
| §01 | Yes — three opening paragraphs frame Bluetooth as two distinct radio systems. | Strong |
| §02 | Yes — lines 3–14, frames the parser-implementation goal and notes byte-layout convention. | Strong |
| §03 | Yes — lines 3–8, links forward to identifiers.yaml and back to §02. | Strong |
| §04 | Yes — lines 3–16, sets up the "three-number framing" (spec default / real-world default / operator-accessible API) which is the EW contribution of the section. | Strong |
| §05 | Yes — lines 3–13, explains relationship to attacks.yaml and severity vocabulary. | Strong |
| §06 | Yes — lines 3–14, frames defenses by enforcement layer and links to §08. | Strong |
| §07 | Yes — lines 3–7, distinguishes from §05 (CVE-anchored vs. narrative). | Strong but brief |
| §08 | Yes — lines 3–26, explicit framing paragraph with class-to-role mapping. | Strong |
| §09 | Yes — lines 3–11, frames as standards-body / regulatory / advocacy hook. | Strong |

**All nine sections have substantive 2–4 paragraph intros.** No section jumps directly into content without orientation.

### Acronym expansion (first-occurrence in each section)

**§01:** Several acronyms appear in prose without first-occurrence expansion:
- **HFP, A2DP, AVRCP, OBEX** at line 64 (consumer audio bullet) — expanded only obliquely later via spec section refs.
- **LC3** at line 35 — not expanded (it is "Low Complexity Communication Codec").
- **TWS** at line 53 — not expanded (it is "True Wireless Stereo").
- **CGM** at line 69 — *is* expanded at line 41.
- **DAS** at line 17 (lessons-learned style note). N/A — line 17 is in CLAUDE.md context, not §01.

**§02:** SCO, ACL, CRC, FEC are introduced without expansion in the index table at lines 24–29; expanded in the per-frame subsections that follow. Acceptable because the index table is a reference grid.

**§03–§09:** Acronym practice is consistent — first-occurrence expansion in narrative prose with subsequent unexpanded use.

**Recommendation:** A SHOULD-FIX pass on §01 to expand HFP, A2DP, AVRCP, OBEX, LC3, TWS at their first occurrence improves accessibility for the policy / privacy-advocacy audience that the monograph explicitly targets in `.claude/agents/ew-monograph-author.md`. Treatment for v0.2.0; not blocking.

### Awkward constructions / run-ons

A small number of long sentences across §03, §05, and §07; none rises above NIT. Specific items:

- **§03 line 92–96** — the embedded TODO is a multi-line angle-bracketed prose block inside a Linkability subsection. This is correct flagging discipline but reads awkwardly mid-paragraph. *Suggestion:* in v0.2.0 move the TODO to a section-end block (the §03 author has already done this for the Cross-protocol linkages subsection at lines 1438–1443 — apply the same pattern here).

- **§05 line 95–97** — sentence splits across 3 lines and inserts a parenthetical: "This attack targets the LMP layer (Vol 2 Part C), which runs in the controller and is not accessible to the host software stack." Reads correctly but is dense. *Suggestion:* split into two sentences in v0.2.0.

- **§07 line 297** — "even when the CVE process declines to assign an identifier" — slightly editorialized phrasing for a reference work. *Suggestion:* "even when no CVE identifier has been assigned" is more neutral.

- **§08 line 88** — "creates an auditable accountability surface" — verb-heavy phrase. *Suggestion:* "creates an auditable accountability record."

These are all NITs.

---

## Findings classified

### MUST-FIX

1. **§08 cross-reference matrix is missing a column for `bluesnarf-bluejack-historical`.**
   - File:line: `08_mitigations.md:848` (legend) and `08_mitigations.md:852–905` (matrix body).
   - Problem: §05 catalogs 15 attacks but the §08 matrix abbreviates 14 in its column legend and provides 14 attack-ID columns in the matrix body. `bluesnarf-bluejack-historical` is missing.
   - Suggested fix: Add abbreviation `bsnarf` to the legend at line 848 and add a matrix column. Most §08 mitigation rows will be blank for `bsnarf` because the attack is a historical low-severity entry covered exclusively by `restrict-obex-unauthenticated-access` (§06). The non-blank cell is for whichever §08 row corresponds to OBEX restriction — either `vendor-cve-patch-sla` (the deprecation pattern), or no row at all if §08 chose not to call out a per-mitigation entry for restrict-obex. If the latter, document the empty column in the matrix preamble.

### SHOULD-FIX

2. **§04 self-flagged control-ID style inconsistencies.**
   - `04_emission_controls.md:1799–1829` — the §04 author surfaces four control-ID style observations but does not correct them. The user's review brief mentions `non-discoverable-mode` as redundant with `discoverable-mode-control`; that is item 1 of the §04 self-flag.
   - Suggested fix in v0.2.0: consolidate `non-discoverable-mode` into `discoverable-mode-control` with sub-states, OR rename to `inquiry-scan-suppression` for clarity. Either way, update `identifiers.yaml` references in lockstep.

3. **§02 four open TODOs awaiting v0.2.0 work.**
   - `02_frames.md:1054–1070` — LL_ENC_REQ/RSP byte layout, Extended Header Flags errata verification, CTE PDU body, LL_FEATURE bitmask table.
   - Suggested fix: address each in v0.2.0; none blocks v0.1.0 acceptance.

4. **§03 BD_ADDR / Wi-Fi MAC offset citation gap.**
   - `03_identifiers.md:92–96` and `03_identifiers.md:1438–1443` — claim of cross-protocol address-offset linkage on dual-radio chipsets is asserted as "widely observed implementation characteristic" but not cited to a peer-reviewed primary source.
   - Suggested fix: either locate a primary source (the §09 OQ-07 open question is exactly this gap and the right home for the unresolved version), or soften the §03 prose to "anecdotally observed in commodity chipset OUI assignments — primary measurement gap noted in §09 OQ-07." Currently the inline TODO blocks correctly mark the gap; v0.2.0 should either resolve them or migrate the assertion to OQ-07's open-question statement only.

5. **§04 8 open TODOs awaiting v0.2.0 measurement-gap citations.**
   - `04_emission_controls.md:1833–1865` — discoverable-mode field-prevalence measurement, EIR adoption rate measurement, hop-sequence predictability quantification, Auracast Broadcast_Code distribution analysis, Broadcast_Code rotation practices, Broadcast_ID stability, mesh key refresh rates, and one auto-re-discoverability case study.
   - Suggested fix: each is a measurement-gap citation that v0.2.0 should attempt to source. The §09 open-questions framing already absorbs these as standing measurement asks (OQ-01, OQ-05, OQ-08). Acceptable to defer.

6. **§06 5 open TODOs awaiting v0.2.0.**
   - `06_defenses.md:990–1006` — measurement-gap citations for LESC weak-RNG prevalence, KNOB errata patch rate, BR/EDR SC vs Legacy split, LESC vs Legacy deployment, FDA 2023 medical device cybersecurity guidance.
   - Suggested fix: same pattern as §04 TODOs.

7. **§06 three cross-section consistency flags surface real `attacks.yaml` items the user should resolve.**
   - `06_defenses.md:1010–1035` — flags that `bleedingtooth` is missing `enforce-bt-enable-on-demand`, `bluffs` overstates `enforce-min-key-entropy`, and `injectable` could include `segment-ble-medical-devices`. Should be reviewed and either reflected in `attacks.yaml` or explicitly closed.
   - Suggested fix: a 3-line `attacks.yaml` edit. **Coordinate with the parallel `rf-protocol-vuln-specialist` content fact-check** — this is the kind of attacks.yaml polish that the content reviewer is more authoritative on. Surface the flag here; do not edit.

8. **§09 10 open-question TODOs.**
   - `09_open_questions.md` — each OQ ends with an explicit "Open question" research/measurement statement. These are the §09 author's intentional carry-forward items, not authoring TODOs. **No action needed**; flagged for completeness.

9. **Three borderline citation entries should have their `note` fields strengthened.**
   - See "Recommended actions on citations" above. `seri2017blueborne` and `garbelini2021braktooth` should enumerate associated CVEs and per-vendor advisories in their `note` fields. `nguyen2020bleedingtooth` already does so.

### NIT

10. **§01 first-occurrence acronyms** — HFP, A2DP, AVRCP, OBEX, LC3, TWS introduced without expansion. Suggested expansions: HFP (Hands-Free Profile), A2DP (Advanced Audio Distribution Profile), AVRCP (Audio/Video Remote Control Profile), OBEX (Object Exchange), LC3 (Low Complexity Communication Codec), TWS (True Wireless Stereo).

11. **§03 inline TODO formatting** — the multi-line angle-bracketed TODO at lines 92–96 reads awkwardly mid-paragraph. v0.2.0: either move to a section-end TODO block (the pattern used at lines 1438–1443) or convert to a single-line `<TODO: ...>` marker.

12. **§07 line 297 phrasing** — "even when the CVE process declines to assign an identifier" reads slightly editorialized. Suggested rewording: "even when no CVE identifier has been assigned."

13. **§08 line 88** — "creates an auditable accountability surface" — verb-heavy. Suggested rewording: "creates an auditable accountability record."

14. **§05 entry `bluesnarf-bluejack-historical`** — the citation policy is honestly handled (the entry notes "No primary academic paper is cited for this entry — the original 2003 advisories pre-date this monograph's citation scope"). NIT only: a footnote citing the SIG's own historical OBEX errata documentation (Core 1.2 release notes) would tighten this, but is not required.

15. **README.md status-notes line 80** — repeats "0 defense-id mismatches with attacks.yaml flagged" — minor wording ("flagged" is redundant when the count is 0). Suggested rewording: "no defense-id mismatches with attacks.yaml". NIT only.

---

## Summary

The Bluetooth monograph is in good shape for promotion past peer-review. Citation discipline is strong (19 BibTeX entries; 17 unambiguously primary; 2 borderline that I recommend keeping with documented notes; 0 failing entries). All nine sections adhere to their templates; all 18 defense IDs and all 36 control IDs resolve cleanly across `attacks.yaml`, `identifiers.yaml`, §04, and §06. The single must-fix is a missing matrix column in §08 for the `bluesnarf-bluejack-historical` attack — a one-line edit. The should-fix backlog is dominated by self-flagged TODOs the §02–§09 authors already inventoried (measurement-gap citations and four §04 control-ID style items), which v0.2.0 should chase but which do not block v0.1.0 acceptance. Tone is consistent across sections; section intros are uniformly substantive; the only acronym-expansion gap is in §01 where six profile acronyms (HFP/A2DP/AVRCP/OBEX/LC3/TWS) are introduced without first-occurrence expansion. Overall posture: ACCEPT-WITH-MINOR-FIXES — proceed to v0.1.0 acceptance after the §08 matrix column is added; defer the rest to v0.2.0.
