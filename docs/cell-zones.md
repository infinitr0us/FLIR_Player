# Cell zones and one emissivity

For a battery module seen from the side:

1. *Measurement → Fit Emissivity from TCs…* with the test's logger file (see
   [Emissivity from thermocouples](thermocouples.md)). This puts the logger and the recording on one clock and finds each
   thermocouple's pixel.
2. Draw a box over the row of cells (for example the top slice above a
   metal plate), select it and press the toolbar's columns button. Choose
   the number of zones (18), where zone 1 is (the heater end, named as the
   picture is shown, also when it is turned), the gap between zones (1 px
   leaves out the mixed pixels where two cells meet) and the box edges in
   pixels. The zones preview on the image, and the dialog says which
   zone each TC pixel falls in: TCs on cells 3, 6 and 9 should land in zones 3,
   6 and 9. If the module runs at a slant in the picture (a camera looking
   along it from above), draw the box over the row of cells at its left end and
   type the row's first and last pixel rows at the box's last column under
   *Rows at the last column*: the zones' upper and lower edges then run
   straight along the slant. Zones are four-sided: if the dividers between cells
   lean in the picture (the module seen at an angle), set *Divider lean*, the
   pixels a divider's lower end lies along the row from its upper end (watch the
   preview); if one end of the module is farther from the camera, give both
   *Camera distance* values (zone 1's end, then the far end, in any one unit)
   and the zones narrow towards the farther end. After the split, drag a zone's
   corner to move that divider along the row (the zones on both sides follow),
   or drag a zone to move all of them; re-splitting keeps dividers moved by hand
   while the number of zones stays the same.
3. *Export → Excel workbook…* with *Fill TC Compare* ticked and *From the
   last TC fit* selected: each TC is paired with its zone, the logger data sit at the fitted
   time offset, and Use = 1 marks the seconds the fit used (no flames on the TC,
   IR in range). Time 0 starts at logger time 0 and the range at the logger's
   first to last second, so the workbook's seconds are the TC file's. Only the
   zones with a TC are compared, which keeps the workbook quick to open.
4. In the workbook, the Emissivity Match sheet gives the best emissivity within
   the limits; set it on Settings.

A zone averages a whole cell, which reads colder than the spot under a TC
wherever the cell heats unevenly, so a TC matched against its whole zone wants
a lower emissivity than at its own few pixels. To match at the TC itself, press *Add TC ROIs to Player* in the TC results before exporting:
each TC then pairs with its small box (the smallest ROI holding the pixel), and
the zones report every cell at the matched emissivity.

Without a TC fit, choose *From a TC file, timed by the clocks* under
*Fill TC Compare*, then choose the logger file and sheet. The camera and
logger clocks place time 0 and set the range to the logger's span inside the
recording. If either clock is missing or the clocks put the log outside the
recording, the dialog says why and takes the ignition frame you set as logger
time 0. T1, T2 and T3 start paired with cells 3, 6 and 9 counted from the
heater end, using the zones' names. Edit *TCs and zones* to change those pairs;
unknown or repeated names must be corrected before TC Compare can be filled.
Use = 1 marks valid TC readings at least 50 °C with no flame jump on the TC;
no TC pixel or emissivity fit is needed. Check the TC and zone curves for a
time shift, especially with the A700's slow clock. If they are shifted, set
*Logger time 0* to *At the ignition frame* and give the frame where the
logger's time 0 really is: the TC readings and Use then follow that frame, and
the dialog says how far it is from the clocks. The recording's TC file, the
pairs and that choice are remembered when you press Export.
You can still untick *Fill TC Compare* and paste the logger data yourself.

Without *Camera distance*, zones are equally wide along the module. TCs on the top face can read the
jet flames and run hotter than the surface the camera sees, which pulls the
best value toward the lower limit; the sheet says so.
