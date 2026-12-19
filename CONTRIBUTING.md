# Contributing to FLIR Thermal Player

Thanks for your interest in improving the FLIR Thermal Player! This is a
research-oriented open-source project, and contributions of all kinds are
welcome: bug reports, feature ideas, documentation, and code.

## Before you start

This project is a front end for the **FLIR File SDK** (the `fnv` / `FileSDK`
package). The SDK is proprietary to FLIR/Teledyne and export-controlled (EAR99),
so it is **not** distributed here. To run the application or the SDK-dependent
tests you must obtain the SDK from FLIR and install it yourself. See the
[Requirements](README.md#requirements) section of the README.

How the code is organized, its conventions, the tests and the release steps
are described in [docs/development.md](docs/development.md).

**Please never commit any of the following.** `.gitignore` covers most of
them, but not logger exports saved as `.txt`, `.tsv` or `.dat`, nor documents
in other formats, so check `git status` before every commit:

- FLIR File SDK wheels or native binaries (`*.whl`, `fnv/`, DLLs)
- Thermal recordings (`*.ats`, `*.seq`, `*.csq`, `*.sfmov`, `*.fff`, `*.ptw`)
- The FLIR ResearchIR manual or any other FLIR-copyrighted document
- Data from someone's test: logger exports, workbooks, ROI sets (`*.rois.json`)
  and TC fit results (`*_tcmatch/`), unless made up for a test
- Build output (`build/`, `release/`, `*.exe`)

## Development setup

```powershell
# 1. Install the FLIR File SDK you obtained from FLIR, e.g.:
pip install FileSDK-2026.1.2-cp311-cp311-win_amd64.whl

# 2. Install the project in editable mode with dev extras:
pip install -e ".[dev]"

# 3. Run the app:
python flir_player_app.py
```

## Running the tests

```powershell
python -m pytest -q
```

The suite is data-aware: tests that need the FLIR File SDK or a sample
recording (in the git-ignored `local/data/` folder) are **skipped
automatically** when those are absent, so `pytest` runs cleanly on a bare
clone. With the SDK installed, the SDK tests that need no recording run too.
The tests that read a sample check exact values of the maintainer's sample
files, so they cannot run on other recordings; see
[docs/development.md](docs/development.md#tests).

## Pull requests

1. Fork the repository and create a topic branch off `main`.
2. Keep changes focused; match the surrounding code style (the codebase uses
   `from __future__ import annotations`, type hints, and Qt-free engine modules
   where possible; see [docs/development.md](docs/development.md)).
3. Add or update tests for behavior changes. Prefer tests that work on synthetic
   NumPy data (no SDK required) where possible, so CI can run them.
4. Make sure `python -m pytest -q` passes locally.
5. Open a pull request describing the change and the motivation. Continuous
   integration will run the SDK-independent portion of the suite automatically.

## Reporting bugs

Please use the issue templates. Include your OS, Python version, the FLIR File
SDK version, the recording format involved (SEQ/ATS/CSQ/…), and steps to
reproduce. Do **not** attach proprietary recordings or SDK binaries to issues,
and check screenshots and logs for anything that is not yours to share (file
paths, test names, measured values).

## License

By contributing, you agree that your contributions will be licensed under the
**GNU General Public License v3.0 or later**, the same license as the project
(see [LICENSE](LICENSE)).
