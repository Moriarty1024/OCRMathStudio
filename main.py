#!/usr/bin/env python3
"""OCRMathStudio 程序入口。

运行：python main.py
离线模式依赖（Tesseract / pix2tex）见 README.md。
"""
from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from app.config import ConfigManager
from app.ui.main_window import MainWindow
from app.ui.style import STYLESHEET


def _selftest() -> int:
    """命令行自检：验证内置依赖是否就绪，不启动 GUI。用于打包后验证开箱即用。"""
    import shutil
    from app.runtime_paths import app_base_dir, find_bundled_tesseract, configure_tesseract_env

    print("=== OCRMathStudio 自检 ===")
    print(f"frozen      : {getattr(sys, 'frozen', False)}")
    # 可选：--selftest <图片路径> 额外验证实际 OCR
    selftest_image = ""
    if "--selftest" in sys.argv:
        idx = sys.argv.index("--selftest")
        if idx + 1 < len(sys.argv) and not sys.argv[idx + 1].startswith("--"):
            selftest_image = sys.argv[idx + 1]
    print(f"base dir    : {app_base_dir()}")
    exe = find_bundled_tesseract()
    print(f"内置 tesseract: {exe or '未找到'}")
    try:
        import openpyxl
        print(f"openpyxl    : {openpyxl.__version__}")
    except ImportError:
        print("openpyxl    : 缺失")
    if exe:
        configure_tesseract_env()
        try:
            import subprocess
            result = subprocess.run(
                [str(exe), "--list-langs"], capture_output=True, text=True, timeout=20
            )
            langs = [line.strip() for line in result.stdout.splitlines()
                     if line.strip() and not line.startswith("List of")]
            print(f"可用语言包  : {langs}")
            if selftest_image:
                try:
                    from pathlib import Path
                    from PIL import Image
                    import pytesseract
                    from app.table_utils import table_from_data_dict

                    pytesseract.pytesseract.tesseract_cmd = str(exe)
                    with Image.open(selftest_image) as im:
                        img = im.convert("RGB")
                    text = (pytesseract.image_to_string(img, lang="eng") or "").strip()
                    data = pytesseract.image_to_data(img, lang="eng", output_type=pytesseract.Output.DICT)
                    table = table_from_data_dict(data)
                    print(f"OCR 文字样本: {text[:80]!r}")
                    print(f"OCR 表格行数: {len(table)}")
                    assert text, "OCR 未识别到任何文字"
                except Exception as exc:  # noqa: BLE001
                    import traceback
                    traceback.print_exc()
                    print(f"SELFTEST_OCR_FAIL: {exc}")
                    return 1
            print("SELFTEST_OK")
            return 0
        except Exception as exc:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            print(f"SELFTEST_FAIL: {exc}")
            return 1
    print("SELFTEST_FAIL: 未找到内置 Tesseract")
    return 1


def main() -> int:
    if "--selftest" in sys.argv:
        return _selftest()
    # 高分屏支持（Qt6 默认已启用 DPI 缩放，这里保持策略一致）
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("OCRMathStudio")
    app.setStyleSheet(STYLESHEET)

    window = MainWindow(ConfigManager())
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
