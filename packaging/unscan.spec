# -*- mode: python ; coding: utf-8 -*-
"""Unified PyInstaller spec for unSCAN (Windows x64 & macOS Apple Silicon / Intel)."""

import sys
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs

SPEC_DIR = Path(SPECPATH).resolve()
ROOT_DIR = SPEC_DIR.parent
IS_MAC = sys.platform == "darwin"
IS_WIN = sys.platform == "win32"

datas = [
    (str(ROOT_DIR / "src" / "paddle_pdf_ocr" / "web"), "paddle_pdf_ocr/web"),
    (str(ROOT_DIR / "assets" / "app_icon.png"), "assets"),
    (str(ROOT_DIR / "assets" / "app_icon.ico"), "assets"),
]
binaries = []
hiddenimports = [
    "uvicorn.logging",
    "uvicorn.loops",
    "uvicorn.loops.auto",
    "uvicorn.protocols",
    "uvicorn.protocols.http",
    "uvicorn.protocols.http.auto",
    "uvicorn.protocols.http.h11_impl",
    "uvicorn.protocols.websockets",
    "uvicorn.protocols.websockets.auto",
    "uvicorn.lifespan",
    "uvicorn.lifespan.on",
    "fastapi",
    "starlette",
    "pydantic",
    "anyio",
    "anyio._backends._asyncio",
    "httpx",
    "httpcore",
    "h11",
    "certifi",
    "bs4",
    "img2pdf",
    "PIL",
    "pymupdf",
    "fitz",
    "bottle",
    "proxy_tools",
]

datas += collect_data_files("webview")

if IS_WIN:
    hiddenimports += [
        "webview.platforms.edgechromium",
        "webview.platforms.winforms",
        "pythonnet",
        "clr_loader",
    ]
    datas += collect_data_files("clr_loader")
    datas += collect_data_files("pythonnet")
    binaries += collect_dynamic_libs("clr_loader")
elif IS_MAC:
    hiddenimports += [
        "webview.platforms.cocoa",
        "objc",
        "Foundation",
        "AppKit",
        "WebKit",
        "Cocoa",
        "Security",
        "UniformTypeIdentifiers",
    ]

excludes = [
    "tkinter",
    "_tkinter",
    "pytest",
    "unittest",
    "paddleocr",
    "paddlex",
    "numpy",
    "scipy",
    "matplotlib",
    "cv2",
]

a = Analysis(
    [str(ROOT_DIR / "run_app.py")],
    pathex=[str(ROOT_DIR / "src")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
)

pyz = PYZ(a.pure)

exe_kwargs = dict(
    name="unSCAN",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)

if IS_WIN:
    exe_kwargs["icon"] = str(ROOT_DIR / "assets" / "app_icon.ico")

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    **exe_kwargs,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="unSCAN",
)

if IS_MAC:
    icns_path = SPEC_DIR / "macos" / "unSCAN.icns"
    app = BUNDLE(
        coll,
        name="unSCAN.app",
        icon=str(icns_path) if icns_path.is_file() else None,
        bundle_identifier="io.github.omicron1156.unscan",
        info_plist={
            "CFBundleName": "unSCAN",
            "CFBundleDisplayName": "unSCAN",
            "CFBundleShortVersionString": "0.1.0",
            "CFBundleVersion": "0.1.0",
            "NSHighResolutionCapable": True,
            "LSMinimumSystemVersion": "12.0",
            "NSAppTransportSecurity": {
                "NSAllowsLocalNetworking": True,
            },
        },
    )
