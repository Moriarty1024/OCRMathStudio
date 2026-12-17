# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller 打包配置（Linux 目录模式 / Windows 单文件模式）。

用法：
    pyinstaller --noconfirm --clean OCRMathStudio.spec

环境变量 ONEDIR=1 强制目录模式（默认 Linux 为目录模式，Windows 为单文件）。
"""
import os
import sys
from pathlib import Path

ROOT = Path(SPECPATH)

# Windows 打包单文件 exe；Linux 打包目录（供 AppImage 使用）
onefile = os.environ.get("ONEDIR", "0") == "0" and sys.platform == "win32"

datas = [
    (str(ROOT / "assets" / "icon.png"), "assets"),
    (str(ROOT / "assets" / "icon.ico"), "assets"),
    (str(ROOT / "config.example.json"), "."),
]

# 内置可移植 Tesseract（引擎 + 中英文语言包），实现离线 OCR 开箱即用
# 由 packaging/prepare_runtime.py 生成到 runtime/tesseract/
_tess_root = ROOT / "runtime" / "tesseract"
if _tess_root.is_dir():
    datas.append((str(_tess_root), "runtime/tesseract"))
    print("[spec] bundled tesseract:", _tess_root)

hiddenimports = [
    "PySide6.QtCore",
    "PySide6.QtGui",
    "PySide6.QtWidgets",
    "PySide6.QtNetwork",
    "PySide6.QtSvg",
    "requests",
    "pytesseract",
    "PIL",
    "PIL.Image",
    "PIL.ImageOps",
    "openpyxl",
    "openpyxl.styles",
    "openpyxl.utils",
    "html.parser",
    "csv",
]

excludes = [
    "tkinter",
    "matplotlib",
    "pytest",
    "torch",
    "pix2tex",
    # pandas/numpy 仅用于 pytesseract 的 DataFrame/ndarray 输入（本软件不用），
    # 且 pytesseract 只捕获 ModuleNotFoundError —— 必须整体排除 pandas，
    # 否则 pandas 被收进来却因缺 numpy 抛通用 ImportError，导致 import pytesseract 失败。
    "pandas", "numpy",
    # openpyxl 的 lxml 加速后端非必需，用标准库 xml 即可，排除可省约 9MB
    "lxml",
    # 排除其它 Qt 绑定：PyInstaller 不允许一个程序里同时收集多套 Qt 绑定
    "PyQt5", "PyQt6", "PySide2",
    # 注意：不要用 excludes 排除 PySide6.Qt* 子模块 —— PyInstaller 会把整个
    # PySide6 识别为需排除的包，导致主程序 import PySide6 失败。
    # Qt 精简改为在打包后用 slim_bundle.py 删除无用的 Qt 插件/动态库。
]

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
)

pyz = PYZ(a.pure)

if onefile:
    exe = EXE(
        pyz, a.scripts, a.binaries, a.datas, [],
        name="OCRMathStudio",
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        icon=str(ROOT / "assets" / "icon.ico"),
    )
    coll = None
else:
    exe = EXE(
        pyz, a.scripts, [],
        exclude_binaries=True,
        name="OCRMathStudio",
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        console=False,
        icon=str(ROOT / "assets" / "icon.ico") if sys.platform == "win32" else None,
    )
    coll = COLLECT(
        exe, a.binaries, a.datas,
        strip=False,
        upx=False,
        name="OCRMathStudio",
    )
