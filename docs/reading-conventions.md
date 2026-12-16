# Reading the telegrams

[Page index](../pages/README.md) · [Subjects](../topics/README.md) · [Sources](../sources/README.md) · [Verification](../CONTRIBUTING.md#verification)

<a id="source-editions"></a>

## Page format

Select a source in the table at the top of a printed page. Each source link opens its reading, interpretation and evidence. In a multipart report, companion links identify other printed pages that preserve part of the exchange.

## Catalogue states

| State | Meaning |
| --- | --- |
| **READING** | A substantive reading is available. Individual words or numbers may remain uncertain. |
| **PARTIAL** | Recognizable passages survive, with important gaps. |
| **CONDITIONAL** | The principal reading depends on an explicit choice of alignment, key or interpretation. |
| **OPEN** | The body has no accepted reading. |

Each [physical reception](../data/README.md#source-identity) has one entry. Testing another hypothesis does not change the number of messages.

## Text and evidence

| Label | What it records |
| --- | --- |
| **Source transcription** | Printed coordinates, header and cleartext annotations. |
| **Raw output** | Exact labels from the stated key and alignment, before word repairs. |
| **Edited output** | Proposed stream with substitutions, fills and alignment changes accounted for. |
| **Readable German** | The reading with spacing, capitalization and punctuation. Captions mark excerpts. |
| **Meaning** or **English meaning** | Translation or explanation, including expanded abbreviations. |
| **Conditional interpretation** | A proposed numeral, name, key assignment or relation between copies. |
| **Re-encryption witness** | A ciphertext reconstructed to test compatibility with the hypothesis. |
| **Earlier attributed reading** or **Recomputed prior reading** | A previous contribution and, when supplied, its arithmetic check. |
| **Search diagnostic** or **Geometry alternatives** | Evidence about the search space or possible alignments. |

## Unresolved text and editorial marks

| Mark | Meaning |
| --- | --- |
| `?` | One unknown plaintext position in a reading, or one unknown coordinate in a coordinate stream. |
| Dash or damaged glyph | A printed observation. The evidence records how the analysis treats it. |
| `[word]` or `[…]` | Editorial text or omitted passage. An ellipsis gives no length. |
| `{5, 6}` | Both values remain possible. |
| `<alpha>`, `<beta>` | Named unknowns. Each occurrence of the same cell has the same value. |
| `X` | A literal label, often a separator in readable German. |
| Digits, `J`, `Q`, `Y` | Exact square labels. A separate argument is needed to interpret them as numbers. |

## Counts and repair accounts

One plaintext character uses two coordinates. On [p214 C](../pages/214.md#source-p214-c) the printed stream has 88 slots. The first raw reading fixes 43 of 44 characters. Filling one printed mask gives the U in *Aufbau*. The dates need a separate interpretation of the square.

Count accepted coordinates, printed masks and the header length separately. An alignment may add or exclude slots. Report odd remainders. The repair ledger separates changes to received symbols, fills of printed masks, fills of missing slots, and values supplied by another reception. A fixed label can still carry a transmission error. Alternative readings of one message share a denominator.

## Attribution and historical claims

Credit the key, decipherment, source repair and interpretation separately. Keep rival readings beside the disputed word. A successful round trip establishes compatibility with the key and alignment. Evidence for the wording may come from surviving halves, another reception or an independently dated record.

## Editorial style

| Item | Convention |
| --- | --- |
| Pages | p153, pp152–153, p153 A3. Preserve original challenge IDs such as `p153a`. Distinguish PDF page numbers. |
| Dates and times | 7 November 1918, 7–8 November, 15:00. Preserve the original header verbatim. |
| Typography | Sentence-case headings, en dashes for ranges, italics for ships and titles, backticks for literal output. |

Preserve transmitted repetitions, unusual spellings, abbreviations and numerical strings in the exact layer. Show a stream once when the raw and edited text coincide.

## Historical studies

Distinguish what was ordered, reported, intercepted and later confirmed. Cite the supporting source next to the claim. See the [chronology](historical-studies/chronology.md).

<a id="maintain-the-edition"></a>

## Verification

[Edit and verify an edition](../CONTRIBUTING.md) · [Image checks](../sources/README.md#image-verification) · [Source counts](whole-material-coverage.md) · [Gap audit](source-gap-audit.md)
