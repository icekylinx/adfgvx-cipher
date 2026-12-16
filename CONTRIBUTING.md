# Contributing

[Reading conventions](docs/reading-conventions.md) · [Data](data/README.md) · [Sources](sources/README.md) · [Credits](AUTHORS.md)

## Edit a reading

| Change | Edit |
| --- | --- |
| A later interpretation or competing reading | Add a short, sourced note keyed by the physical source ID in [reading_notes.json](data/reading_notes.json). |
| An error in an archived edition | Edit its text and SHA-256 together in [source_editions.json](data/source_editions.json). Preserve the identifier, existing anchors and literal evidence. |
| Subject, attribution, state or evidence | Update the existing record in [reading_catalog.json](data/reading_catalog.json). Count each physical reception once. |
| A subject guide | Edit [topic_exploration.json](data/topic_exploration.json) and its source IDs. |
| A historical study | Cite the [printed edition](pages/README.md) and explain what each external source establishes. Distinguish event, message and interception dates. |

Regenerate the views from the repository root. The files under `pages/` and `topics/` are generated.

```sh
python -m adfgvx.catalog
python -m adfgvx.navigation
python -m adfgvx.page_editions
```

## Evidence

Record the transcription, key, alignment, raw stream and proposed reading separately. Price every substitution, mask fill, inserted coordinate and exclusion. Retain competing frames and state the scope of an exhaustive search. Link the calculation and test the inverse and forward transformations. Update any affected package inventory.

Use [stable source links](pages/153.md#source-p153a) such as `pages/153.md#source-p153a`. Attribute previous work by name and date. Preserve quoted text, source labels and contributor credits.

## Verification

Python 3.10 or later is required. The first two commands use the standard library.

```sh
python -m adfgvx.checks views
python -m experiments.november_readings.verify --repo .
python -m pip install -r REQUIREMENTS.txt
python -m adfgvx.checks core
python -m adfgvx.checks full
```

- **Views** checks the source archive, catalogue, subjects, numbered editions and links.
- **Core** adds unit tests, image and text audits, inventories, cipher certificates and November readings.
- **Full** runs the experiment verifiers. On Python 3.11 or later it includes the SciPy assignment check and native searches. Use Linux with Make and C/C++ compilers for this run.

Use `--list` to inspect a plan or `--jobs 1` for serial execution. The [runner](adfgvx/checks.py) discovers `experiments/*/verify.py` with `--verify` by default. Register different arguments or additional checks there. It creates legacy inputs only for the run and removes the unchanged copies it created.

The [workflow](.github/workflows/verify.yml) checks both supported endpoints. Guide-only changes run the views. Other changes run core on 3.10 and full on 3.13. A manual run selects full on both. Earlier experiments that read `cases/` directly can also be run between `python -m adfgvx.source_editions --materialize` and `python -m adfgvx.source_editions --clean`.
