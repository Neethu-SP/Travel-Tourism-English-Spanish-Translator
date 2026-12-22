# English-to-Spanish Travel & Tourism Translator

A small rule-based Python project that translates supported English travel phrases into Spanish. It is designed for common situations at airports, hotels, restaurants, transport stations, booking counters, and when asking for directions.

## Features

- 109 bilingual sentence examples stored in `travel_dataset.csv`.
- CSV loading with checks for required columns and missing translations.
- Case- and punctuation-tolerant matching.
- Rule-based support for selected variations, including asking for places, requesting directions, booking a room for a number of nights, and requesting a ticket to a supported destination.
- Command-line menu for translation, viewing session history, and exiting.
- Clear handling of empty or unsupported input: the translator does not invent a translation when a phrase is outside its supported coverage.
- Automated regression tests using Python's built-in `unittest` module.

## Requirements

- Python 3.9 or later recommended.
- No third-party Python packages.
- No translation API or downloaded external dataset is used.

## Project files

- `main.py` — command-line application and menu.
- `translator.py` — dataset loading, text normalization, and translation rules.
- `travel_dataset.csv` — English-Spanish examples organized by category.
- `test_translator.py` — automated tests.

Keep these files together in the same folder.

## Run the application

Open a terminal in the project folder and run:

```bash
python main.py
```

Choose:

1. Translate a sentence
2. View translation history for the current session
3. Exit

## Run the tests

In the same folder, run:

```bash
python -m unittest -v
```

The tests verify every sentence in the current dataset, selected rule-based variations, input normalization, and safe handling of unsupported input.

## How translation works

1. The program loads the CSV file.
2. It normalizes the English input by converting it to lowercase, extracting words/numbers, and ignoring punctuation.
3. It first checks for a complete match in the bilingual dataset.
4. If no exact dataset match exists, it tries a small set of explicit sentence patterns.
5. If no supported rule matches, it returns an unsupported result rather than guessing.

## Scope and limitations

This is a small rule-based translator, not a general-purpose machine translation system. It only translates sentences present in the dataset or covered by the implemented patterns. It does not understand arbitrary English grammar, and its accuracy should be reported using actual test results and the project's defined test set—not an assumed percentage. Spanish wording can vary by region and context, so translations should be reviewed before real-world use.
