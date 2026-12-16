# A radio-traffic transfer in a surviving second part

**ADFGVX Cipher · icekylinx with AI assistance from OpenAI's GPT6.3 Astra**

A surviving second part reports that DNZW takes over radio traffic and gives further call-name and place-like fields. The source expressly marks the first part missing. One coordinate correction and three printed-dash fills give a readable proposal, while the leading character and exact identity of several labels remain unresolved.

Read the [complete source edition](../../pages/226.md#edition-cases-radio-radio-traffic-transfer-fragment).

| Scope | Count |
| --- | ---: |
| Physical source records | 1 |
| Printed source slots | 186 |
| Plaintext positions | 93 |
| Fixed raw labels | 89 |
| Fixed primary edited labels | 92 |
| Observed-coordinate substitutions | 1 |
| Source-mask fills | 3 |
| Inserted, deleted or reordered source coordinates | 0 |

The counts use the primary edition and unchanged key. Optional lexical proposals are separate alternatives within the same physical record; they are not extra recovered telegrams. Literal numerical labels and unresolved square cells or source masks remain explicit.

## Reproduce

```sh
python experiments/radio_traffic_transfer_fragment/verify.py --verify
python experiments/radio_traffic_transfer_fragment/verify.py --verify --pdf /path/to/adfgvx-childs.pdf
```

The ordinary verifier uses the standard library and repository helpers; the optional image check uses PyMuPDF and Pillow. Source hashes, coordinate maps, all edits, global completions and literal readable-label preservation are checked.

Published period keys: George Lasry, Ingo Niebel, Nils Kopal and Arno Wacker (2016), and George Lasry (2017 key list). Earlier repository OCR and unchanged-key outputs are retained separately. Source review and explicit editorial work: icekylinx with AI assistance from OpenAI's GPT6.3 Astra. No universal first-decipherment priority is asserted.
