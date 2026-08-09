"""
py2app 用ビルド設定ファイル
JPG→PDF変換・結合ツールを macOS の .app にパッケージ化します。

使い方:
    python3 setup.py py2app
"""

from setuptools import setup

APP = ["jpg_to_pdf_merger.py"]
DATA_FILES = []
OPTIONS = {
    "argv_emulation": False,  # Apple SiliconではFalse推奨(Trueだと起動不安定なことがある)
    "iconfile": None,          # アイコンファイル(.icns)があればここにパスを指定
    "plist": {
        "CFBundleName": "JPG to PDF Merger",
        "CFBundleDisplayName": "JPG to PDF Merger",
        "CFBundleIdentifier": "com.example.jpgtopdfmerger",
        "CFBundleVersion": "1.0.0",
        "CFBundleShortVersionString": "1.0.0",
        "NSHighResolutionCapable": True,
    },
    "packages": ["PIL"],
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={"py2app": OPTIONS},
    setup_requires=["py2app"],
)
