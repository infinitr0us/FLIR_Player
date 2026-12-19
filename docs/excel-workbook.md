# Excel workbook (raw counts with live temperatures)

*Export → Excel workbook (live temperatures)…* writes raw counts at the ROIs of
the open recording, and of any other recordings added in the dialog (each with
a saved ROI set), to an `.xlsx` workbook. Temperatures are Excel formulas over
those counts, so they follow the Settings sheet:

- **Settings:** emissivity, reflected temperature, atmosphere temperature and
  humidity, automatic or manual transmission, and an external window, with
  optional per-recording and per-ROI overrides. Also the display unit and
  whether values beyond the calibration are clamped like FLIR's software.
- **Data / Counts / Pixels:** one row per sample (every *x* seconds or every
  frame) in seconds from each recording's ignition frame. Spots store their
  count. Areas store min/max/mean counts plus every pixel's count (exact mean
  temperature) or, for larger areas, 128 bins of equal apparent-temperature
  width (equal pixel numbers where no temperature can be computed). Areas use
  bins above 400 pixels, or above a smaller size when the pixels would not fit
  Excel's 16,384 columns. On a flame-adjacent box of 11,200 pixels the binned
  mean was within 0.01 K of the exact one; the Validation sheet reports the
  error of each workbook. Samples outside the
  camera's calibrated range are shown grey (extrapolated), saturated ones red.
  An area measured by its mean signal is grey only when its mean count is
  outside the range (a clipped pixel still marks it saturated).
- **TC Compare:** paste logger data (up to 10 thermocouple columns and
  100,000 rows; filled from a TC fit, it takes the fit's first 10 TCs); each
  ROI can be mapped to a thermocouple column. It gives IR − TC and the emissivity that would make them agree. A
  value above 1 means no emissivity can: the camera sees flames, hot gas or a
  hotter area than the thermocouple. Each ROI's *Use* column (1 or 0) picks the
  rows the Emissivity Match counts.
- **Emissivity Match:** one emissivity for every ROI with a TC. For each
  candidate between two limits (0.90 to 0.98 in steps of 0.01 to start) it
  gives the root mean square of IR − TC per ROI and over all TCs (every TC
  counts the same), marks the best value, and charts the error against the
  emissivity. It also shows each TC's own best value (the lowest error between
  0.05 and 1.00), and says so when the best match lies beyond a limit or when
  the TCs want clearly different values (one value cannot fit them all). A step
  too fine for the table's 41 rows is widened so the table always reaches the
  highest limit. Rows count where Use = 1, IR and TC
  are both present, the ROI's mean signal is inside the camera's calibrated
  range and not saturated, and the time is inside the sheet's window. Every
  emissivity is scored on the same rows: one that leaves some of them without
  a temperature (hot surroundings can do this) gets no score, and the score
  over all TCs needs a score for every TC. Type the result as the emissivity
  on Settings and every zone follows.
- **Summary, Charts, ROI Map, Validation, Source:** peaks, times to
  thresholds and TC statistics; charts grouped by ROI name across recordings;
  where the ROIs are; formulas against the File SDK; calibration provenance.

The conversion is FLIR's measurement formula,
`T = B / ln(R / (K1·counts − K2 + O) + F)`, where R, B, F, O come from the
recording's own calibration record. For SEQ/CSQ, that record and a fit to the
File SDK's temperatures must agree and reproduce the SDK under changed
parameters before live formulas are written (typically to 5 × 10⁻⁵ K). The temperatures carry
their values for the initial settings, so viewers that do not recalculate
still show them; the TC Compare comparisons and the Summary's TC statistics
show `#N/A` or a dash until the workbook is recalculated in Excel.
Cameras whose counts do not follow the curve, such as the A8303sc, are
calibrated on the File SDK's radiance instead (see [Superframing cameras](superframing.md)), checked the same way. Recordings without a factory calibration, such
as ResearchIR user calibrations, are exported as counts only. *Export → Save ROI set…* stores the
ROIs and the ignition frame next to the recording (`<file>.rois.json`) for
reuse and for multi-camera workbooks; it also keeps which ROIs were split from
one box, so cell zones can be re-split after loading.

Options for many ROIs (they start this way above 8 areas, such as cell zones):
*Area means from the mean signal* stores no per-pixel columns (an area's mean
is then the temperature of its mean counts, the same for an even area; its
Status is the mean's, and its max, min and percentiles are greyed or left
blank by their own counts), and
*Max and min* can be left out. Excel reads every formula when it opens a
workbook, so fewer columns, a shorter time range or a longer interval open
faster.
