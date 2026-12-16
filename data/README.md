# Research data

[ADFGVX Cipher](../README.md) · [Browse by subject](../topics/README.md) · [Experiments](../experiments/README.md)

| File or directory | Content |
| --- | --- |
| [reading_notes.json](reading_notes.json) | Later readings at the relevant source anchors, with links to their evidence |
| [messages.json](messages.json) | The 22 challenge entries, original and legacy transcriptions, conservative analysis layers, and header conventions |
| [reading_catalog.json](reading_catalog.json) | Canonical identities, reading states and stable evidence identifiers for all 679 physical ciphertexts |
| [source_editions.json](source_editions.json) | Complete source texts, integrity digests and former identifiers; the basis of the full page editions |
| [topic_exploration.json](topic_exploration.json) | Curated subject summaries and source IDs for direct page navigation |
| [keys.json](keys.json) | Historical, comparison, reported, and newly recovered partial keys, with provenance and unknown cells preserved |
| [prior_readings.json](prior_readings.json) | Earlier attributed readings, exact repair variants, and recomputed arithmetic |
| [supplementary_readings.json](supplementary_readings.json) | The October 2026 supplementary readings and their primary-source corrections |
| [review_ledger.json](review_ledger.json) | Claim-by-claim findings, original contributions, corrections, and unresolved limits |
| [certificates/](certificates) | Coordinate maps, explicit edits, source relationships, and plaintext constraints |
| [reviews/](reviews) | Focused source, attribution, historical, and reproducibility audits |

## Source identity

The [source register](reading_catalog.json) counts 679 physical receptions. Challenge [p132](../pages/132.md#source-p132) and the later label `p132_B` have the same header, location and 155 slots, including both erasures. The [alias register](source_record_aliases.json) permits the second spelling only in its listed records.

## Independent counts

The [whole collection](../docs/whole-material-coverage.md) and the [21-source gap audit](../docs/source-gap-audit.md) have different scopes. A separate [continuation audit](reviews/continuation_source_count_audit_20261103.json) covers 34 records in 16 packages. Its 5,865 printed slots lose 37 and gain 22, yielding 2,925 plaintext positions.

The raw count rises from 2,837 to 2,838 when the independent p170 B1 reception supplies an A for p158 E1. The primary candidates cover 2,900 positions with 73 substitutions, 38 printed-mask fills and 20 missing-slot fills. The [checker](reviews/verify_continuation_source_counts.py) counts the source-linked A separately.
