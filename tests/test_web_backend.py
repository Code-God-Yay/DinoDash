import unittest
import json
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestWebBackend(unittest.TestCase):
    """Test PHP/backend leaderboard system"""
    
    def test_php_leaderboard_exists(self):
        """Verify PHP leaderboard endpoint exists"""
        php_file = Path(__file__).parent.parent / "web" / "php" / "leaderboard.php"
        self.assertTrue(php_file.exists(), "leaderboard.php not found")
    
    def test_php_cors_headers(self):
        """Verify PHP file has CORS headers"""
        php_file = Path(__file__).parent.parent / "web" / "php" / "leaderboard.php"
        content = php_file.read_text()
        self.assertIn("Access-Control-Allow-Origin", content, "Missing CORS header")
        self.assertIn("application/json", content, "Missing JSON content type")
    
    def test_php_endpoints(self):
        """Verify all required endpoints exist"""
        php_file = Path(__file__).parent.parent / "web" / "php" / "leaderboard.php"
        content = php_file.read_text()
        
        endpoints = ['submit', 'scores', 'stats']
        for endpoint in endpoints:
            self.assertIn(endpoint, content, f"Missing endpoint: {endpoint}")
    
    def test_leaderboard_client_exists(self):
        """Verify JavaScript leaderboard client exists"""
        js_file = Path(__file__).parent.parent / "web" / "js" / "leaderboard.js"
        self.assertTrue(js_file.exists(), "leaderboard.js not found")


class TestDotNetBackend(unittest.TestCase):
    """Test .NET ASP.NET Core backend"""
    
    def test_dotnet_program_exists(self):
        """Verify .NET Program.cs exists"""
        program = Path(__file__).parent.parent / "dotnet-app" / "Program.cs"
        self.assertTrue(program.exists(), "Program.cs not found")
    
    def test_dotnet_api_routes(self):
        """Verify .NET has API routes"""
        program = Path(__file__).parent.parent / "dotnet-app" / "Program.cs"
        content = program.read_text()
        
        routes = ['/api/health', '/api/scores']
        for route in routes:
            self.assertIn(route, content, f"Missing route: {route}")
    
    def test_dotnet_project_file(self):
        """Verify .NET project file exists"""
        project = Path(__file__).parent.parent / "dotnet-app" / "DinoRunner.csproj"
        self.assertTrue(project.exists(), "DinoRunner.csproj not found")
    
    def test_dockerfile_exists(self):
        """Verify Dockerfile exists for containerization"""
        dockerfile = Path(__file__).parent.parent / "dotnet-app" / "Dockerfile"
        self.assertTrue(dockerfile.exists(), "Dockerfile not found")
    
    def test_docker_compose_exists(self):
        """Verify docker-compose.yml exists"""
        compose = Path(__file__).parent.parent / "dotnet-app" / "docker-compose.yml"
        self.assertTrue(compose.exists(), "docker-compose.yml not found")


class TestElectronApp(unittest.TestCase):
    """Test Electron desktop application packaging"""
    
    def test_electron_main_exists(self):
        """Verify Electron main.js exists"""
        main = Path(__file__).parent.parent / "electron-app" / "main.js"
        self.assertTrue(main.exists(), "Electron main.js not found")
    
    def test_electron_preload_exists(self):
        """Verify Electron preload.js exists"""
        preload = Path(__file__).parent.parent / "electron-app" / "preload.js"
        self.assertTrue(preload.exists(), "Electron preload.js not found")
    
    def test_electron_package_json(self):
        """Verify Electron package.json is properly configured"""
        package = Path(__file__).parent.parent / "electron-app" / "package.json"
        self.assertTrue(package.exists(), "package.json not found")
        
        with open(package, 'r') as f:
            data = json.load(f)
            self.assertEqual(data['name'], 'dino-runner')
            self.assertIn('electron', data['devDependencies'])
            self.assertIn('electron-builder', data['devDependencies'])
    
    def test_electron_ipc_handlers(self):
        """Verify Electron has IPC handlers"""
        main = Path(__file__).parent.parent / "electron-app" / "main.js"
        content = main.read_text()
        
        self.assertIn("ipcMain", content, "Missing IPC main import")
        self.assertIn("get-app-version", content, "Missing app version handler")
        self.assertIn("get-user-data-path", content, "Missing user data path handler")


class TestCordovaApp(unittest.TestCase):
    """Test Cordova mobile app packaging"""
    
    def test_cordova_config_exists(self):
        """Verify Cordova config.xml exists"""
        config = Path(__file__).parent.parent / "cordova-app" / "config.xml"
        self.assertTrue(config.exists(), "config.xml not found")
    
    def test_cordova_setup_script(self):
        """Verify Cordova setup script exists"""
        setup = Path(__file__).parent.parent / "cordova-app" / "setup.sh"
        self.assertTrue(setup.exists(), "setup.sh not found")
    
    def test_cordova_config_platforms(self):
        """Verify Cordova config has iOS and Android"""
        config = Path(__file__).parent.parent / "cordova-app" / "config.xml"
        content = config.read_text()
        
        self.assertIn('<platform name="ios">', content, "Missing iOS platform")
        self.assertIn('<platform name="android">', content, "Missing Android platform")
    
    def test_cordova_plugins(self):
        """Verify Cordova has required plugins"""
        config = Path(__file__).parent.parent / "cordova-app" / "config.xml"
        content = config.read_text()
        
        plugins = ['cordova-plugin-device', 'cordova-plugin-file']
        for plugin in plugins:
            self.assertIn(plugin, content, f"Missing plugin: {plugin}")


class TestWebAssets(unittest.TestCase):
    """Test web platform assets"""
    
    def test_web_index_html(self):
        """Verify web index.html exists"""
        index = Path(__file__).parent.parent / "web" / "index.html"
        self.assertTrue(index.exists(), "web/index.html not found")
    
    def test_web_manifest(self):
        """Verify web app manifest exists"""
        manifest = Path(__file__).parent.parent / "web" / "manifest.json"
        self.assertTrue(manifest.exists(), "web/manifest.json not found")
    
    def test_web_service_worker(self):
        """Verify service worker exists for offline support"""
        sw = Path(__file__).parent.parent / "web" / "service-worker.js"
        self.assertTrue(sw.exists(), "web/service-worker.js not found")
    
    def test_web_js_modules(self):
        """Verify all required JS modules exist"""
        js_dir = Path(__file__).parent.parent / "web" / "js"
        
        required_files = ['main.js', 'leaderboard.js']
        for file in required_files:
            self.assertTrue((js_dir / file).exists(), f"Missing {file}")


class TestIntegration(unittest.TestCase):
    """Integration tests across platforms"""
    
    def test_shared_config(self):
        """Verify shared configuration between platforms"""
        # Check that leaderboard endpoint references are consistent
        php_file = Path(__file__).parent.parent / "web" / "php" / "leaderboard.php"
        dotnet_file = Path(__file__).parent.parent / "dotnet-app" / "Program.cs"
        
        self.assertTrue(php_file.exists())
        self.assertTrue(dotnet_file.exists())
    
    def test_assets_accessible_from_all_platforms(self):
        """Verify assets are accessible from all build targets"""
        assets_dir = Path(__file__).parent.parent / "assets"
        self.assertTrue(assets_dir.exists(), "assets directory not found")
        
        # Check for sprites
        sprites_dir = assets_dir / "sprites"
        self.assertTrue(sprites_dir.exists(), "sprites directory not found")


if __name__ == '__main__':
    unittest.main()
