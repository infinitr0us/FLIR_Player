# Emissivity from thermocouples

*Measurement → Fit Emissivity from TCs…* compares the open recording with the
thermocouples of the same test. Choose the logger export (`.xlsx` with a sheet
named like TC data, or `.csv`/`.txt`, time in seconds or minutes in one of the
first columns) and tick the TCs that sit on a surface the camera sees; TCs in
air or gas have no pixel (TC trees and the lab workbooks' *Cell Temp* and
*TRIM temp* start unticked). A box ROI around the battery, chosen as the search
region, makes the run faster. The first run reads every frame once and keeps
per-second statistics in the results folder (`cache/`; delete it to free the
space), so later runs with the same search region take a minute or two.

What it does (`flir_player/tcmatch.py`, also a command line:
`python -m flir_player.tcmatch RECORDING TC_FILE`):

1. **Time and pixels.** Every pixel's counts are correlated with each TC's
   blackbody signal over all time offsets. Counts are linear in that signal at
   the TC's own pixel whatever the emissivity, so the best match gives the
   logger's time 0 in the recording (one offset for all TCs) and each TC's
   pixel, with the nearby pixels that match almost as well. The offset can be
   given instead (*Logger time 0 is at frame…*).

   Where a fire spreads cell by cell, the TC shapes alone may not fix the
   time: each cell's curve resembles the next cell's some minutes later. A lab
   workbook says when logging started (its `LogFile_…` sheet) and which Log row
   is time 0 (the TC sheet's time formulas), and the recording's first frame
   has a clock, so *Near the camera and logger clocks* (the default) searches
   only within 2 minutes of where the clocks put logger time 0. Whole hours
   between the clocks are set aside, because cameras often keep UTC or a time
   zone without daylight saving; the clocks then place logger time 0 within
   half an hour of the recording's start, and when no TC matches there the
   fit tries the same place whole hours earlier and later (a camera started
   long after the logger) and says which it took. A match more than 2 minutes
   from the clocks
   is reported, as is a match at the edge of that window or a given frame far
   from them. *Anywhere in the recording* searches every offset.
2. **Events.** Stretches where IR and TC can be compared are chosen by rules
   that never compare them: the TC is working and hot enough, there are no
   flames in front of the spot (flicker), the IR is in the camera's range, and
   the TC has not just jumped (a flame or jet on a TC makes it read neither the
   gas nor the surface for a while).
3. **Emissivity.** Each event gets the emissivity that best explains the IR;
   events that would need more than 1 are reported, not used. A TC's value is
   the median of its events. TCs on differently painted spots keep their own
   values; one common value is given only when they agree.

The results dialog lists each TC (pixel, match, emissivity, events, spread),
shows the summary and a figure per TC, and can add an N × N box at each TC
pixel (the block the fit used; the ignition frame is set to logger time 0), set
the player's emissivity to a TC's value, or save an Excel workbook whose ROIs
start at their TC's emissivity with the logger data on the TC Compare sheet. The results
folder keeps `summary.txt`, `result.json`, `overview.png` and the ROI set.
When the recording is opened again, the player reopens the last fit from its
default results folder (`<recording>_tcmatch`, reading the TC file again), so a
workbook can be filled from it in a later session; the setup dialog also offers
the last run's search region, whose saved statistics make a rerun quick.
Superframing recordings use the frames of one preset (the player's, the
lowest of presets joined, else the lowest range), timed by the camera clock,
leaving out frames the camera's shutter covered. Recordings without a factory
calibration cannot be fitted.
