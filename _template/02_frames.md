# 2. Frames

Every PDU / frame / packet type the protocol defines, with byte-level
layout. The goal is that a reader could implement a parser from this
section alone, paired with the cited spec.

## Frame index

A flat table of every frame type covered, with a one-line description
and the byte-range it occupies. Example:

| Frame | Direction | Layer | Spec ref |
|---|---|---|---|
| `<frame-name>` | uplink / downlink / both | <layer> | `[ref:spec-id §X.Y]` |

## <Frame name> — <one-line purpose>

**Layer.** <PHY / link / network / transport / application>

**Direction.** <uplink / downlink / both>

**Spec reference.** `[ref:spec-id §X.Y]`

**Byte layout.**

```
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
| <field A>     | <field B>     | <field C>                     |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
| ...                                                           |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

| Field | Bits | Type | Description |
|---|---|---|---|
| `<field A>` | 0–7 | uint8 | <description> |
| `<field B>` | 8–15 | uint8 | <description> |
| `<field C>` | 16–31 | uint16 | <description> |

**Identifiers exposed.** Cross-reference the entries in
[`identifiers.yaml`](identifiers.yaml) that this frame contributes to.

**Notes.** Endianness, alignment, optional fields, length-encoding
quirks, common parsing pitfalls. Cite errata if applicable.

---

(Repeat the above subsection for every frame type.)
