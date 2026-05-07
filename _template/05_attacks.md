# 5. Attacks

Narrative catalog of published attacks against this protocol. Every
attack has a structured entry in [`attacks.yaml`](attacks.yaml); the
narrative here explains it for a reader who hasn't read the original
paper.

## Attack index

| ID | Name | Class | First disclosed | Severity |
|---|---|---|---|---|
| `<atk-id>` | <attack name> | <eavesdrop / impersonation / dos / track / dt / pair-bypass / firmware> | YYYY-MM | <critical / high / medium / low> |

## <Attack name> — `<atk-id>`

**Class.** <eavesdrop / impersonation / DoS / tracking / downgrade /
pair-bypass / firmware compromise / etc.>

**Severity.** <critical / high / medium / low> — justified.

**First disclosed.** YYYY-MM-DD by <researchers / venue>. `[ref:tag]`

**Affected revisions.** Spec versions known affected; spec versions
where the issue is fixed.

**Preconditions.**

- Bullet list of what an attacker needs (line of sight, signal
  proximity, hardware capability, prior credential, etc.).

**Technique.**

A paragraph describing how the attack works. Cite the paper or talk.
For attack flows that require diagrams, place an SVG/PNG under
`figures/<atk-id>.svg` and embed here.

**Impact.**

What the attacker gains: read traffic, identity disclosure, persistent
tracking, account takeover, denial of service, etc. Quantify if the
literature does.

**Detection signature.**

What an analyst or sensor can look for. Where applicable, cross-
reference the corresponding rule in the operational specialist (e.g.,
`tools/rules/<protocol>.yaml` rule ID — this is a *cross-reference,
not data*; do not paste the rule contents into this public tree).

**Real-world reports.**

Documented in-the-wild use, if any. Cite advisories, news (only as
evidence of awareness, not as primary technical claim), or law
enforcement reports.

**Defenses.**

Cross-reference [`06_defenses.md`](06_defenses.md) entries that
mitigate this attack.

---

(Repeat for every attack.)
