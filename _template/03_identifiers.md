# 3. Identifiers

Every uniquely-identifying field a passive or semi-passive observer can
extract from this protocol. Each entry is a privacy-relevant leak
candidate; the structured mirror in [`identifiers.yaml`](identifiers.yaml)
is the source of truth for downstream tooling.

## Identifier index

| Tag | Field | Stability | Privacy class | Spec ref |
|---|---|---|---|---|
| `<id-tag>` | <field name> | <permanent / pseudo-static / rotating / per-session / per-frame> | <strong / weak / linkable / context-dependent> | `[ref:spec-id §X.Y]` |

## <Identifier name> — <one-line>

**Encoding.** Where in which frame; bit width; allocation authority
(IEEE registry, vendor, dynamically generated, etc.).

**Stability.** How long the value is stable. If rotating, the rotation
trigger and the typical rotation interval. Cite the spec section that
mandates rotation behavior, and any peer-reviewed measurement studies
showing real-world stability differs from the spec.

**Linkability.** Can this value be cross-referenced to another known
value (other identifiers in the same protocol, identifiers in other
protocols, OSINT databases like the IEEE OUI registry, vendor lookup
tables)? Cite published linkability research.

**Privacy class.**

- **Strong identifier** — uniquely identifies a device or person across
  time.
- **Weak identifier** — narrows the population but does not uniquely
  identify alone.
- **Linkable** — when combined with one or more other identifiers,
  becomes strong.
- **Context-dependent** — privacy impact depends on deployment.

**Operator control.** What operator-side knob, if any, governs
emission. Cross-reference [`04_emission_controls.md`](04_emission_controls.md).

**Known leakage incidents.** Published studies, advisories, or news
reports. Cite primary source.

---

(Repeat for every identifier.)
