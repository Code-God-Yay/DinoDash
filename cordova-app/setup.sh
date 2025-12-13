#!/bin/bash
#
# Cordova Project Setup & Build Script
# Initializes Cordova project and builds for iOS/Android
#

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$SCRIPT_DIR"

echo "🦖 Dino Runner - Cordova Setup"
echo "=============================="

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found. Please install Node.js first."
    exit 1
fi

# Check Cordova
if ! command -v cordova &> /dev/null; then
    echo "📦 Installing Cordova CLI..."
    npm install -g cordova
fi

# Initialize Cordova if not already done
if [ ! -f "$PROJECT_DIR/package.json" ]; then
    echo "🚀 Initializing Cordova project..."
    cd "$PROJECT_DIR"
    cordova create . com.dinorunner.app "Dino Runner"
fi

# Install dependencies
echo "📥 Installing dependencies..."
cd "$PROJECT_DIR"
npm install

# Add platforms
echo "🔧 Adding platforms..."
cordova platform add ios android --save

# Copy web assets
echo "📂 Copying web assets..."
cp -r ../web/index.html www/ 2>/dev/null || true
cp -r ../web/js www/ 2>/dev/null || true
cp -r ../assets www/ 2>/dev/null || true

# Build commands info
echo ""
echo "✅ Setup complete!"
echo ""
echo "Build commands:"
echo "  iOS:     cordova build ios"
echo "  Android: cordova build android"
echo "  Both:    cordova build"
echo ""
echo "Run on emulator:"
echo "  iOS:     cordova run ios"
echo "  Android: cordova run android"
