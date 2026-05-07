# 6. Defenses

Defensive techniques against the attacks cataloged in §5, organized by
where the defense lives.

## Defense index

| Defense | Layer | Effectiveness | Standardized? | First available |
|---|---|---|---|---|
| <defense name> | <protocol / OS / app / operator / regulatory> | <strong / partial / nominal> | <yes / no / proposed> | <year> |

## Protocol-level defenses

Defenses built into the protocol itself or its mandatory-implement
profile. For each:

### <Defense name>

- **Mechanism.** Brief description.
- **Spec reference.** `[ref:spec-id §X.Y]`
- **Threats addressed.** Cross-reference §5 attack IDs.
- **Bypass conditions.** When does this defense fail or get bypassed?
  Cite.
- **Adoption rate.** How widely is the defense actually deployed in
  the field, per peer-reviewed measurement studies?

## Implementation-level defenses

Defenses that must be implemented correctly by vendor stacks (OS,
firmware, chipset). Distinguish from protocol-level — these are where
KCI / IV-reuse / nonce-handling / constant-time bugs live.

### <Defense name>

(Same structure.)

## Operator-level defenses

What an end-user, integrator, or fleet operator can do regardless of
what the protocol or vendor enables. Configuration changes, network
segmentation, monitoring, faraday treatment of high-value spaces, etc.

### <Defense name>

(Same structure, but `Adoption rate` becomes `Operational cost` —
free / cheap / expensive / requires policy change.)

## Ecosystem / regulatory defenses

What government, certification bodies, or standards organizations can
do that no individual operator can. Mandates, certification gates,
spectrum-policy changes.

### <Defense name>

(Same structure, with `Standardization status` — proposed, adopted by
which body, status of comment period.)
