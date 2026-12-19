# SPDX-FileCopyrightText: 2026 Yuchuan Li <Yuchuan.Li@outlook.com>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Render the README screenshot (docs/images/player.png) from the sample local/data/2.seq.

Run from the repository root:  python scripts/readme_screenshot.py [out.png]
Preferences go to a temporary INI file, so the run leaves the registry alone.
"""
import os
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("FLIR_SETTINGS_FILE", str(Path(tempfile.mkdtemp()) / "p.ini"))
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "images" / "player.png"

from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication

from flir_player.main_window import MainWindow
from flir_player.style import apply_app_theme

app = QApplication([])
apply_app_theme(app)
w = MainWindow()
w.resize(1440, 1024)
w.show()


def wait(cond, ms=15000):
    end = time.time() + ms / 1000
    while time.time() < end:
        app.processEvents()
        if cond():
            return True
    return False


w.open_path(ROOT / "local" / "data" / "2.seq")
assert wait(lambda: w.current_packet is not None and not w._busy)
w.seek_to(420)
assert wait(lambda: w.current_packet.index == 420)
for kind, points in (("ellipse", ((300.0, 250.0), (400.0, 330.0))),
                     ("line", ((70.5, 330.5), (260.5, 440.5))),
                     ("cursor", ((470.5, 110.5),)),
                     ("rect", ((440.0, 280.0), (590.0, 400.0)))):
    w._add_roi(kind, points)
    assert wait(lambda: not w._busy, 5000)
assert wait(lambda: len(w.current_packet.roi_stats) == 4, 5000)
w.transport.slider.set_play_range(300, 1900)
for _ in range(40):
    app.processEvents()
canvas = w.canvas
canvas.grab()  # lay out the image rectangle before mapping a point into it
pos = canvas._image_to_widget(515.5, 340.5)  # inside the selected box
app.sendEvent(canvas, QMouseEvent(QEvent.Type.MouseMove, QPointF(pos), canvas.mapToGlobal(QPointF(pos)),
                                  Qt.MouseButton.NoButton, Qt.MouseButton.NoButton,
                                  Qt.KeyboardModifier.NoModifier))
for _ in range(40):
    app.processEvents()
print("readout:", canvas.readout_lines())
assert w.grab().save(str(OUT), "PNG")
print("saved", OUT)
w.close()
wait(lambda: not w.decoder.isRunning(), 5000)
