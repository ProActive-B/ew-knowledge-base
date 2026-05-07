# 4. Emission controls

The operator-side knobs the protocol provides for limiting what gets
transmitted, when, and for how long. The privacy and EW posture of a
deployed device is the product of these controls; this section
catalogs every one and assesses its real-world effectiveness.

## Control index

| Control | Layer | Default per spec | Real-world default | Effectiveness |
|---|---|---|---|---|
| <control name> | <layer> | <spec default> | <as-shipped reality> | <strong / partial / nominal> |

## <Control name> — <one-line>

**What it controls.** Plain-language description of what gets emitted
or suppressed when the knob is active.

**Spec reference.** `[ref:spec-id §X.Y]`

**Default per spec.** What the standard says is the default value /
behavior.

**Real-world default.** What devices ship with as observed in
peer-reviewed measurement studies or vendor documentation. Cite.

**Operator-accessible API.** How an operator (developer, integrator,
end-user) sets this control. OS API call, vendor configuration, BIOS /
firmware setting, etc.

**Effectiveness against passive listeners.** Strong / partial /
nominal. Justify with published research where possible.

**Effectiveness against active attackers.** Strong / partial / nominal.

**Failure modes.** Known cases where the control is silently bypassed,
mis-implemented by a major vendor, or rendered ineffective by an
adjacent protocol layer leaking the same identifier. Cite.

**Related identifiers.** Cross-reference [`identifiers.yaml`](identifiers.yaml)
entries this control governs.

---

(Repeat for every control.)
