# PsyToolkit-MN

**Local-first psychology research tools for Mongolian and English-speaking learners.**  
**Сэтгэл судлалын судалгааны өгөгдлийг өөрийн төхөөрөмж дээр боловсруулах нээлттэй хэрэгсэл.**

Version 0.1 is a small, dependency-free Python toolkit, designed for learning and reproducible survey analysis. It is an early research/education utility, not a diagnostic instrument or a validated psychological test.

## What works

- Descriptive statistics (valid count, missing count, mean, median, sample SD, range).
- User-defined questionnaire scoring with reverse-coded items, range validation, and explicit missing-data rules. No proprietary tests or scoring keys.
- Cronbach's alpha, with complete-case counts and no silent imputation.
- Pearson correlation and paired before/after summaries with paired sample size and Cohen's dz.
- Illustrative reliable-change calculations using supplied measurement errors.
- UTF-8 CSV support, including Mongolian column headers.

All processing runs locally. The repository includes **synthetic data only**. No servers, API keys, or external packages are required. This version returns structured JSON and can generate an aggregate before/after SVG chart. A dashboard is planned, not yet implemented.

## Run

Python 3.10 or later. Download this repository, open a terminal in its folder and run:

```sh
python -m psytoolkit_mn --help
python -m psytoolkit_mn describe examples/synthetic.csv --columns q1 q2 q3
python -m psytoolkit_mn score examples/synthetic.csv --columns q1 q2 q3 --low 1 --high 5 --reverse q2
python -m psytoolkit_mn alpha examples/synthetic.csv --columns q1 q2 q3 --low 1 --high 5 --reverse q2
python -m psytoolkit_mn correlate examples/synthetic.csv --columns before after
python -m psytoolkit_mn paired examples/synthetic.csv --columns before after --id participant
python -m psytoolkit_mn plot-paired examples/synthetic.csv --columns before after --id participant --language mn > paired.svg
python -m psytoolkit_mn reliable-change 100 118 5 5
python -m unittest discover -s tests -v
```

On Windows, replace `python` with `py` if needed. Each command reads the source file without changing it. To save a JSON result, append `> output.json` in your terminal. Open the generated SVG in a browser; it contains group means only and is not an individual report. Keep outputs private.

## Research safeguards

The researcher must own or have permission to use the questionnaire and decide scoring rules in advance. No automatic norms or clinical cut-offs are provided. Alpha does not prove validity or unidimensionality. A before/after change alone does not establish the effect of an intervention. Outputs are not clinical diagnoses.

Never commit real participant records, personal identifiers, proprietary test items or credentials to a public repository. Even coded data can identify people. Use the fictional examples when reporting bugs.

- [English methods & assumptions](docs/methods.md)
- [Монгол хэлээр хэрэглэх заавар](docs/mn.md)
- [Contribution guidance](CONTRIBUTING.md)

MIT license; see LICENSE. The initial implementation was AI-assisted and locally tested. We welcome substantive improvements, especially translations and independently checked statistical examples.
