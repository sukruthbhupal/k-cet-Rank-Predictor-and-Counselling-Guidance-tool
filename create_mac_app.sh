#!/bin/bash

# KCET Rank Predictor - Mac One-Click Launcher
# This creates a .app file that users can double-click on Mac

# Get the project directory
PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Create the app bundle structure
APP_DIR="$PROJECT_DIR/KCET_Rank_Predictor.app"
CONTENTS_DIR="$APP_DIR/Contents"
MACOS_DIR="$CONTENTS_DIR/MacOS"
RESOURCES_DIR="$CONTENTS_DIR/Resources"

echo "Creating Mac App Bundle..."

# Create directories
mkdir -p "$MACOS_DIR"
mkdir -p "$RESOURCES_DIR"

# Create the launcher script
cat > "$MACOS_DIR/launcher" << 'EOF'
#!/bin/bash

PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )/../../.." && pwd )"
cd "$PROJECT_DIR"

# Start the application
bash START_APP.sh &

# Open browser after a delay
sleep 5
open "http://localhost:5500/index_enhanced.html" 2>/dev/null || \
  python3 -m webbrowser "http://localhost:5500/index_enhanced.html"

# Keep the script running
wait
EOF

chmod +x "$MACOS_DIR/launcher"

# Create PkgInfo
echo "APPL????" > "$CONTENTS_DIR/PkgInfo"

# Create Info.plist
cat > "$CONTENTS_DIR/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>en</string>
    <key>CFBundleExecutable</key>
    <string>launcher</string>
    <key>CFBundleIdentifier</key>
    <string>com.kcet.rankpredictor</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>KCET Rank Predictor</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>2.0</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
    <key>LSRequiresIPhoneOS</key>
    <false/>
    <key>NSHumanReadableCopyright</key>
    <string>Copyright 2025. All rights reserved.</string>
</dict>
</plist>
EOF

echo "✅ Mac App created: KCET_Rank_Predictor.app"
echo ""
echo "You can now double-click the app to start the KCET Rank Predictor!"
echo ""
echo "The app will:"
echo "  1. Start the backend server"
echo "  2. Start the frontend server"
echo "  3. Automatically open your browser"
echo ""
