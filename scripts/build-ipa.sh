#!/usr/bin/env bash
# Build a signed Frame9 .ipa on macOS.
# Usage: TEAM_ID=ABCDE12345 ./scripts/build-ipa.sh
set -euo pipefail
cd "$(dirname "$0")/.."

fail() { echo "error: $*" >&2; exit 1; }

[[ "$(uname -s)" == "Darwin" ]] || fail "an .ipa needs macOS and Xcode. Run this on a Mac."
command -v xcodebuild >/dev/null 2>&1 || fail "xcodebuild not found. Install Xcode from the App Store."
command -v pod >/dev/null 2>&1 || fail "CocoaPods not found. Run: sudo gem install cocoapods"

: "${TEAM_ID:?set TEAM_ID to the 10-character team id from developer.apple.com}"

METHOD="${METHOD:-development}"   # development | ad-hoc | app-store-connect
VERSION="${VERSION:-0.1.0}"
BUILD_NUMBER="${BUILD_NUMBER:-1}"
APP_NAME="Frame9"

# The iOS app is a WebView. It must know the server before it is archived.
SERVER_URL="${CAP_SERVER_URL:-${APP_URL:-}}"
[[ -n "$SERVER_URL" ]] || fail "set CAP_SERVER_URL (or APP_URL) to the https address of the Frame9 server"
[[ "$SERVER_URL" == https://* ]] || echo "warn: $SERVER_URL is not https. iOS blocks plain http by default."
export CAP_SERVER_URL="$SERVER_URL"

echo "== 1/5 install web dependencies"
if [[ ! -d node_modules ]]; then npm install --no-audit --no-fund; fi

echo "== 2/5 sync the native project with $SERVER_URL"
npx cap sync ios

echo "== 3/5 install pods"
(cd ios/App && pod install)

echo "== 4/5 archive"
rm -rf build
xcodebuild \
  -workspace ios/App/App.xcworkspace \
  -scheme App \
  -configuration Release \
  -sdk iphoneos \
  -destination "generic/platform=iOS" \
  -archivePath "build/${APP_NAME}.xcarchive" \
  -allowProvisioningUpdates \
  DEVELOPMENT_TEAM="$TEAM_ID" \
  MARKETING_VERSION="$VERSION" \
  CURRENT_PROJECT_VERSION="$BUILD_NUMBER" \
  CODE_SIGN_STYLE=Automatic \
  archive

echo "== 5/5 export the .ipa"
mkdir -p build/export
cat > build/ExportOptions.plist <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>method</key>
  <string>${METHOD}</string>
  <key>teamID</key>
  <string>${TEAM_ID}</string>
  <key>signingStyle</key>
  <string>automatic</string>
  <key>stripSwiftSymbols</key>
  <true/>
  <key>compileBitcode</key>
  <false/>
  <key>destination</key>
  <string>export</string>
</dict>
</plist>
PLIST

xcodebuild \
  -exportArchive \
  -archivePath "build/${APP_NAME}.xcarchive" \
  -exportPath build/export \
  -exportOptionsPlist build/ExportOptions.plist \
  -allowProvisioningUpdates

echo
echo "done. The file is here:"
find build/export -name "*.ipa" -maxdepth 2 -exec ls -lh {} \;
