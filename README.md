# Code Plagiarism Detector (Python)

A tool that detects similarity between Python source files — even when
variables/functions have been renamed to disguise copying. Built using
only Python's standard library: no external dependencies.

## Why this project

Most beginner plagiarism checkers just do a plain text diff, which fails
the moment someone renames a variable. This tool goes deeper:

1. **AST-based structural comparison**
   Parses each file into an Abstract Syntax Tree, then normalizes it by
   replacing every variable/function name with a generic placeholder
   (`VAR1`, `VAR2`, ...) and collapsing constants down to their type.
   This produces a "structural fingerprint" of the code's logic that
   survives renaming.

2. **Token-based comparison**
   Tokenizes the raw source and compares the sequence of token *types*
   (ignoring actual values), catching structural copying from a
   different angle.

3. **Weighted overall score**
   Combines both signals (60% AST, 40% token by default) using
   `difflib.SequenceMatcher` (Ratcliff/Obershelp algorithm) to produce
   a final similarity percentage and a verdict.

## Project structure

```
plagiarism-detector/
├── main.py            # CLI entry point
├── detector.py         # Core AST + token comparison logic
├── sample_files/        # Example files to try it out on
│   ├── original.py
│   ├── copied_renamed.py   # same logic as original.py, renamed variables
│   └── different.py       # genuinely different code
├── requirements.txt
└── README.md
```

## Usage

Compare two specific files:
```bash
python main.py --files sample_files/original.py sample_files/copied_renamed.py
```

Compare every `.py` file in a folder against every other file in it:
```bash
python main.py --dir sample_files
```

Set a custom similarity threshold (default is 60%):
```bash
python main.py --dir sample_files --threshold 75
```

## Sample output

```
File A : sample_files/copied_renamed.py
File B : sample_files/original.py
AST similarity    : 100.0%
Token similarity  : 100.0%
Overall similarity: 100.0%
Verdict           : HIGH - Likely plagiarized
```

## Verdict scale

| Overall similarity | Verdict                        |
|---------------------|---------------------------------|
| >= 85%              | HIGH - Likely plagiarized        |
| 60% - 84%           | MEDIUM - Suspicious similarity   |
| 35% - 59%           | LOW - Some structural overlap    |
| < 35%               | MINIMAL - Likely original         |

## Possible extensions (good for viva / future scope)

- Add a web UI (Flask) to upload files and view a similarity report
- Support cross-language comparison (Java, C++) using tree-sitter
- Store comparison history in SQLite and generate class-wide reports
- Add a plagiarism "cluster" view to group suspicious submissions

## Tech used

- Python 3 standard library only: `ast`, `tokenize`, `difflib`, `argparse`
