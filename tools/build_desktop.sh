#!/bin/sh
# Build on the target OS; PyInstaller is a build-only dependency.
set -eu
cd "$(dirname "$0")/.."
python3 -m PyInstaller --noconfirm --clean --windowed --name "HB PILOT" \
  --distpath build/desktop --workpath build/pyinstaller --specpath build \
  --add-data "$PWD/honey_badger/examples:examples" --add-data "$PWD/docs:docs" \
  --add-data "$PWD/LICENSE:." --add-data "$PWD/LICENSE-CC-BY-4.0:." --add-data "$PWD/LICENSE-MIT-LEGACY:." \
  --add-data "$PWD/NOTICE.md:." --osx-bundle-identifier org.honeybadger.pilot \
  honey_badger/studio.py
