# Development

How the code is organized, how to test and build it, the conventions the code
follows, and the design decisions to keep. For contributing in general (what
never to commit, pull requests), see [CONTRIBUTING.md](../CONTRIBUTING.md).

## Setup

```powershell
# 1. Install the FLIR File SDK you obtained from FLIR (see the README), e.g.:
pip install FileSDK-2026.1.2-cp311-cp311-win_amd64.whl

# 2. Install the project in editable mode with the test extras:
pip install -e ".[dev]"

# 3. Run the app (or `python -m flir_player`, or the `flir-thermal-player` command):
python flir_player_app.py
```

Notes on FileSDK 2026.1:

- Its extension modules cannot find their own native DLLs. The player loads
  them from `fnv/_lib` when the `flir_player` package is imported, so scripts
  that use both must import `flir_player` before `fnv` (and, to be safe,
  before numpy and matplotlib). Set `FLIR_SDK_DEBUG=<log file>` to record what
  the DLL preload did.
- Its DLLs need the Visual C++ runtime 14.40 or newer (see
  [Building the executable](#building-the-executable)).
- ATS/SFMOV clocks carry no year, and the SDK dates them in 1976. The player
  takes the year from the file's modification time (a recording that runs
  over New Year continues into the next year) and says so in the Source panel.
- `extract()` overwrites its destination at once and returns success even
  after the abort callback fired, so cancellation is detected by the player
  (`jobs.extract_recording`).
- Object-parameter writes take effect on every format, ATS included.
- A ResearchIR workspace saved into a recording (an XML record at its end)
  can override the file's object parameters, and the SDK applies it on open;
  `fff.saved_object_parameters` reads it.
- With FileSDK 5.0.1, switching units on recordings that carry a ResearchIR
  user calibration can crash the process inside the SDK; 2026.1 is clean.

## Code layout

`flir_player_app.py` launches `flir_player/__main__.py`. In `flir_player/`:

| Module | Role |
| --- | --- |
| `main_window.py` | `MainWindow`: menus, panels, wiring of the GUI to the decoder |
| `widgets.py` | Custom widgets: `ThermalCanvas` (image, ROIs, zones), timeline, title bar, `MessageDialog` / `ProgressDialog`, frameless dialogs |
| `style.py` | Theme, stylesheet and fonts (`apply_app_theme`) |
| `decoder.py` | `DecoderThread`, the only owner of the SDK object; frame cache, playback, export jobs |
| `source.py` | `FlirVideoSource`: SDK access, units, metadata, superframing presets |
| `models.py` | Data classes passed between threads (frames, ROIs, statistics, metadata) |
| `sdktime.py` | Frame timestamps: ATS year repair, slow camera clocks, frame rate |
| `render.py`, `orientation.py` | Colorization, palettes, plateau equalization; turns and flips |
| `processing.py`, `analysis.py` | Filters and file operations; numerical-domain rules for value controls |
| `geometry.py` | ROI pixel coverage shared by statistics, masks and exports |
| `plots.py` | Profile, histogram and temporal plot tabs |
| `export.py`, `compose.py`, `export_dialogs.py`, `extract.py`, `jobs.py` | Image, movie and series exports, ATS extraction, staged output publication |
| `excel_dialog.py`, `excel_export.py`, `workbook.py` | Excel workbook: dialog, count extraction on the SDK thread, XlsxWriter output |
| `radiometry.py`, `calibration.py`, `fff.py` | Counts to temperature outside the SDK, calibration fit and verification, FFF header parser |
| `tcdata.py`, `tcmatch.py`, `tc_dialog.py` | Thermocouple tables, the TC fit engine and CLI, its dialogs |
| `zones.py`, `zone_dialog.py` | Cell zones and their split dialog |
| `presets.py` | Superframing presets joined, shutter frames |
| `settings.py` | Preferences (`FLIR_SETTINGS_FILE` redirects them to an INI file) |

Modules marked Qt-free in their docstring (`excel_export`, `tcdata`,
`tcmatch`, `zones`, `presets`, `orientation`) must stay importable without a
GUI.

Outside the package: `tests/` (pytest), `packaging/` (PyInstaller spec, icon,
version resource, release metadata), `build_exe.bat`, `run.bat`, and
`scripts/readme_screenshot.py`, which renders `docs/images/player.png` from
the sample `local/data/2.seq`.

## Architecture

`DecoderThread` is the sole owner of the FLIR File SDK object. It returns
detached NumPy frames to the main thread and keeps a byte-budgeted LRU cache
(64 MiB by default) of recent packets. Interactive frame requests are
latest-wins: stale queued seek/scrub work is coalesced away before the SDK
touches it. Filter states are latest-wins too (each replaces the whole filter
state), while the other state changes (unit, parameters, corrections, ROIs,
references, exports) keep strict FIFO order.

Playback uses an absolute media clock anchored to each recording's frame
timestamps, so a recording that dropped frames during capture plays back as
unevenly as it was recorded; that wobble is in the file, not the player.
Constant-rate mode (`R`) re-anchors the same clock to frame number divided by
the recording's average rate instead, which paces frames evenly and preserves the
total duration; the elapsed-time readout keeps showing recorded time, so it
steps across the gaps. A recording whose timestamps run slow (see
`sdktime.frame_rate`) is paced and timed by frame number at the camera rate
instead. Decoding runs ahead of presentation through a small bounded
queue, so decode, processing, and rendering overlap the presentation wait
instead of serializing. If the player falls behind, it drops or skips forward
to stay on the media clock, which keeps the 0.25×–4× speed multipliers
wall-clock accurate; while a temporal filter is active every frame is still
decoded (only presentation drops), so filter state stays correct. Whole-image
statistics reuse the SDK's built-in image ROI when no processing is active,
and colorization runs in float32 with reusable scratch buffers and fused
overlay passes.

Set `FLIR_PERF_DEBUG=1` to print per-second playback counters (presented
fps, drops, skips, media-clock lateness) to stderr.

## Tests

```powershell
python -m pytest -q
```

The suite is data-aware. Tests that need the FLIR File SDK or a sample
recording are skipped when those are absent, so a bare clone and CI run the
SDK-independent part. `tests/conftest.py` looks for the samples in the
git-ignored `local/data/` folder: `1.ats`, `2.seq`, `3.csq` and
`a700_clip.seq` (a short A700 SEQ clip with a saved ResearchIR workspace).
The data tests check exact frame counts, timings and calibration values of the
maintainer's sample files, so other recordings under those names make them
fail rather than run. A test is skipped when its source, or a helper or
fixture it uses, names a missing sample, so keep these names out of tests
that do not read the file.

- **CI** (GitHub Actions, Windows, Python 3.11) installs the newest allowed
  versions of the dependencies and has no SDK. A test that builds fake SDK
  handles must start with `pytest.importorskip("fnv")`.
- **Settings:** the suite redirects preferences to a temporary INI file
  (`FLIR_SETTINGS_FILE`), so it never writes the registry. Probe scripts that
  create the main window should set `FLIR_SETTINGS_FILE` themselves.
- **Live Excel tests** (opt-in, need desktop Microsoft Excel and pywin32,
  `pip install pywin32`; some also the SDK): set `FLIR_EXCEL_LIVE=1`
  (PowerShell: `$env:FLIR_EXCEL_LIVE = "1"`) to run the `*_live.py` modules, which open written
  workbooks in Excel through COM and check that Excel computes what the
  writer cached. Their COM calls retry while Excel answers "call rejected"
  (busy).
- **Performance parity** (`tests/test_perf_parity.py`): SDK-vs-NumPy
  whole-image statistics across units and edge cases, float32 colorization
  tolerance parity against the float64 reference, request coalescing, prefetch
  and end-of-range presentation (including loop wraps), cache byte accounting
  and payload completeness, bounded temporal history and envelope
  downsampling, and filter-kernel parity.
- Qt tests run offscreen (`QT_QPA_PLATFORM=offscreen`), which hides palette
  differences; check unstyled widgets on the native platform as well.

Where the tests of each feature are (files named after a version hold the
feature that release added; the review files hold cross-feature regressions):

| Feature | Test files |
| --- | --- |
| Recordings, SDK, timing | `test_source.py`, `test_fff.py`, `test_sdk_upgrade.py`, `test_a700_recordings.py`, `test_extract.py` |
| Display, processing, ROIs | `test_display.py`, `test_render.py`, `test_processing.py`, `test_corrections.py`, `test_rois.py`, `test_stats.py`, `test_overlays.py`, `test_plots.py`, `test_zoom.py`, `test_transport.py` |
| Window and dialogs | `test_ui.py`, `test_ui_polish.py`, `test_v072.py` (quarter turns) |
| Image and movie export | `test_export.py` |
| Excel workbook | `test_excel_workbook.py`, `test_excel_export.py`, `test_excel_review_fixes.py`, `test_radiometry.py`, `test_v091_validation.py` |
| Emissivity from TCs | `test_tcmatch.py`, `test_tc_dialog.py`, `test_v071.py` (reopening a fit), `test_v073.py` (time match by the clocks), `test_v080_tc_clocks.py` (TC Compare without a fit) |
| Cell zones, Emissivity Match | `test_zones.py`, `test_zone_dialog.py`, `test_v074.py` (slanted), `test_v080_zones.py` (four-sided), `test_emissivity_match.py` |
| Superframing | `test_v090_a8303.py`, `test_v0_10_presets.py` |
| Performance | `test_perf_parity.py` |
| Live Excel (opt-in) | `test_*_live.py` |
| Review regressions | `test_review_regressions.py`, `test_review_2026_09_22.py`, `test_review_2026_10_01.py`, `test_wide_review.py`, `test_review_2026_11_10.py` |

Put a new test in its feature's file.

## Building the executable

A single-file 64-bit Windows GUI executable needs no Python, Conda or PySide6
on the target computer. It embeds the FLIR File SDK's native components, so it
is not distributed here: build it locally and share it only with users your
FLIR SDK license permits (check the license and the EAR notice in the
installed `fnv` package).

`build_exe.bat` builds with the Python environment activated in the terminal
it runs from (a venv, or a Conda environment other than base); otherwise it activates a Conda
environment named `FLIR` when Conda is on the `PATH` (and stops if there is
none), and else uses the `python` on the `PATH`. Then it:

1. installs/verifies the Python dependencies (`requirements.txt` and
   `packaging/requirements.txt`);
2. runs PyInstaller with `packaging/FLIR_Thermal_Player.spec`;
3. regenerates `release/BUILD_INFO.txt`, `release/SHA256SUMS.txt` and
   `release/README.txt` via `packaging/finalize_release.py`;
4. smoke-tests the built executable against the sample recordings
   `local/data/2.seq` and, when present, `local/data/1.ats`.

The PyInstaller specification explicitly includes the FLIR native DLLs and the
imageio-ffmpeg encoder binary, and excludes Anaconda's incompatible legacy ICU
shadow DLL. It also replaces the Conda environment's Visual C++ runtime
(14.27) with the newest copy found (Windows' own or PySide6's), because
FileSDK 2026.1 needs 14.40 or newer. The build log lists the runtime it
bundled.

The smoke test opens each recording, checks that playback advances, exports
an Excel workbook, and runs the TC job on a small region with a generated TC
workbook (a recording without a factory calibration passes when the job stops
at the calibration check). It runs with a Windows-only `PATH`, so
nothing from Conda can stand in for a missing bundled DLL, and requires an
exit code of exactly 0. Only a successful smoke test marks the release
metadata as verified. A build that fails the smoke test exits with code 2;
without `local/data/2.seq` the script says so and stops after the build,
leaving the release marked unverified.

## Code conventions

Coordinates and coverage:

- ROI coordinates are continuous image positions in which pixel *i* spans
  [*i*, *i*+1); flips mirror as W − x. Spots and line endpoints floor and
  snap to pixel centres; box and ellipse corners clamp to [0, W].
- ROI geometry text (readouts, extents) uses `geometry.pixel_index` and
  `geometry.area_extent`, which equal the coverage `roi_coordinates` measures,
  never the outline's bounding box.
- `ThermalCanvas._pixel_at` works in device pixels on a device-aligned image
  rectangle. Test fractional DPI scaling in a subprocess with
  `QT_SCALE_FACTOR`.
- Zones are always four-sided (kind `quad`, statistics measured by the app
  with an exact top-left fill rule); an upright quad covers exactly the
  pixels of the equivalent box.

Threads, jobs and output:

- Only `DecoderThread` touches the SDK. Jobs that need the open recording
  (Excel export, TC fit) borrow its handle on the decoder thread.
- State failures are routed through `DecoderThread.state_failed(request_id, …)`.
- Exports publish through `jobs.OutputTransaction(replace=<confirmed paths>)`:
  only files the user confirmed are replaced, and a backup is never lost. The
  ROI set the Excel export saves next to the recording is written directly,
  before the job (see [Using the player](player.md#analysis-and-export-behavior)),
  and the TC command line replaces its own result files without asking.
- Bitmask exports report on `DecoderThread.bitmasks_finished`;
  `export_finished` belongs to jobs that own the export progress dialog.
- Value controls (fixed range, isotherms, segmentation) re-seed only on a
  numerical-domain change (`analysis.value_transition`).

User interface:

- Messages and progress go through `MessageDialog` and `ProgressDialog`,
  never `QMessageBox` or `QProgressDialog`; errors are owned by the main
  window, not by `activeWindow()`. Success messages go through
  `MainWindow._notify` (a notice on the canvas).
- The window is frameless: eight `EdgeResizeGrip`s, `CaptionButton`s, and the
  right window edge kept free of controls (`WINDOW_EDGE_RESERVE`).
- Custom-painted widgets size themselves (`sizeHint`), not through stylesheet
  metrics. Canvas badge outlines use `strokePath`.
- Every application instance is set up with `style.apply_app_theme(app)`.

Excel workbook (`workbook.py`):

- XlsxWriter's `constant_memory` mode silently drops cells written to an
  earlier row; small sheets go through the `_Buffered` proxy.
- `use_future_functions` costs about 25 s per 5,000 rows, so `AGGREGATE` is
  written as `_xlfn.AGGREGATE` directly.
- Excel's open time grows with the number of defined names that row formulas
  cite, so row formulas cite cells (`_Writer._direct`).
- Cached formula results must be finite or an Excel error string
  (`_finite_or`); XlsxWriter writes NaN as `nan`.
- `write_workbook` owns a private XlsxWriter temporary directory; worksheets
  are created in `_Writer.build()`.
- Clock code uses repaired timestamps (`sdktime.TimestampRepair`, which
  unwraps a New Year rollover relative to the first stamp).

## Design decisions to keep

These were weighed in reviews and chosen on purpose; change them only for a
new reason.

- **TC fit time match:** near the camera and logger clocks by default. When
  no TC matches there, the fit tries the neighbouring whole hours and then
  stops with a warning instead of searching the whole recording: on a fire
  that spreads cell by cell, TC shapes alone can put the match tens of minutes
  off. The whole recording is searched (with a warning) only when no place
  near the clocks holds enough TC data, or a clock is missing. No hidden
  per-camera clock correction.
- **TC fit method:** the search correlates raw counts with each TC's
  blackbody signal (linear whatever the emissivity), not apparent
  temperatures, with which a neighbouring pixel can win; events are chosen by
  rules that never compare IR with TC (inside an event, only the seconds no
  emissivity from 0 to 1 can explain are left out); a TC's value is the median
  of its used events, and a common value is given only when the TCs agree.
  `below_range` (fitting IR below the calibrated range) stays off by default.
- **Flame on a TC:** a TC reading more than 30 K above any of its readings in
  the previous 5 s is not fitted from 5 s before that reading until 30 s after
  it (`flame_free`). A cap on the heating rate (it removed most of a good
  event) and a joint fit of emissivity and the TC's response lag (it found no
  lag and no gain) were tried instead and rejected.
- **TC tables:** `TcTable.index` looks a channel up by exact name, then a
  unique name in any case, then a number, then a unique prefix; ambiguity
  raises `AmbiguousChannel`. Headers in °F and in kelvin are refused, but "K"
  and a bare "(F)" are left alone (type-K thermocouples, position labels).
- **Timing:** a one-preset recording with dropped frames keeps its timing (no
  trusted camera rate; millisecond stamps would invent gaps). "Every frame"
  with camera timestamps stays mean-interval sampling.
- **Zones with gaps:** gaps stay centred on cell boundaries and the box ends
  lose `gap // 2`.
- **Emissivity Match:** a candidate is scored only where it covers the rows the
  highest candidate does, and "All TCs" only where every included ROI and TC
  pair has a score (`MATCH_PARTS`); *Rows used* counts the rows scored.
- **Mean-signal areas:** an area measured by its mean signal takes the mean's
  Status; its max, min and percentiles are blank or grey by their own counts.
- **Joined presets:** a row's constants are picked with exclusive 0/1 weights
  (`_pick`), never as a difference from the base preset. A preset with a count
  offset is left out, not corrected.
- **Saved fits:** a session's TC fit is tied to the recording's size and
  modification time plus the open generation; a replacement file with the same
  size and preserved mtime keeps the fit (no hashing on the GUI thread).
  Changing the TC file resets the by-frame logger time 0 to the clocks.

## Releasing

1. Bump the version in all four places: `pyproject.toml`,
   `flir_player/__init__.py` (`__version__`), `packaging/finalize_release.py`
   (`VERSION`) and `packaging/version_info.txt` (the `filevers` / `prodvers`
   tuples and the `FileVersion` / `ProductVersion` strings).
2. Add a `## X.Y.Z — YYYY-MM-DD` section at the top of `CHANGELOG.md`, ending
   with a `[Full comparison](https://github.com/infinitr0us/FLIR_Player/compare/vA...vB)`
   link.
3. Run the full suite with the SDK and samples, and the live Excel tests;
   build the executable and let its smoke test pass.
4. Merge to `main` and wait for CI ("Tests (Windows, Python 3.11)") to pass.
5. Tag `vX.Y.Z` (annotated) and publish a GitHub release. Never attach the
   executable: it contains the FLIR File SDK.
