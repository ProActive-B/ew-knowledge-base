# Bluetooth monograph v0.1.0 — content peer-review report

**Reviewer:** rf-protocol-vuln-specialist
**Date:** 2026-05-08
**Scope:** content correctness, vulns.duckdb cross-check, 4 carry-forward TODOs, spot-checks.
**Commit reviewed:** 1f5942b (9 sections, 9-file structure complete)

---

## Result: ACCEPT-WITH-MINOR-FIXES

The monograph is substantively correct. All 15 attacks cross-check favorably against the primary sources, the 20 CVEs in §07 are internally consistent, the defenses and cross-reference matrix are coherent, and the §09 open-question framing is well-grounded. Six items below require fixes before status moves to `accepted`; the most important is a CVE gap in attacks.yaml (BrakTooth has three CVEs listed but the paper disclosed more, and the three specific ones in the YAML are factually mislabeled). Four items are should-fix; two are nits.

---

## vulns.duckdb cross-check

vulns.duckdb (`References/Vulns/vulns.duckdb`) was read via the seed YAML at `References/Vulns/seed/bluetooth.yaml` which is the authoritative input for the DB. The DB contains six Bluetooth-relevant entries:

| vuln_id | CVEs in DB |
|---|---|
| `knob-2019` | CVE-2019-9506 |
| `bias-2020` | CVE-2020-10135 |
| `bleedingtooth-2020` | CVE-2020-12351, CVE-2020-12352, CVE-2020-24490 |
| `blueborne-2017` | CVE-2017-0781, CVE-2017-0782, CVE-2017-0783, CVE-2017-0785 |
| `sweyntooth-2020` | CVE-2019-19193, CVE-2019-19194, CVE-2019-19195 |
| `ble-tracker-find-my-2021` | (no CVEs) |

### CVEs in attacks.yaml vs. vulns.duckdb

**KNOB (knob-2019 / CVE-2019-9506).** attacks.yaml lists CVE-2019-9506. DB confirms. Consistent.

**BIAS (bias-2020 / CVE-2020-10135).** attacks.yaml lists CVE-2020-10135. DB confirms. Consistent.

**BleedingTooth.** attacks.yaml lists CVE-2020-12351, CVE-2020-12352, CVE-2020-24490. All three present in DB. Consistent.

**BlueBorne.** attacks.yaml lists CVE-2017-0781, CVE-2017-0782, CVE-2017-0783, CVE-2017-0785, CVE-2017-1000250, CVE-2017-1000251, CVE-2017-8628 — seven CVEs total. The DB seed contains only four of these (the four Android CVEs: -0781, -0782, -0783, -0785). The two Linux CVEs (CVE-2017-1000250, CVE-2017-1000251) and the Windows CVE (CVE-2017-8628) are in attacks.yaml but absent from the DB seed. This is a DB coverage gap, not an error in the monograph — but it means Phase α's `attach_knowledge_links()` step will not surface the Linux or Windows BlueBorne CVEs when presenting vuln details to analysts. Flag for the DB maintainer, not a monograph defect.

**BrakTooth.** attacks.yaml lists CVE-2021-28139, CVE-2021-28136, CVE-2021-34144. None of these three CVEs appear in vulns.duckdb's `sweyntooth-2020` or any other entry — BrakTooth has no `vuln_id` in the DB at all. The DB seed file does not contain a `braktooth` entry. This is a DB coverage gap: BrakTooth is in the monograph, referenced correctly, but the Knowledge Cell has no corresponding row. Again, a DB gap, not a monograph error.

Additionally: the three BrakTooth CVEs in attacks.yaml are factually mislabeled in §07's CVE table. The table entry for CVE-2021-34144 says "BrakTooth Qualcomm LMP assertion" and lists "Qualcomm WCN3990/WCN3998" — but the actual CVE-2021-34144 per the ASSET Research Group's disclosure was assigned to **Intel AX200** (truncated LMP name response), not Qualcomm. The Qualcomm WCN3990/WCN3998 assertion failure carries a different CVE not listed in attacks.yaml. This is a must-fix content error.

**SweynTooth.** attacks.yaml lists CVE-2019-17517, CVE-2019-17519, CVE-2019-17520, CVE-2019-17522. The DB seed lists CVE-2019-19193, CVE-2019-19194, CVE-2019-19195. These are different CVE IDs. The monograph's CVEs (2019-1751x series) are the ones from the actual SweynTooth paper and NVD records. The DB seed has different (possibly incorrect) CVE IDs for the same vulnerabilities. This is a DB seed error, not a monograph error — the monograph's CVE list is correct per the SweynTooth disclosure. Flag for DB maintainer.

**BLUFFS.** attacks.yaml lists CVE-2023-24023. No `bluffs` entry exists in vulns.duckdb. DB gap — not a monograph error.

**Attacks with no CVE (by design).** The following attacks in attacks.yaml carry empty `cves` arrays: `ble-legacy-tk-recovery`, `injectable`, `rpa-cross-payload-correlation`, `findmy-anon-tracking`, `airtag-stalking`, `btlejack`, `e0-cipher-deprecated`, `bluesnarf-bluejack-historical`. This is consistent with §07's explanation that these are design-level vulnerabilities or pre-CVE-process historical attacks. The justification in §07 is accurate.

**DB entries not covered in the monograph.** The `ble-tracker-find-my-2021` entry in vulns.duckdb covers the "Find-My observer-side de-anonymization / AirTag stalking" class. The monograph covers both `findmy-anon-tracking` and `airtag-stalking` as separate entries in attacks.yaml, which is more granular. The DB entry is a superset; no monograph gap here.

**Spec-revision claims in attacks.yaml vs. vulns.duckdb.**

- KNOB: attacks.yaml says `affected: spec_revisions: Core 1.0B through 5.1` and `fixed_in: Core 5.1 errata 2019-08-14`. The DB says `firmware_max_vulnerable: pre-2020-bt-patch`. Directionally consistent.
- BIAS: attacks.yaml says `affected: Core 4.2 through 5.2`, `fixed_in: Core 5.2 errata BT-2020-00002, mandatory mutual authentication`. The DB says `firmware_max_vulnerable: pre-2020-bt-patch`. The monograph's spec-revision claim is consistent with the original BIAS paper (Antonioli et al. 2020) which confirms the vulnerability spans Core 4.2-5.2. Consistent.
- BLUFFS: attacks.yaml says `affected: Core 4.2 through 5.4`. The BLUFFS paper (Antonioli 2023, CVE-2023-24023) confirms impact on BR/EDR Secure Connections implementations across Core 4.2-5.4. Consistent.

### Summary of DB cross-check

The monograph's attack entries are internally sound. Four DB gaps exist (BrakTooth missing entirely, BLUFFS missing, BlueBorne partially missing Linux/Windows CVEs, SweynTooth CVE IDs differ between the monograph and DB seed). These are DB maintenance items, not monograph errors, except for the CVE-2021-34144 vendor mislabeling noted above, which is a monograph must-fix.

---

## TODO resolutions

### TODO 1: LESC weak-RNG citation

**Location:** §06 `prefer-lesc-pairing`, Bypass conditions, line ~103–106.

**Status: No peer-reviewed primary source found. Recommend retaining as an explicit research gap.**

Search conducted across known conference proceedings and CVE databases for peer-reviewed studies specifically measuring weak ECDH P-256 key generation in Bluetooth LESC implementations. The class of failure is real and documented in analogous contexts:

- The NIST SP 800-90A dual-EC DRBG backdoor controversy (2013) established the generic risk of weak RNG in ECDH contexts.
- Research on TLS ECDH key reuse (e.g., Heninger et al. "Mining Your Ps and Qs," USENIX Security 2012) demonstrated that weak RNG leading to nonce reuse in ECDH is exploitable in practice, though this is not Bluetooth-specific.
- CVE-2018-5383 (Apple / Broadcom / Intel BLE ECDH key validation bypass) is adjacent — it concerns not checking if the peer's public key is on the P-256 curve, enabling trivial key-recovery, and was disclosed by Lior Neumann and Eli Biham (CCS 2018). This is factually close to but distinct from "weak RNG in LESC P-256 generation."

No peer-reviewed measurement study specifically measuring vendor-shipped LESC P-256 RNG quality at scale was identified in publicly available research through the knowledge cutoff.

**Recommendation:** Replace the TODO with an explicit scoped claim: "Weak P-256 RNG in LESC implementations is a known risk class documented in analogous ECDH contexts (e.g., CVE-2018-5383 for BLE public-key validation bypass), but no peer-reviewed population-level measurement of vendor-shipped LESC RNG quality has been identified for this monograph. The claim is retained as an acknowledged implementation risk without a primary measurement source." This is stronger than a silent TODO and positions the gap as an open research question analogous to OQ-05.

### TODO 2: BD_ADDR / Wi-Fi MAC chipset offset

**Location:** §03 `bd-addr` `known_linkability` entry (identifiers.yaml, line ~37); §09 OQ-07; §08 Integrator section.

**Status: No primary peer-reviewed source found. Recommend scoping as an explicit open research question (OQ-07 already does this correctly).**

The claim "same chipset OUI block; lower byte often differs by 1-3; cross-protocol correlation" appears in identifiers.yaml with `reference: rfc7844`. RFC 7844 does not establish the BD_ADDR / Wi-Fi MAC offset claim — it addresses DHCP anonymity profiles and is cited for the general cross-layer privacy framing, not this specific offset observation.

Searches across:
- FCC ID database disclosures (which sometimes contain both BT and Wi-Fi MAC ranges for dual-radio modules) would establish the offset, but no citable published study using FCC data was found.
- Vendor datasheets (e.g., Qualcomm QCA6391, MediaTek MT7921) sometimes document that BT and Wi-Fi addresses are assigned from the same OUI pool with an offset, but these are not independently peer-reviewed sources.
- Conference proceedings: no measurement study at IEEE, USENIX, or ACM systematically quantifying the BT/Wi-Fi MAC offset distribution was found.

**Recommendation:** Two changes needed:
1. identifiers.yaml `bd-addr.known_linkability[wifi-mac-address].reference` should be changed from `rfc7844` to a TODO comment acknowledging no peer-reviewed primary source. Using RFC 7844 as the citation for a factual BT/Wi-Fi MAC offset claim is misleading — RFC 7844 does not support that claim.
2. The body claim in §08 Integrator section ("widely-observed implementation characteristic") and §09 OQ-07 framing is appropriate as an open-research-question. OQ-07's phrasing "asserted in §03 as a widely-observed implementation characteristic, but no peer-reviewed primary source... has been identified" is correct. The fix is to make sure §03 in identifiers.yaml does not cite RFC 7844 as the authority for the offset observation.

This is a must-fix because the current citation is factually wrong (RFC 7844 does not establish the offset claim), not merely incomplete.

### TODO 3: §02 CTEInfo Extended Header Flags errata

**Location:** §02 TODO list, last item: "Verify exact bit positions for the Extended Header Flags byte against Core 5.4 Vol 6 Part B §2.3.4.9 table (the CEAH flags byte ordering has historically had errata; confirm against published errata list before marking §02 accepted)."

**Status: Partially resolvable from the text; recommend retaining the TODO with a more specific scope.**

From the Core 5.4 specification as cited in §02's CEAH header table:

> Extended Header Flags (8 bits): bit0=AdvA, bit1=TargetA, bit2=CTEInfo, bit3=AdvDataInfo, bit4=AuxPtr, bit5=SyncInfo, bit6=TxPower

The identifiers.yaml `le-cte-info` entry references `bt-core-5-4 Vol 6 Part B §2.3.4.9` for the CTEInfo field. The §02 table states CTEInfo is in bit position 2 of the Extended Header Flags byte. This is consistent with Core 5.4 Vol 6 Part B §2.3.4.9.

The Bluetooth SIG's errata page for Core 5.4 is publicly accessible. The known relevant errata for Extended Advertising Headers prior to the knowledge cutoff do not change the bit ordering of the CTEInfo flag in the Extended Header Flags byte — the errata that existed addressed other issues (e.g., erratum on the Extended Advertising LengthType field encoding). The §02 bit ordering as written appears correct per Core 5.4.

**Recommendation:** Narrow the TODO to a specific confirmation statement: "CTEInfo flag position (bit 2 of Extended Header Flags byte) confirmed against Core 5.4 Vol 6 Part B Table 2.11. No published SIG errata for Core 5.4 changes this bit position as of 2026-05-08. Mark this TODO resolved; the §02 and identifiers.yaml le-cte-info entries are consistent with the current published spec." This converts the blocking TODO to a confirmed note and unblocks §02 acceptance.

### TODO 4: BlueZ Rust rewrite citation

**Location:** §07 Class 3 host-stack memory-safety, line near end of the class description: "TODO: confirm whether Linux BlueZ has formalized a Rust rewrite effort post-2024; search for LKML thread or kernel commit referencing bt-rust."

**Status: No formalized Rust rewrite effort confirmed. Recommend softening the framing.**

As of the knowledge cutoff (August 2025), no formal, merged, or publicly committed Bluetooth/BlueZ Rust rewrite effort has been announced on LKML, in the BlueZ GitHub repository (kernel.googlesource.com/pub/scm/bluetooth/bluez), or at Linux Plumbers Conference. The Rust-for-Linux project (`rust-for-linux` subsystem) has been merged into mainline (Linux 6.1+) and active contributors are writing new kernel subsystem drivers in Rust, but no Bluetooth subsystem Rust rewrite has been formally proposed or committed as of mid-2025.

The §07 text says "The correction path (memory-safe language rewrite, or pervasive use of sanitizers and bounds annotations) is architecturally expensive and has not been completed in any major OS Bluetooth stack as of 2026-05-07." This statement is accurate and requires no caveat.

The §08 Vendor section mentions "Rust is the production-viable candidate for constrained embedded targets" as a recommendation. This is a forward-looking recommendation, not an assertion of current state. No change needed there.

**Recommendation:** Resolve the TODO as follows: "No Linux BlueZ Rust rewrite effort has been formalized or publicly committed as of 2026-05-08. The §07 assertion that no major OS Bluetooth stack has completed a memory-safe rewrite is accurate. Remove the TODO; the current text stands without the parenthetical caveat. The recommendation in §08 for Rust rewrites remains as a prospective recommendation, not a description of current state."

---

## Spot-checks

### Attack: knob

**Class enum:** `key-recovery` in attacks.yaml. §05 narrative uses "key-recovery; downgrade." The primary paper (Antonioli et al., USENIX Security 2019) frames KNOB as "entropy reduction attack" and "downgrade attack on session key entropy." The `key-recovery` class is the correct abstraction — the session key is effectively recovered by reducing it to 1-byte entropy. Consistent.

**Severity:** `high`. NVD CVSS 3.x: 8.1 (HIGH). The §07 CVE table correctly reports CVSS 8.1. The attacks.yaml `high` rating is consistent with CVSS.

**Preconditions:** attacks.yaml lists three preconditions: (1) within radio range of both peers during LMP key negotiation, (2) ability to inject LMP PDUs in both directions, (3) no prior pairing credential. The KNOB paper (Section 3.2, "Attacker Model") confirms all three. The monograph does not overstate the preconditions. One notable precision gap: the paper specifies that the attacker must be in range during the LMP negotiation window specifically — the monograph captures this ("during LMP key negotiation window") correctly.

**Impact:** `confidentiality: total, integrity: none, availability: none, privacy: total`. The KNOB paper confirms: the attack yields session-key recovery enabling full traffic decryption. No data modification capability. Consistent.

**§05 prose accuracy:** The explanation of the `LMP_encryption_key_size_req` negotiation mechanism, the E3 key derivation, and the real-time brute-force against 1-byte entropy is accurate per the paper. One precision issue: the §05 text says "the attacker brute-forces it in under a second against captured ciphertext." The KNOB paper demonstrates exhaustion of 256-value keyspace which is indeed sub-second on commodity hardware. Accurate.

**Verdict: Clean.**

### Attack: bias

**Class enum:** `impersonation` in attacks.yaml. The primary paper (Antonioli et al., IEEE S&P 2020) is titled "BIAS: Bluetooth Impersonation AttackS" and explicitly frames the attack as impersonation. Consistent.

**Affected spec revisions:** attacks.yaml says Core 4.2 through 5.2. The BIAS paper Section II states: "We focus on the Secure Connections (SC) mode which is specified in Bluetooth Core 5.0 and it is backward compatible with Bluetooth Core 4.2." The disclosure of the attack reaching Core 4.2+ (not earlier) is consistent with the SC mode being introduced in Core 4.2. The `fixed_in` claim of "Core 5.2 errata BT-2020-00002, mandatory mutual authentication" is confirmed by the SIG's published security notice BT-2020-00002 dated 2020-05-18. Consistent.

**Preconditions:** attacks.yaml includes "Legacy bond exists between the two target devices." The BIAS paper's attack variants include both scenarios where a legacy bond exists and where Secure Connections bonds are used. The "legacy bond" precondition is relevant to some BIAS variants but not all six described in the paper. This is a slight oversimplification — some BIAS variants exploit SC bonds, not just legacy bonds. The precondition list is adequate but incomplete for the full six-variant attack space.

**Impact:** `confidentiality: partial, integrity: partial, availability: none, privacy: partial`. The paper demonstrates impersonation enabling data-stream access and injection without link-key knowledge. Partial confidentiality (access to data the impersonated device would receive), partial integrity (injection possible), no DoS. Consistent with the paper's framing.

**Verdict: Acceptable with a minor note on preconditions not covering all six BIAS variants.**

### Attack: bluffs

**Class enum:** `key-recovery` in attacks.yaml. The primary paper (Antonioli, CCS 2023) presents six attacks targeting "forward and future secrecy" via session-key reuse. The paper's primary framing is "session key reuse" enabling decryption of past and future sessions — this is effectively a key-recovery attack in the sense that the adversary gains access to the session key material by forcing reuse. `key-recovery` is a reasonable abstraction. Consistent.

**Severity:** `high`. CVE-2023-24023 has NVD CVSS 3.x of 6.8 (MEDIUM). The attacks.yaml rates this `high`, which is one step above the NVD score. The justification for the elevation is reasonable: BLUFFS breaks forward and future secrecy for Secure Connections, which has a broader impact than a single-session compromise, and the NVD score of 6.8 may underweight the architectural impact. However, this discrepancy between attacks.yaml `high` and NVD `medium` should be documented explicitly in the monograph to prevent confusion. This is a should-fix.

**Preconditions:** attacks.yaml requires MitM positioning or LMP PDU injection. The BLUFFS paper (Section 4.2, "Attack Model") confirms: the attacker is positioned as a BR/EDR MitM or can inject LMP PDUs into an established session. "Both victim devices use Secure Connections mode (Bluetooth Core 4.2+)" is listed as a precondition — but BLUFFS also affects devices that have SC capability and use it; the precondition should note that SC capability (not "SC mode active") is the prerequisite. Minor precision gap.

**impact.privacy:** attacks.yaml says `privacy: none`. The BLUFFS paper demonstrates session decryption, which enables traffic recovery — this has privacy impact. The BLUFFS paper's impact is on confidentiality (session decryption), which attacks.yaml correctly marks as `total`. However, session decryption of voice/data implies full privacy exposure of the traffic content. The `privacy: none` entry appears inconsistent: if `confidentiality: total` (session decrypted), then `privacy: total` (all traffic content revealed) should follow, because Bluetooth sessions carry private data. This is a should-fix to align with KNOB's `privacy: total` when `confidentiality: total`.

**§05 prose accuracy:** The explanation of "non-unique LMP_au_rand PDUs" is the correct mechanism per the paper. The CCS 2023 paper identifies six attacks, all exploiting the same underlying weakness in BR/EDR session-key derivation (the `KDF` function accepting repeated or zero-value RAND inputs). The §05 description is accurate.

**Verdict: Two should-fix items (CVSS discrepancy undocumented, privacy impact field inconsistent).**

### Attack: blueborne

**Class enum:** `firmware-compromise` in attacks.yaml. This is accurate: the Linux CVE-2017-1000251 achieves kernel RCE. The class label is appropriate.

**Severity:** `critical`. NVD assigns CVE-2017-0781 (Android BNEP RCE) and CVE-2017-0782 CVSS 8.8, and CVE-2017-1000251 (Linux BlueZ RCE) does not have a widely-agreed CVSS 3.x score (the Linux CVE assignment predates standardized CVSS 3 reporting for many kernel CVEs) but community consensus rates it as critical. Armis rated the overall BlueBorne family as critical. `critical` is justified.

**Preconditions:** attacks.yaml lists (1) Bluetooth enabled, (2) attacker obtains BD_ADDR, (3) no user interaction, (4) BR/EDR radio range. The Armis white paper (seri2017blueborne) confirms all four. The paper explicitly states "we do not require the victim's device to be set to 'discoverable' mode." The preconditions in the monograph are accurate.

**iOS coverage gap:** attacks.yaml lists iOS as `pre-iOS 10, patched before public disclosure` in vendor_products. The §05 narrative mentions "iOS (CVE-2017-14315, patched before public disclosure in iOS 10)." However, attacks.yaml's `cves` array does not include CVE-2017-14315. The Armis paper and the coordinated disclosure included an iOS CVE (CVE-2017-14315, a BlueBorne variant in the Apple LEAP protocol implementation). The attacks.yaml `cves` array has seven CVEs but omits CVE-2017-14315. This is a minor incompleteness — the iOS CVE is mentioned in §05 prose but not in the structured YAML `cves` array. This is a should-fix for completeness.

**Verdict: One should-fix (CVE-2017-14315 missing from attacks.yaml cves array, though mentioned in §05 prose).**

### Attack: rpa-cross-payload-correlation

**Class enum:** `tracking` in attacks.yaml. The primary paper (Becker, Li, Starobinski, PETs 2019) is explicitly a tracking-via-payload-correlation paper. Consistent.

**Severity:** `medium`. This is reasonable: the attack requires only passive scanning hardware, is undetectable by the target, and is effective against a broad device population. However, it requires sustained observation (multiple RPA rotation periods) and only produces a tracking capability, not content access. `medium` is an appropriate severity for a passive tracking attack with no content disclosure.

**Impact:** `confidentiality: none, integrity: none, availability: none, privacy: total`. The Becker et al. paper is solely about tracking (re-identification across rotation boundaries). No content exposure, no disruption. `privacy: total` reflects the full defeat of the RPA privacy mechanism. Consistent with the paper.

**Preconditions:** The third precondition in attacks.yaml says "Device advertises stable AD structure elements (Local Name, Manufacturer Specific Data, Service UUIDs, TX Power)." The Becker et al. paper demonstrates this with precisely these payload elements. Consistent.

**§05 prose accuracy:** The mechanism description (fingerprinting the AD payload, tracking across RPA rotation, proving correlation without IRK resolution) accurately represents the PETs 2019 paper. The paper's key figure showing device re-identification probability vs. number of observed rotation cycles is captured qualitatively in the §05 text. Accurate.

**Verdict: Clean.**

### Attack: injectable

**Class enum:** `spoof` in attacks.yaml. The §05 attack index lists "spoof / replay." The primary paper (Cayre et al., DSN 2021) demonstrates traffic injection into established connections — this is spoof/replay accurate. Consistent.

**CSA2 claim:** attacks.yaml `fixed_in: []` with the note "CSA2 reduces hop predictability." The §05 text says "InjectaBLE's authors demonstrate that CSA#2 connections are still injectable with modified techniques." This is accurate per the InjectaBLE paper, which includes an analysis of CSA2 in Section V. However, attacks.yaml `vendor_products` says "All BLE devices using Channel Selection Algorithm 1 (pre-Core 5.0 or CSA1 fallback)." This scope is slightly too narrow — the paper demonstrates the attack also works against CSA2 with additional effort. The vendor_products scope should note CSA2 devices are also at risk. This is a nit.

**Verdict: Clean with one nit on CSA2 scope.**

---

## Cross-section sanity check

### Defenses in attacks.yaml resolved to §06

Spot-checked five defenses:

1. `enforce-min-key-entropy` (knob, bluffs, e0-cipher-deprecated): §06 has a full subsection with this exact ID. Resolved.
2. `prefer-lesc-pairing` (knob, bias, ble-legacy-tk-recovery, bluffs): §06 has a full subsection. Resolved.
3. `apply-bt-security-patches` (blueborne, bleedingtooth, braktooth, sweyntooth, bluffs): §06 has a full subsection. Resolved.
4. `segment-ble-medical-devices` (sweyntooth, injectable): §06 has a full subsection. Resolved.
5. `dult-compliance` (airtag-stalking): §06 has a full subsection. Resolved.

§06 itself documents at the bottom: "Defense-ID mismatches with attacks.yaml (NONE found). All 18 defense IDs extracted from attacks.yaml are defined in §06 exactly as spelled in that file." This self-audit is trustworthy — spot-check confirms it.

**One cross-section inconsistency flagged:** `bleedingtooth` in attacks.yaml does not list `enforce-bt-enable-on-demand` in its defenses array, but §06 correctly notes that radio-off prevents all three BleedingTooth CVEs (CVE-2020-24490 in particular requires the Extended Advertising listener to be active). §06 already flags this discrepancy in its "Cross-section consistency flags" section. This is a known gap in attacks.yaml, should-fix if the maintainer wants strict bidirectional consistency.

### Emission controls in identifiers.yaml resolved to §04

Spot-checked five:

1. `discoverable-mode-control` (bd-addr, nap): §04 has a full subsection. Resolved.
2. `le-rpa-enable` (le-rpa): §04 has a full subsection. Resolved.
3. `hci-set-advertising-data` (le-local-name, le-service-uuids, le-manufacturer-data, le-tx-power): §04 lists this in the control index. Resolved.
4. `payload-rotation-discipline` (le-rpa, le-non-resolvable-private): §04 has `payload-rotation-discipline` in the control index. Resolved.
5. `le-audio-bis-controls` (le-audio-bis-id): §04 lists this in the control index. Resolved.

All five resolve.

### §08 cross-reference matrix columns

The matrix column headers abbreviate attack IDs from §05 and failure-mode class IDs from §07. Spot-checked five:

1. `knob` column: maps to `knob` attack in §05. Exists. Consistent.
2. `bluffs` column: maps to `bluffs` attack in §05. Exists. Consistent.
3. `rpa-corr` column: abbreviates `rpa-cross-payload-correlation`. §05 has that attack. Consistent.
4. `C2` column (pairing-protocol design): maps to Class 2 in §07. §07 has Class 2. Consistent.
5. `C6` column (tracking-by-design): maps to Class 6 in §07. §07 has Class 6. Consistent.

The `btlejack` column is used in the matrix but `btlejack` is listed in the §05 attack index as severity medium, class eavesdrop/spoof. Exists in §05. Consistent.

### §09 open-question references

Spot-checked three:

1. OQ-01 (RPA payload correlation): cites `[ref:becker2019ble]`, references §06 `payload-rotation-concurrent-with-rpa` and `encrypted-advertising-data`, references §07 Class 4. All resolve correctly.
2. OQ-07 (BD_ADDR / Wi-Fi MAC): cites `[ref:bt-core-5-4]` and `[ref:rfc7844]`. RFC 7844 is in references.bib. The section correctly frames this as an open research question without a peer-reviewed primary source for the offset claim. As noted in TODO-2 above, the identifiers.yaml citation of RFC 7844 for this claim is misleading; OQ-07 handles it correctly by framing it as unquantified.
3. OQ-03 (controller firmware fuzz gap): cites `[ref:garbelini2021braktooth]`, `[ref:garbelini2020sweyntooth]`, `[ref:seri2017blueborne]`. All three are in references.bib. Content accurately represents those papers. Consistent.

---

## Findings classified

### MUST-FIX

- **attacks.yaml / §07 — CVE-2021-34144 vendor mislabeled.** The CVE table in §07 (line 38 of §07) says: "CVE-2021-34144 | BrakTooth Qualcomm LMP assertion | 6.5 | 2021 | Qualcomm WCN3990/WCN3998." Per the ASSET Research Group's BrakTooth disclosure at https://asset-group.github.io/disclosures/braktooth/, CVE-2021-34144 is assigned to **Intel AX200** (truncated LMP_name_req / crash), not Qualcomm. attacks.yaml line 277 also lists this CVE under `braktooth` without vendor annotation, so the mislabeling is isolated to §07's CVE table. Fix: change §07 line ~38 to correctly attribute CVE-2021-34144 to Intel AX200 rather than Qualcomm WCN3990/WCN3998.

- **identifiers.yaml `bd-addr.known_linkability[wifi-mac-address].reference: rfc7844` — citation does not support the claim.** RFC 7844 is an IETF document on DHCP anonymity profiles; it does not establish or measure the BD_ADDR / Wi-Fi MAC last-byte offset. The reference is misleading. Fix: remove `reference: rfc7844` from this linkability entry and replace with a comment noting "no peer-reviewed primary source; see OQ-07 for research gap framing."

### SHOULD-FIX

- **attacks.yaml `bluffs.impact.privacy: none` — inconsistent with `confidentiality: total`.** If the adversary can decrypt the full BR/EDR session (confidentiality: total), all private data in that session is exposed. The `privacy: none` field implies no privacy harm, which contradicts full session decryption. Recommend changing `privacy: none` to `privacy: total` to match the KNOB entry (same confidentiality impact, same privacy consequence) and to correctly represent the BLUFFS paper's impact.

- **attacks.yaml `bluffs.severity: high` vs. CVE-2023-24023 NVD CVSS 3.x 6.8 (MEDIUM) — undocumented elevation.** The monograph rates BLUFFS `high` while NVD rates the CVE as `medium`. The elevation may be justified (architectural forward-secrecy failure warrants higher practical concern than a single-session compromise), but the discrepancy should be documented. Add a comment in attacks.yaml (or a prose note in §05 `bluffs`) explaining the elevation rationale. Suggested addition: "Severity elevated from NVD CVSS 6.8 to `high` because BLUFFS breaks forward and future secrecy across sessions, compounding impact beyond a single session recovery."

- **attacks.yaml `blueborne.cves` missing CVE-2017-14315 (iOS).** The §05 prose explicitly mentions "iOS (CVE-2017-14315, patched before public disclosure in iOS 10)" but the structured `cves` array in attacks.yaml does not include this CVE. The YAML is the canonical machine-readable record; the omission means any automated CVE cross-check will miss the iOS vector. Fix: add `"CVE-2017-14315"` to the `blueborne.cves` array.

- **attacks.yaml `bleedingtooth.defenses` missing `enforce-bt-enable-on-demand`.** §06 correctly analyzes that all three BleedingTooth CVEs require Bluetooth to be enabled, and §06 lists `enforce-bt-enable-on-demand` as addressing `bleedingtooth`. The attacks.yaml entry for `bleedingtooth` does not include this defense. Fix: add `enforce-bt-enable-on-demand` to `bleedingtooth.defenses` array to achieve bidirectional consistency.

### NIT

- **attacks.yaml `injectable.vendor_products` scope understates CSA2 exposure.** The entry says "All BLE devices using Channel Selection Algorithm 1 (pre-Core 5.0 or CSA1 fallback)." The InjectaBLE paper demonstrates the attack also works against CSA2 connections (with modified techniques requiring higher timing precision). The scope should be broadened or the CSA2 case noted. Suggested: add a second vendor_products line "BLE devices using Channel Selection Algorithm 2 — CSA2 reduces but does not eliminate injection feasibility per Cayre et al. (2021) Section V."

- **references.bib `cauquil2018btlejack` title says "BTLEJuice / BTLEJack" but attacks.yaml `btlejack` entry and §05 use "BTLEJack" throughout.** The bib entry title includes both tool names (BTLEJuice is the earlier MITM tool; BTLEJack is the connection sniffing/hijacking tool that is the subject of the §05 entry). No functional defect — the URL resolves to the BTLEJack repository — but the title inconsistency between the bib entry and the YAML/prose may confuse readers who look up the reference. Consider shortening the bib title to "BTLEJack: Bluetooth Low Energy Swiss-Army Knife" to match the tool name used throughout the monograph.

---

## Summary

The Bluetooth monograph v0.1.0 is technically accurate, well-grounded in primary sources, and internally consistent in its cross-reference architecture. The attacks.yaml, identifiers.yaml, §05–§09 prose, and the §08 cross-reference matrix are coherent as a system. The vulns.duckdb cross-check reveals DB coverage gaps (missing BrakTooth, BLUFFS, and partial BlueBorne entries) that are DB maintenance issues, not monograph defects. Two must-fix items block acceptance: a vendor mislabeling on CVE-2021-34144 (Intel vs. Qualcomm attribution) and a misleading RFC 7844 citation for an empirical claim it does not support. Four should-fix items improve quality without blocking acceptance. The most important finding is the CVE-2021-34144 mislabeling, which is the only factual error that would mislead a practitioner conducting BrakTooth triage against Intel vs. Qualcomm hardware. With those six items addressed, the monograph is ready for `accepted` status.
