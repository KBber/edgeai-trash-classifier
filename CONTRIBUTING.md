# Contributing

Thanks for your interest! 🎉

This repository is essentially a single-author graduation project. While PRs
that improve the documentation, fix bugs in the training scripts or in the
Android Gradle files are very welcome, please **don't** open PRs that
fundamentally redesign the model architecture or add additional large
binaries — the repo is meant to stay lean (≈ 500 KB on disk).

## Quick guide

1. Fork & create a feature branch (`git checkout -b fix/typo-in-readme`).
2. Make your change. Re-run training only if you materially change
   `src/training/*`. Otherwise just make sure the existing scripts still
   parse (`python -m compileall src`).
3. Commit with a clear message (`docs: fix typo in README.md`).
4. Open a Pull Request describing the change & reasoning.

## Coding style

- Python: PEP-8, `snake_case`, type hints where natural.
- Java: keep matching the existing style; no Kotlin conversion (out-of-scope).
- Markdown: wrap at 100 cols, prefer en-dashes for ranges, use fences with language tags.

## Issues

Use **GitHub Issues** for:
- bug reports → include your OS, Python version, full traceback.
- documentation fixes.
- model / dataset request → subject line **"Model-checkpoint request"**.

For any of the above, please **don't** post parts of the dataset or the
trained weights publicly.
