# 1. Overview

## What this protocol is

One or two paragraphs. What problem it solves; who designed it; when it
was first standardized; current revision in scope. Cite the standards
documents that define it (e.g., `[ref:rfc-NNNN]`, `[ref:ts-NN.NNN]`).

## Where it is deployed

Quantitative if possible — published shipments, addressable device
counts, geographic / market concentration. Cite trade-association
figures, regulatory filings, or peer-reviewed measurement studies.

## Layered stack

A diagram (PNG/SVG under `figures/`, redrawn from spec — do not
screenshot copyrighted figures) and a textual walkthrough of each
layer. For each layer: name, function, RFC/spec section reference.

```
+------------------------+
|   <App layer name>     |   ← brief description
+------------------------+
|   <Transport layer>    |
+------------------------+
|   ...                  |
+------------------------+
|   <PHY layer name>     |
+------------------------+
```

## Roles in the protocol

Names of the canonical participants (e.g., Central / Peripheral,
Initiator / Responder, eNodeB / UE) and their responsibilities. A
Mermaid or hand-drawn sequence diagram of a typical exchange.

## Deployment surface relevant to EW

Why this protocol shows up on an EW radar:

- Where it is broadcast / radiated.
- What it reveals about the operator without active engagement.
- What's accessible to a passive listener vs. an active attacker.

## Out of scope

What this monograph deliberately does not cover, with a pointer to
where it is covered (another monograph in this repo, or a published
external reference).
