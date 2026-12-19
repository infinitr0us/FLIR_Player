# SPDX-FileCopyrightText: 2026 Yuchuan Li <Yuchuan.Li@outlook.com>
# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from .main_window import MainWindow
from .style import apply_app_theme


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="FLIR Thermal Player")
    parser.add_argument("recording", nargs="?",
                        help="Optional SEQ, ATS, SFMOV, CSQ, FFF, PTW or radiometric TIFF file")
    parser.add_argument("--smoke-test", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--smoke-output", type=Path, help=argparse.SUPPRESS)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    app = QApplication(sys.argv[:1])
    app.setApplicationName("FLIR Thermal Player")
    app.setOrganizationName("Local")
    apply_app_theme(app)
    app.setAttribute(Qt.ApplicationAttribute.AA_DontShowIconsInMenus, False)

    window = MainWindow(args.recording)
    window.show()

    if args.smoke_test:
        if not args.recording:
            parser = build_parser()
            parser.error("--smoke-test requires a recording")
        state = {"finished": False}

        def finish(code: int) -> None:
            if state["finished"]:
                return
            state["finished"] = True
            if code == 0 and args.smoke_output is not None:
                args.smoke_output.parent.mkdir(parents=True, exist_ok=True)
                if not window.grab().save(str(args.smoke_output), "PNG"):
                    code = 4
            # A smoke-test exit obeys the same worker lifetime as an ordinary
            # close, including timeout/error paths during a noninterruptible SDK call.
            app.setQuitOnLastWindowClosed(False)
            if window.decoder.isRunning():
                window.decoder.finished.connect(lambda: app.exit(code))
                window.close()
            else:
                window.close()
                app.exit(code)

        def exercise_playback(*_args) -> None:
            def start() -> None:
                if window.current_packet is None or window._busy:
                    finish(3)
                    return
                initial_index = window.current_packet.index
                window.toggle_playback()

                def verify() -> None:
                    advanced = (
                        window.current_packet is not None
                        and window.current_packet.index > initial_index
                    )
                    if not advanced:
                        finish(5)
                        return
                    window.pause_playback(invalidate=True)
                    exercise_excel()

                QTimer.singleShot(1200, verify)

            QTimer.singleShot(120, start)

        def exercise_excel() -> None:
            """Write a tiny workbook through the real export job (bundling check)."""
            import tempfile

            from .excel_export import ExportOptions
            from .models import RoiShape
            from .zones import ZONE_KIND, ZoneSpec, split_box

            metadata = window.metadata
            dest = Path(tempfile.gettempdir()) / "flir-smoke-export.xlsx"
            dest.unlink(missing_ok=True)
            x, y = metadata.width // 2, metadata.height // 2
            spot = RoiShape(1, "cursor", ((x + 0.5, y + 0.5),), "Smoke")
            zones = [RoiShape(k + 2, ZONE_KIND, points, name) for k, (name, points) in enumerate(
                split_box(ZoneSpec(box=((x - 12, y - 4), (x + 12, y + 4)), count=3), metadata.width, metadata.height))]
            window.decoder.export_finished.connect(
                lambda ok, _message: exercise_tc() if ok and dest.is_file() else finish(6))
            window.decoder.request_export_excel({
                "kind": "excel", "dest": str(dest), "replace": [], "parameters_from": "file",
                "sources": [{"path": str(metadata.path), "label": "smoke", "rois": (spot, *zones),
                             "ignition_frame": 0, "current": True}],
                "options": ExportOptions(start_s=0.0, end_s=2.0, step_s=1.0, area_means="signal",
                                         sheets=frozenset({"validation", "tc"})),
            })

        def exercise_tc() -> None:
            """Read a TC workbook and run the TC job on a small region (openpyxl and engine bundling)."""
            import shutil
            import tempfile

            import xlsxwriter

            from .tcmatch import MatchOptions

            metadata = window.metadata
            folder = Path(tempfile.gettempdir()) / "flir-smoke-tc"
            shutil.rmtree(folder, ignore_errors=True)
            folder.mkdir(parents=True)
            book_path = folder / "tc.xlsx"
            book = xlsxwriter.Workbook(str(book_path))
            sheet = book.add_worksheet("TC")
            sheet.write_row(0, 0, ["Time (s)", "TC 1"])
            for k in range(120):
                sheet.write_row(k + 1, 0, [k, 20.0 + k])
            book.close()
            x, y = metadata.width // 2, metadata.height // 2
            window.decoder.tc_finished.disconnect(window._on_tc_finished)  # no results dialog
            # a counts-only recording reads the TC file, then stops at the calibration check
            window.decoder.tc_finished.connect(
                lambda ok, message, output: finish(
                    0 if (ok and output is not None and (folder / "summary.txt").is_file())
                    or (not ok and "No verified temperature calibration" in message) else 7))
            window.decoder.request_tc_match({
                "recording": str(metadata.path), "tc_file": str(book_path), "sheet": "TC",
                "options": MatchOptions(roi=(x - 8, y - 8, x + 8, y + 8)), "out_dir": str(folder),
                "cache_dir": None, "parameters_from": "file"})

        window.decoder.opened.connect(exercise_playback)
        window.decoder.failed.connect(lambda _message: finish(2))
        window.decoder.open_failed.connect(lambda _open_id, _message: finish(2))
        QTimer.singleShot(60000, lambda: finish(3))

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
