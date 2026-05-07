# 9. Open questions

What this protocol should fix that it currently does not. This section
is the standards-body / regulatory-body / advocacy-group hook —
crystallize the asks here so they can be lifted into IETF I-Ds, NIST
comment-period responses, or EFF policy briefs.

Each open question is a discrete, citable, and measurable ask. Avoid
"the protocol should be more secure" — be specific.

## <Question 1 — short title>

**Symptom.** Concrete observable: what bad outcome happens because
this is unaddressed? Cite measurement or attack research.

**Root cause.** Where in the protocol or its ecosystem the gap lives.
Cite the spec section.

**Why it has not been fixed.** Be honest — backwards compatibility,
patent encumbrance, lack of measurement, lack of advocacy, vendor
incentive misalignment.

**Proposed remediation.**

- Short-term (operator-side, achievable today).
- Medium-term (vendor / integrator action, 1–3 years).
- Long-term (spec revision, 3–10 years).

**Standards-body venue.** Which working group or comment process is
the right home for the medium- and long-term asks (e.g., IETF
PRIVACYPASS, IEEE 802.11 SAE, Bluetooth SIG Security WG, 3GPP SA3,
FCC OET, NIST NCCoE). Where applicable, name the document number
or comment-period schedule.

**Open question.** A precise research or measurement question that
would advance this issue if answered.

---

(Repeat for every open question.)

## Standing items

Items that are not protocol-specific but recur across protocols and
deserve a re-statement here:

- **Public, machine-readable defaults.** Vendor-shipped defaults for
  every emission control should be published as a machine-readable
  manifest, not buried in datasheets.
- **Deprecation calendars.** When a spec revision or cipher is
  deprecated, the deprecation should be on a public schedule with
  named milestones.
- **Privacy-impact disclosure.** New protocol revisions should ship
  with a privacy-impact analysis comparable to a Security
  Considerations section, but for end-user privacy rather than
  protocol security.
