# Using the player

## Features

### Opening and playback

- Open Recent on the Open button (last 8 recordings, persisted) and wider
  format support: SEQ, ATS, SFMOV, CSQ plus FFF, PTW, and radiometric TIFF.
- Drag-and-drop opening, full-screen inspection, tooltips, and keyboard shortcuts.
- Play, pause, single-frame stepping, timeline scrubbing, and 0.25×–4× speed.
- Recorded-timestamp playback rather than a hard-coded frame interval, with an
  optional constant-rate mode (`R`) for recordings that dropped frames at
  capture time and would otherwise play back as unevenly as they were recorded.
- Play-range start/end markers on the timeline (`I` / `O` to set, `X` to
  clear, draggable on the slider) that constrain playback and seed the
  Extract dialog; optional loop playback (`L`).
- Capture-cadence reporting: the Source tab states the average frame rate and,
  where the camera's preset rate is known, how many frames of the capture grid
  the file actually stored.
- Slow camera clocks are handled: ResearchIR's A700 SEQ files stamp 30 Hz
  frames 32.8 ms apart, so their times come from the frame number at the
  camera rate, in the player and in workbooks. Other recordings that store
  more frames than their timestamps allow get a note on the Source tab.
- A byte-budgeted frame cache (64 MiB by default); the application never loads
  the full recording into RAM, and long temporal-plot sessions are bounded per
  ROI with excursion-preserving downsampling.

### Display

- Dynamic per-frame scaling or a user-defined fixed range.
- Scale-from-ROI range mode alongside dynamic and fixed scaling.
- Eleven built-in color maps with invert, plus a custom gradient palette
  editor (draggable color stops, persisted across sessions).
- Plateau-equalization AGC with an aggressiveness control, alongside linear.
- Zoom (fixed levels ¼×–4× plus mouse-wheel zoom), pan (middle-drag or drag on
  empty space), and an overlay minimap with viewport rectangle.
- Software image flip, horizontal and vertical, and 90° turns left or right
  for a camera mounted on its side. Only the picture turns: ROIs, zones, the
  readout and every exported number stay in the recording's own pixels.
  Image and movie exports show the turned picture; the Excel workbook's ROI
  map and the TC results keep the recording's orientation.
- Overlay toggles: clipping indicators for pixels the SDK clamped at the ends
  of the calibrated range (saturated ones included) and min/max location
  markers for the image and each ROI.
- Isotherms (Above / Below / Interval) with limits editable in the inspector
  or by dragging directly on the color bar.
- Segmentation: user-defined valid range with blue/red out-of-range display
  and auto-scale restricted to valid pixels.

### Measurement and analysis

- Counts, object signal, factory/user temperature (°C, °F, K, °R), and radiance
  modes, driven by the units the file actually supports.
- Editable measurement (object) parameters (emissivity, reflected and
  atmosphere temperature, atmospheric transmission, distance, relative
  humidity, and external optics) with one-click reset to the file defaults.
  They apply to temperatures: in Counts the panel stays greyed out and says so.
- Object parameters start from the camera's recorded values even when a
  ResearchIR workspace saved in the file overrides them; the saved values are
  listed on the Source tab and one click applies them.
- NUC / bad-pixel apply toggles when the recording carries embedded corrections.
- Analysis ROIs: box, ellipse, line, and pinned spot meters drawn directly on
  the image, with selection, move, resize, and per-ROI color coding.
- Live cursor coordinates and radiometric value inspection in every ROI tool,
  plus the pixel extent of the ROI being drawn, edited or hovered (box and
  ellipse pixel ranges and size; line endpoints, length and angle).
- A tabbed analysis panel with: per-ROI statistics (min/max/mean/std-dev/
  pixel-count plus a whole-image column, pause, CSV export), temporal plot of
  ROI statistics versus time (history bounded per ROI, downsampled for
  display without losing short excursions), line-profile plot, histogram
  plot, per-frame header metadata (with entry picker), and static source
  information (camera, lens, calibration ranges).

### Processing

- File operation: add / subtract / multiply / divide by a reference frame
  (any frame of the open file or of another same-size recording).
- Point (gain, offset, exp, ln, sqrt), spatial (gaussian, window average,
  median), and temporal (min, max, frame average, sliding subtraction)
  filters, applied in a pipeline inside the decoder thread. The median kernel
  size is capped per resolution to bound memory, and the inspector always
  shows the kernel actually applied.

### Export

- PNG display export plus raw NumPy and CSV export.
- Still-image export with composition options (color bar, ROIs and names,
  min/max markers, timestamp burn-in, border) to PNG, BMP, JPEG, TIFF 16-bit,
  or TIFF 32-bit float, with an optional statistics sidecar CSV.
- Movie export to MP4 (H.264) or WMV with frame range, skip pattern, frame
  rate, and the same composition options.
- Numbered image-series export with a frame-skip pattern and an optional
  per-frame statistics CSV.
- ROI bitmask export (one PNG mask per ROI, with the same pixel coverage as
  the statistics).
- Extract: trim a recording to a frame range (with optional decimation) into a
  new ATS file, with progress and cancel. Note: the File SDK only extracts
  from ATS sources.
- Batch extract of multiple ATS recordings into a folder, with an honest
  per-file report (the SDK extracts from ATS sources only).

### Fire-test analysis

- Excel workbook export for thermocouple comparisons: raw counts at the ROIs
  of one or several recordings (e.g. several cameras) on a shared timeline in
  seconds from each recording's ignition frame, with temperatures as live
  Excel formulas. Changing emissivity, reflected temperature, transmission or
  an external window in the workbook recalculates every value, chart and
  summary; a Validation sheet shows the formulas reproduce the File SDK.
  Also: a TC Compare sheet with matching emissivity, a Summary with peaks and
  threshold times, ROI maps, and saved ROI sets (with the ignition frame) for
  reuse across tests. See [Excel workbook](excel-workbook.md).
- Emissivity from thermocouples: given the TC logger file of a test, the player
  finds each thermocouple's pixel and the logger's time offset, fits the
  emissivity per TC where IR and TC can be compared, and hands the result to
  the player (ROIs, ignition frame, emissivity) or to an Excel workbook. See
  [Emissivity from thermocouples](thermocouples.md).
- Cell zones: split a box drawn over a battery module into zones, one per cell
  (18 by default, numbered from the heater end), that follow a slanted module,
  dividers that lean in the picture and the camera's distance to each end
  (perspective), with dividers that can be dragged; and find one emissivity
  for all of them in the workbook: an Emissivity Match sheet gives the error
  between the zones and their thermocouples for every emissivity between two
  limits (0.90 to 0.98 to start). See [Cell zones](cell-zones.md).
- Superframing recordings (FLIR A8303sc): the presets joined into one picture or one preset
  at a time, in the player, in Excel workbooks and in the TC fit, with presets that disagree
  and shutter frames left out. See [Superframing cameras](superframing.md).

## Controls

| Action | Control |
| --- | --- |
| Open recording | `Ctrl+O` or drag a file onto the window |
| Reopen a recent recording | arrow next to the Open button |
| Play / pause | `Space` |
| Previous / next frame | `Left` / `Right` |
| Jump 10 frames | `Shift+Left` / `Shift+Right` |
| First / last frame | `Home` / `End` |
| Export rendered frame | `Ctrl+E` |
| Draw ROI | left toolbar: box, ellipse, line, or spot; drag on the image (click for spot) |
| Edit ROI | select tool: drag body to move, drag handles to resize |
| Delete selected ROI | `Del` or the toolbar trash button |
| Split a box into cell zones | select the box, then the toolbar columns button (select a zone and press it again to re-split or join the zones back) |
| Show / hide analysis panel | toolbar table button (Statistics, Temporal, Profile, Histogram, Metadata, Source tabs) |
| Zoom in / out | `+` / `-`, mouse wheel, or the toolbar magnifier buttons |
| Fit to window / 100 % | `0` / `1` |
| Pan | middle-drag, or drag empty space with the select tool while zoomed |
| Set play-range start / end | `I` / `O` (drag the markers on the timeline to adjust) |
| Clear play range | `X` |
| Loop playback | `L` or the transport repeat button |
| Constant-rate playback | `R` or the transport square-wave button |
| Full-screen inspection | `F` or double-click the thermal image |
| Leave full screen | `Esc` |

## Analysis and export behavior

Temporal filters use the trailing source-frame window
`max(0, frame - depth + 1) ... frame`. Seeking, reverse stepping, cache hits,
metadata refreshes and export use that same definition. Decimation selects
which results to write; intervening frames still contribute to filtering.
Reference arithmetic promotes integer Counts before calculating differences
or products. References use the current unit, object parameters and available
correction switches; an incompatible reference rejects the state change.

Changing numerical analysis settings clears temporal plot history. Editing an
ROI clears that ROI's history. Palette and zoom changes preserve it. The fixed
range, segmentation and isotherm limits follow the numerical domain: they are
kept through object-parameter, correction, spatial-filter and temporal
average/min/max changes, and convert between compatible temperature units
(subtraction uses temperature-difference conversion). Point filters, other
file operations, differences and incompatible unit or source changes re-seed
them from the new frame (an isotherm restarts at the middle of the range).

ROI coordinates are continuous image positions in which pixel *i* spans
[*i*, *i*+1), in the live view, under flips and turns and in exports. Boxes contain the
pixels whose centers lie inside their outline, ellipses test those centers,
and spots and line endpoints snap to, and measure, the pixel they are placed
on. Lines sample each major-axis pixel once. The hover readout shows the pixel
under the pointer and follows new frames and unit changes. Statistics,
histogram/profile sampling and masks share this coverage; profile distance is
in image pixels. Plateau-equalized legends use the frame's actual color
mapping.

Exports and extracts stage their output and publish only after successful
completion. An existing file is replaced only after you confirm it (the Save
dialog's own prompt counts), and a failed job restores what it replaced;
export dialogs suggest unused names. One exception: the ROI set the Excel
export saves next to the recording (*Save the ROI set and ignition frame next
to the recording*, on by default) is written when the export starts, replaces
an earlier one without asking, and stays if the export fails. Clip extraction still requires a new
filename. Source aliases are always rejected. Publication works on drives
without hard links (FAT32/exFAT). Batch extraction allocates distinct names and
saves a JSON report with the actual path and outcome for each input. Failed or
cancelled jobs remove their own staging files. Closing waits responsively for
SDK operations and writers to finish.

Numeric TIFF16 preserves unprocessed `uint16` Counts exactly. Other data is
mapped over the selected range; TIFF `ImageDescription` records the scale,
offset, clipping policy, unit, processing and measurement provenance. Use float
TIFF or NumPy export for processed values outside the display range or nonfinite
values. Numeric TIFFs have no RGB overlays, flips, turns or composition. Movie export
preserves the image dimensions and pads an odd edge by one pixel for encoding.
Still exports retain the frame chosen before the dialog; statistics CSV saves
the displayed statistics snapshot, including when the table is paused.

Preferences (recent files, palettes, dialog choices) live in the Windows
registry. Set `FLIR_SETTINGS_FILE` to an INI path to keep a run's preferences
there instead.
