# FLIR Thermal Player

[![CI](https://github.com/infinitr0us/FLIR_Player/actions/workflows/ci.yml/badge.svg)](https://github.com/infinitr0us/FLIR_Player/actions/workflows/ci.yml)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)

A Windows desktop player and analysis tool for FLIR radiometric recordings. It
opens `.seq`, `.ats`, `.sfmov` and `.csq` files (also FFF, PTW and radiometric
TIFF) through the FLIR File SDK and keeps all decoding work off the GUI thread.
For fire tests it adds Excel workbooks with live temperatures, emissivity from
thermocouples, cell zones and superframing cameras.

![The player with a box, ellipse, line and spot ROI](docs/images/player.png)

## Features

- **Playback:** recorded-timestamp playback with an optional constant-rate
  mode, frame stepping, scrubbing, play ranges, loops and 0.25×–4× speed;
  slow camera clocks are handled.
- **Display:** eleven color maps and a custom palette editor; dynamic, fixed
  or ROI-based scaling; plateau equalization, isotherms and segmentation;
  zoom, pan, flips and 90° turns.
- **Measurement and analysis:** counts, radiance and temperature units with
  editable object parameters; box, ellipse, line and spot ROIs with
  statistics, temporal, profile and histogram plots, frame metadata and
  source details.
- **Processing:** point, spatial and temporal filters and reference-frame
  arithmetic.
- **Export:** images with composition options, 16-bit and float TIFF, MP4 and
  WMV movies, image series, NumPy and CSV data, ROI bitmasks, and ATS
  extraction of one or several recordings.
- **Excel workbooks:** raw counts at the ROIs of one or several recordings,
  with temperatures as live Excel formulas, thermocouple comparison and
  emissivity matching. [More](docs/excel-workbook.md)
- **Emissivity from thermocouples:** finds each thermocouple's pixel and the
  logger's time offset, then fits the emissivity. [More](docs/thermocouples.md)
- **Cell zones:** splits a box over a battery module into one zone per cell
  and finds one emissivity for all of them. [More](docs/cell-zones.md)
- **Superframing cameras (A8303sc):** the presets joined into one picture, or
  one preset at a time. [More](docs/superframing.md)

The full feature list, the keyboard controls and how analysis and exports
behave are in [Using the player](docs/player.md).

## Requirements

- Windows with 64-bit Python 3.11.
- The **FLIR File SDK** (the `fnv` / `FileSDK` Python package). It is **not
  distributed with this project**: it is proprietary to FLIR/Teledyne and
  marked export-controlled (EAR99). Obtain the wheel for your Python version
  from FLIR. The player is tested with **FileSDK 2026.1.2** (recommended). It
  still runs with 5.0.1, but that version can crash when switching units on
  recordings with a ResearchIR user calibration. FileSDK 2026.1 needs the
  Microsoft Visual C++ runtime 14.40 or newer (a current Visual C++
  Redistributable).

## Install and run

```powershell
pip uninstall FileSDK   # only when replacing an older version
pip install FileSDK-2026.1.2-cp311-cp311-win_amd64.whl
pip install -r requirements.txt
python flir_player_app.py                 # or open a recording directly:
python flir_player_app.py recording.seq
```

`run.bat` does the same with a double-click: it activates a Conda environment
named `FLIR` when Conda is on the `PATH`, and else runs the `python` on the
`PATH`. Started from a terminal with a venv or a Conda environment other than
base activated, it uses that environment instead.

## Standalone Windows executable

`build_exe.bat` builds a single-file executable that runs without Python on the
target computer. **No prebuilt executable is published**: it embeds the FLIR
File SDK's native components, which are not ours to redistribute. Build it
yourself and share it only with users your FLIR SDK license permits. See
[Building the executable](docs/development.md#building-the-executable).

## Documentation

| Page | Contents |
| --- | --- |
| [Using the player](docs/player.md) | Full feature list, keyboard controls, analysis and export behavior |
| [Excel workbook](docs/excel-workbook.md) | Raw counts with live temperature formulas, TC Compare, Emissivity Match |
| [Emissivity from thermocouples](docs/thermocouples.md) | The TC fit: time offset, TC pixels, events, emissivity |
| [Cell zones](docs/cell-zones.md) | Zones over a battery module and one emissivity for all of them |
| [Superframing cameras](docs/superframing.md) | A8303sc presets, shutter frames, radiance calibration |
| [Development](docs/development.md) | Code layout, architecture, tests, building, conventions, releasing |
| [Changelog](CHANGELOG.md) | Every release |

Contributions are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Copyright (C) 2026 Yuchuan Li &lt;Yuchuan.Li@outlook.com&gt;

The FLIR Thermal Player application code in this repository (the `flir_player`
package, `flir_player_app.py`, the tests, and the packaging scripts) is licensed
under the **GNU General Public License v3.0 or later**. See the [LICENSE](LICENSE)
file for the full text.

This license covers **only** the code written for this project. It does **not**
cover, and this project does **not** grant any rights to:

- **The FLIR File SDK** (`FileSDK` / the `fnv` package and its native
  binaries). This is proprietary to FLIR/Teledyne, is marked export-controlled
  (EAR99), and is **not** included in this repository. Obtain it from FLIR under
  their own license terms.
- **FLIR ResearchIR** and its documentation, referenced here only as a feature
  benchmark. "FLIR" and "ResearchIR" are trademarks of their respective owners;
  this is an independent project and is not affiliated with or endorsed by FLIR
  or Teledyne.

Because the packaged Windows executable embeds proprietary, export-controlled
FLIR components, do not redistribute a built `.exe` outside the users your FLIR
SDK license permits.
