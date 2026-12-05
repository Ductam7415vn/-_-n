#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
APP="${1:-$HOME/Applications/APIScan.app}"
rm -rf build && mkdir -p build
swiftc -O -swift-version 5 -target arm64-apple-macos13 -framework AppKit -framework WebKit APIScan.swift -o build/APIScan
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
cp build/APIScan "$APP/Contents/MacOS/APIScan"
cp AppIcon.icns "$APP/Contents/Resources/AppIcon.icns"
mkdir -p "$APP/Contents/Resources/apiscan"
cp ../scripts/*.py ../scripts/*.html ../scripts/*.yml "$APP/Contents/Resources/apiscan/"
cp Info.plist "$APP/Contents/Info.plist"
codesign --force --deep -s - "$APP"
touch "$APP"
echo "Đã tạo $APP"
