# 🦖 Dino Runner v2.0 - Multi-Platform Deployment Guide

## Overview

Dino Runner is available on **5 platforms**:
1. **Desktop (Python)** - Native Pygame application
2. **Web (Browser)** - HTML5/Canvas or Phaser
3. **Desktop (Electron)** - Cross-platform Electron wrapper
4. **Mobile (Cordova)** - iOS/Android native apps
5. **Cloud (.NET)** - ASP.NET Core hosted backend

---

## Platform 1: Desktop (Python) - Recommended for Development

### Quick Start

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Run the game
python3 main.py

# Run with debug console
python3 main.py --debug
```

### Features
- Full Pygame implementation
- Multiple texture packs
- Debug console with FPS tracking
- Local leaderboard
- Cross-platform (Windows, macOS, Linux)

### Testing

```bash
# Run unit tests
python3 -m pytest -v

# Run with coverage
python3 -m pytest --cov=src tests/

# Run specific test
python3 -m pytest tests/test_game_manager.py -v
```

### Deployment

```bash
# Build executable with PyInstaller
pip install pyinstaller
pyinstaller --onefile --windowed --add-data="assets:assets" main.py
```

---

## Platform 2: Web Browser

### Local Development

```bash
# Start local web server
cd web
python3 -m http.server 8000

# Visit http://localhost:8000/index.html
```

### Features
- No installation required
- Responsive design
- Local storage for scores
- REST API leaderboard integration

### REST API Endpoints

#### Submit Score
```bash
curl -X POST http://localhost/web/php/leaderboard.php?action=submit \
  -H "Content-Type: application/json" \
  -d '{
    "playerName": "Player Name",
    "score": 1500,
    "difficulty": "hard",
    "gameMode": "classic"
  }'
```

Response:
```json
{
  "success": true,
  "rank": 5,
  "message": "Score submitted successfully"
}
```

#### Get Top Scores
```bash
curl http://localhost/web/php/leaderboard.php?action=scores&limit=10&difficulty=hard
```

Response:
```json
{
  "scores": [
    {
      "playerName": "Champion",
      "score": 5000,
      "difficulty": "hard",
      "timestamp": "2025-01-10T12:00:00Z"
    }
  ],
  "total": 42,
  "lastUpdated": "2025-01-10T12:00:00Z"
}
```

#### Get Player Stats
```bash
curl http://localhost/web/php/leaderboard.php?action=stats&name=PlayerName
```

Response:
```json
{
  "playerName": "PlayerName",
  "totalGames": 25,
  "bestScore": 3500,
  "averageScore": 2100.5,
  "worstScore": 800,
  "rank": 10,
  "recentScores": [...]
}
```

### Deployment Options

#### Option A: Netlify (Easiest)

```bash
# Install Netlify CLI
npm install -g netlify-cli

# Deploy
netlify deploy --prod --dir=web
```

#### Option B: GitHub Pages

```bash
# Deploy web/ folder to gh-pages branch
git subtree push --prefix web origin gh-pages
```

#### Option C: Tiiny.host

```bash
python3 tiiny_deploy.py
# Follow prompts to upload
```

#### Option D: Traditional Web Host

1. Upload `web/` directory to your web host
2. Ensure `web/php/` directory has write permissions for `leaderboard.json`
3. Access via `https://yourdomain.com/`

---

## Platform 3: Desktop (Electron)

### Development

```bash
cd electron-app

# Install dependencies
npm install

# Run in development mode
npm start

# Watch mode with dev tools
npm run dev
```

### Build

```bash
# Build for current platform
npm run build

# Build for all platforms
npm run build-app
```

### Output
- **Windows**: `dist/Dino Runner Setup X.X.X.exe`
- **macOS**: `dist/Dino Runner-X.X.X.dmg`
- **Linux**: `dist/Dino Runner-X.X.X.AppImage`

### Distribution

```bash
# Publish to GitHub releases
npm run build-app-publish
```

---

## Platform 4: Mobile (Cordova)

### Setup

```bash
cd cordova-app

# Run setup script
bash setup.sh

# Or manual setup:
cordova create . com.dinorunner.app "Dino Runner"
cordova platform add ios android
```

### Build

```bash
# Build for iOS
cordova build ios

# Build for Android
cordova build android

# Build both
cordova build
```

### Run on Emulator

```bash
# iOS
cordova run ios

# Android
cordova run android
```

### Deploy to App Stores

#### iOS App Store
```bash
# Build for distribution
cordova build ios --release

# Use Xcode to sign and submit
open platforms/ios/Dino\ Runner.xcworkspace
```

#### Google Play Store
```bash
# Build signed APK
cordova build android --release

# Sign APK
jarsigner -verbose -sigalg SHA1withRSA -digestalg SHA1 \
  -keystore my-release-key.keystore \
  platforms/android/build/outputs/apk/android-release-unsigned.apk \
  alias_name
```

---

## Platform 5: Cloud (.NET Backend)

### Local Development

```bash
cd dotnet-app

# Build and run
dotnet run

# With watch mode
dotnet watch run
```

### Docker Deployment

```bash
# Build Docker image
docker build -t dino-runner .

# Run container
docker run -p 5000:5000 dino-runner

# With docker-compose
docker-compose up -d

# Stop containers
docker-compose down
```

### Cloud Hosting

#### Azure App Service
```bash
# Create resource group
az group create -n dino-rg -l eastus

# Create App Service plan
az appservice plan create -n dino-plan -g dino-rg --sku B1

# Create web app
az webapp create -n dino-app -g dino-rg -p dino-plan

# Deploy
dotnet publish -c Release -o ./publish
cd publish && zip -r ../app.zip . && cd ..
az webapp deployment source config-zip -g dino-rg -n dino-app --src app.zip
```

#### AWS EC2
```bash
# SSH into instance
ssh -i key.pem ec2-user@your-instance

# Install .NET
sudo yum update -y
sudo yum install dotnet-runtime-8.0 -y

# Upload and run
scp -i key.pem -r dotnet-app ec2-user@your-instance:~
ssh -i key.pem ec2-user@your-instance "cd dotnet-app && dotnet DinoRunner.dll"
```

#### DigitalOcean App Platform
```bash
# Create app.yaml
cat > app.yaml << EOF
name: dino-runner
services:
- name: api
  github:
    repo: your-username/Dino_Game
    branch: main
  build_command: dotnet publish -c Release
  run_command: dotnet DinoRunner.dll
  http_port: 5000
EOF

# Deploy
doctl apps create --spec app.yaml
```

---

## Testing All Platforms

### Automated Test Suite

```bash
# Run all tests
python3 -m pytest -v

# Test categories:
# - test_basic_imports.py     : Module imports
# - test_asset_manager.py     : Asset handling
# - test_game_manager.py      : Game logic
# - test_debug_console.py     : Debug tools
# - test_web_backend.py       : Web/backend files
```

### Manual Testing Checklist

- [ ] **Desktop (Python)**: Game starts, plays, submits score
- [ ] **Web**: Loads in browser, keyboard controls work, leaderboard submits
- [ ] **Electron**: App launches, game playable, menu works
- [ ] **Cordova**: App installs on device, gameplay functional
- [ ] **Backend**: `/api/health` responds, leaderboard accepts POST requests

---

## Configuration Files

### `config.json` - Game Settings
```json
{
  "game": {
    "width": 800,
    "height": 600,
    "fps": 60,
    "difficulties": ["easy", "normal", "hard", "extreme"]
  },
  "leaderboard": {
    "endpoint": "/web/php/leaderboard.php",
    "maxScores": 100
  }
}
```

### `dotnet-app/appsettings.json` - Backend Config
```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Information"
    }
  },
  "Kestrel": {
    "Endpoints": {
      "Http": {
        "Url": "http://+:5000"
      }
    }
  }
}
```

---

## Troubleshooting

### Python Version Issues
```bash
# Ensure Python 3.10+
python3 --version

# Create venv if needed
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Missing Dependencies
```bash
# For web development
npm install

# For .NET
dotnet restore

# For Cordova
npm install -g cordova
```

### Port Already in Use
```bash
# Change port for web server
python3 -m http.server 8080

# Change .NET port in docker-compose.yml
# Change port mapping: "5001:5000"
```

### Mobile Build Issues
```bash
# Check Java installation (for Android)
java -version

# Check iOS requirements
xcode-select --install

# Clean Cordova build
cordova clean
cordova build ios
```

---

## Performance Optimization

### Web
- Minify JS/CSS: `npm run build`
- Enable service worker for offline play
- Use CDN for large assets
- Cache busting: Add version hash to URLs

### Desktop
- PyInstaller UPX compression: `--upx-dir=/path/to/upx`
- Bundle dependencies: `--hidden-import=pygame`

### Mobile
- Reduce image resolution for lower-end devices
- Lazy-load assets
- Use hardware acceleration for rendering

### Backend
- Enable gzip compression
- Implement caching headers
- Use database (PostgreSQL/MongoDB) instead of JSON files for production

---

## Security Considerations

1. **Leaderboard**
   - Validate score ranges on backend
   - Rate limit submissions (max 10/minute per IP)
   - Use HTTPS for all API calls
   - Hash player IPs for privacy

2. **Web**
   - CSP headers to prevent XSS
   - CORS validation
   - Input sanitization

3. **Desktop**
   - Code signing for executables
   - Update checking mechanism

4. **Mobile**
   - Certificate pinning
   - Secure local storage

---

## CI/CD Pipeline (GitHub Actions)

```yaml
name: Build & Test

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: 3.11
      - run: pip install -r requirements.txt
      - run: python3 -m pytest
      
  build-electron:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-node@v2
      - run: cd electron-app && npm install && npm run build
```

---

## Support & Resources

- 📖 [README](../README.md)
- 🐛 [Debug Guide](../DEBUG_GUIDE.md)
- 📱 [Web Version](../web/index.html)
- 🔗 [GitHub Repository](https://github.com/anaypatro/Dino_Game)

---

**Dino Runner v2.0** © 2025 | Multi-platform Dinosaur Runner Game
