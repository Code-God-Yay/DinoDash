#!/usr/bin/env python3
"""
Dino Runner v2.0 - Comprehensive Testing & Debugging Suite
Tests: Web functionality, Desktop game, Deployment, Performance, SEO
"""

import os
import sys
import json
import urllib.request
import urllib.error
import subprocess
from pathlib import Path
from datetime import datetime

class DinoTester:
    def __init__(self):
        self.results = []
        self.passed = 0
        self.failed = 0
        self.start_time = datetime.now()
        self.project_root = Path(__file__).parent
        
    def print_header(self, title):
        """Print test section header"""
        print(f"\n{'='*70}")
        print(f"🧪 {title}")
        print(f"{'='*70}\n")
    
    def test(self, name, condition, expected=True):
        """Log test result"""
        status = "✅ PASS" if condition == expected else "❌ FAIL"
        self.results.append((name, condition == expected))
        if condition == expected:
            self.passed += 1
        else:
            self.failed += 1
        print(f"{status} | {name}")
    
    # ============================================================================
    # FILE STRUCTURE TESTS
    # ============================================================================
    
    def test_file_structure(self):
        """Test that all required files exist"""
        self.print_header("FILE STRUCTURE TESTS")
        
        required_files = [
            "launcher.py",
            "main.py",
            "requirements.txt",
            "config.json",
            ".gitignore",
            "netlify.toml",
            "vercel.json",
            "DEPLOYMENT_GUIDE.md",
            "QUICK_DEPLOY.md",
            "web/index.html",
            "web/manifest.json",
            "web/robots.txt",
            "web/sitemap.xml",
            "web/service-worker.js",
            "web/js/main.js",
            "web/js/leaderboard.js",
            "web/js/asset-manager.js",
            ".github/workflows/deploy.yml",
        ]
        
        for file in required_files:
            path = self.project_root / file
            self.test(f"File exists: {file}", path.exists())
    
    # ============================================================================
    # CODE SYNTAX TESTS
    # ============================================================================
    
    def test_python_syntax(self):
        """Test Python files for syntax errors"""
        self.print_header("PYTHON SYNTAX TESTS")
        
        python_files = list(self.project_root.glob("**/*.py"))
        for py_file in python_files:
            if ".git" in str(py_file):
                continue
            try:
                with open(py_file, 'r') as f:
                    compile(f.read(), str(py_file), 'exec')
                self.test(f"Syntax: {py_file.name}", True)
            except SyntaxError as e:
                self.test(f"Syntax: {py_file.name}", False)
                print(f"         Error: {e}")
    
    def test_html_structure(self):
        """Test HTML files for basic structure"""
        self.print_header("HTML STRUCTURE TESTS")
        
        html_file = self.project_root / "web" / "index.html"
        if not html_file.exists():
            print("❌ index.html not found")
            return
        
        with open(html_file, 'r') as f:
            content = f.read()
        
        # Check essential HTML elements
        tests = [
            ("<!DOCTYPE html>", "DOCTYPE declaration"),
            ("<html", "HTML tag"),
            ("<head>", "HEAD tag"),
            ("<body>", "BODY tag"),
            ("</html>", "Closing HTML tag"),
            ('<meta charset="utf-8">', "Character encoding"),
            ('<meta name="viewport"', "Viewport meta tag"),
        ]
        
        for pattern, description in tests:
            self.test(f"HTML: {description}", pattern in content)
    
    def test_json_files(self):
        """Test JSON files for valid syntax"""
        self.print_header("JSON SYNTAX TESTS")
        
        json_files = [
            "config.json",
            "web/manifest.json",
            "vercel.json",
        ]
        
        for json_file in json_files:
            path = self.project_root / json_file
            if not path.exists():
                print(f"⚠️  Skipped: {json_file} (not found)")
                continue
            
            try:
                with open(path, 'r') as f:
                    json.load(f)
                self.test(f"JSON valid: {json_file}", True)
            except json.JSONDecodeError as e:
                self.test(f"JSON valid: {json_file}", False)
                print(f"         Error: {e}")
    
    # ============================================================================
    # WEB CONTENT TESTS
    # ============================================================================
    
    def test_web_content(self):
        """Test web content for SEO and features"""
        self.print_header("WEB CONTENT TESTS")
        
        index_html = self.project_root / "web" / "index.html"
        if not index_html.exists():
            print("❌ index.html not found")
            return
        
        with open(index_html, 'r') as f:
            content = f.read()
        
        # SEO checks
        seo_checks = [
            ('<meta name="description"', "Meta description"),
            ('<meta name="keywords"', "Meta keywords"),
            ('<meta property="og:title"', "Open Graph title"),
            ('<meta property="og:image"', "Open Graph image"),
            ('<meta name="twitter:card"', "Twitter Card"),
            ('<script type="application/ld+json"', "Structured Data"),
            ('<link rel="manifest"', "PWA Manifest link"),
            ('<link rel="canonical"', "Canonical URL"),
        ]
        
        for pattern, description in seo_checks:
            self.test(f"SEO: {description}", pattern in content)
        
        # Feature checks
        feature_checks = [
            ("game", "Game reference"),
            ("leaderboard", "Leaderboard reference"),
            ("assets", "Asset manager reference"),
            ("Easy", "Easy mode"),
            ("Normal", "Normal mode"),
            ("Hard", "Hard mode"),
            ("Expert", "Expert mode"),
            ("Endless", "Endless mode"),
        ]
        
        for keyword, description in feature_checks:
            self.test(f"Feature: {description}", keyword.lower() in content.lower())
    
    def test_sitemap(self):
        """Test sitemap.xml for valid XML"""
        self.print_header("SITEMAP TESTS")
        
        sitemap = self.project_root / "web" / "sitemap.xml"
        if not sitemap.exists():
            self.test("Sitemap exists", False)
            return
        
        with open(sitemap, 'r') as f:
            content = f.read()
        
        # Check XML structure
        checks = [
            ('<?xml', "XML declaration"),
            ('<urlset', "URL set tag"),
            ('<url>', "URL entry"),
            ('<loc>', "Location tag"),
            ('</urlset>', "Closing URL set"),
        ]
        
        for pattern, description in checks:
            self.test(f"Sitemap: {description}", pattern in content)
    
    def test_robots_txt(self):
        """Test robots.txt for valid format"""
        self.print_header("ROBOTS.TXT TESTS")
        
        robots = self.project_root / "web" / "robots.txt"
        if not robots.exists():
            self.test("robots.txt exists", False)
            return
        
        with open(robots, 'r') as f:
            content = f.read()
        
        checks = [
            ("User-agent:", "User-agent directive"),
            ("Disallow:", "Disallow directive"),
            ("Sitemap:", "Sitemap reference"),
            ("Allow:", "Allow directive"),
        ]
        
        for pattern, description in checks:
            self.test(f"Robots: {description}", pattern in content)
    
    # ============================================================================
    # DEPLOYMENT CONFIGURATION TESTS
    # ============================================================================
    
    def test_deployment_configs(self):
        """Test deployment configuration files"""
        self.print_header("DEPLOYMENT CONFIGURATION TESTS")
        
        # Netlify config
        netlify = self.project_root / "netlify.toml"
        if netlify.exists():
            with open(netlify, 'r') as f:
                content = f.read()
            self.test("Netlify: [build] section", "[build]" in content)
            self.test("Netlify: publish directory", "publish" in content or "dist" in content)
            self.test("Netlify: redirect rules", "[[redirects]]" in content)
        
        # Vercel config
        vercel = self.project_root / "vercel.json"
        if vercel.exists():
            with open(vercel, 'r') as f:
                content = f.read()
            self.test("Vercel: routes configured", '"routes"' in content)
            self.test("Vercel: headers configured", '"headers"' in content)
        
        # GitHub Actions
        github_actions = self.project_root / ".github" / "workflows" / "deploy.yml"
        if github_actions.exists():
            with open(github_actions, 'r') as f:
                content = f.read()
            self.test("CI/CD: on push trigger", "on:" in content and "push:" in content)
            self.test("CI/CD: Netlify deploy", "netlify" in content.lower())
            self.test("CI/CD: Vercel deploy", "vercel" in content.lower())
        
        # Git ignore
        gitignore = self.project_root / ".gitignore"
        if gitignore.exists():
            with open(gitignore, 'r') as f:
                content = f.read()
            self.test("Gitignore: __pycache__", "__pycache__" in content)
            self.test("Gitignore: node_modules", "node_modules" in content)
            self.test("Gitignore: .env files", ".env" in content)
    
    # ============================================================================
    # SERVICE WORKER TESTS
    # ============================================================================
    
    def test_service_worker(self):
        """Test service worker for PWA support"""
        self.print_header("SERVICE WORKER TESTS")
        
        sw = self.project_root / "web" / "service-worker.js"
        if not sw.exists():
            self.test("Service worker exists", False)
            return
        
        with open(sw, 'r') as f:
            content = f.read()
        
        checks = [
            ("addEventListener('install'", "Install event handler"),
            ("addEventListener('activate'", "Activate event handler"),
            ("addEventListener('fetch'", "Fetch event handler"),
            ("caches.open", "Cache API usage"),
            ("skipWaiting", "Skip waiting support"),
        ]
        
        for pattern, description in checks:
            self.test(f"Service Worker: {description}", pattern in content)
    
    # ============================================================================
    # LAUNCHER TESTS
    # ============================================================================
    
    def test_launcher(self):
        """Test launcher.py functionality"""
        self.print_header("LAUNCHER TESTS")
        
        launcher = self.project_root / "launcher.py"
        if not launcher.exists():
            self.test("Launcher exists", False)
            return
        
        with open(launcher, 'r') as f:
            content = f.read()
        
        checks = [
            ("check_dependencies", "Dependency checker"),
            ("start_web_server", "Web server method"),
            ("open_browser", "Browser opener"),
            ("show_menu", "Menu system"),
            ("run_web_only", "Web-only mode"),
            ("run_desktop_only", "Desktop-only mode"),
            ("run_both", "Both modes"),
        ]
        
        for pattern, description in checks:
            self.test(f"Launcher: {description}", pattern in content)
    
    # ============================================================================
    # DEPENDENCIES TESTS
    # ============================================================================
    
    def test_dependencies(self):
        """Test required dependencies"""
        self.print_header("DEPENDENCIES TESTS")
        
        requirements = self.project_root / "requirements.txt"
        if not requirements.exists():
            self.test("requirements.txt exists", False)
            return
        
        with open(requirements, 'r') as f:
            content = f.read()
        
        deps = [
            ("pygame", "Pygame for desktop game"),
            ("requests", "HTTP requests library"),
            ("python-dotenv", "Environment variable management"),
        ]
        
        for package, description in deps:
            self.test(f"Dependency: {description}", package in content.lower())
    
    # ============================================================================
    # DESKTOP GAME TESTS
    # ============================================================================
    
    def test_game_files(self):
        """Test game source files"""
        self.print_header("GAME SOURCE FILES TESTS")
        
        game_modules = [
            "src/game_manager.py",
            "src/asset_manager.py",
            "src/ui_manager.py",
            "src/constants.py",
            "src/config.py",
            "src/tutorial.py",
        ]
        
        for module in game_modules:
            path = self.project_root / module
            self.test(f"Module exists: {module}", path.exists())
    
    # ============================================================================
    # PERFORMANCE TESTS
    # ============================================================================
    
    def test_performance(self):
        """Test performance optimization"""
        self.print_header("PERFORMANCE TESTS")
        
        index_html = self.project_root / "web" / "index.html"
        if index_html.exists():
            size = index_html.stat().st_size
            # Should be under 500KB
            self.test("HTML size optimized", size < 500000)
        
        manifest = self.project_root / "web" / "manifest.json"
        if manifest.exists():
            size = manifest.stat().st_size
            # Should be under 10KB
            self.test("Manifest size optimized", size < 10000)
    
    # ============================================================================
    # REPORT GENERATION
    # ============================================================================
    
    def generate_report(self):
        """Generate test report"""
        total = self.passed + self.failed
        percentage = (self.passed / total * 100) if total > 0 else 0
        
        print(f"\n{'='*70}")
        print("📊 TEST SUMMARY")
        print(f"{'='*70}\n")
        
        print(f"✅ Passed: {self.passed}")
        print(f"❌ Failed: {self.failed}")
        print(f"📈 Total:  {total}")
        print(f"📊 Score:  {percentage:.1f}%")
        
        elapsed = datetime.now() - self.start_time
        print(f"⏱️  Time:   {elapsed.total_seconds():.2f}s")
        
        # Status
        if self.failed == 0:
            print("\n🎉 ALL TESTS PASSED! ✨")
            return True
        else:
            print(f"\n⚠️  {self.failed} test(s) failed. Review above for details.")
            return False
    
    def run_all_tests(self):
        """Run complete test suite"""
        print("\n" + "🚀 DINO RUNNER v2.0 - COMPREHENSIVE TEST SUITE".center(70))
        print("Started at:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        # Run all test categories
        self.test_file_structure()
        self.test_python_syntax()
        self.test_html_structure()
        self.test_json_files()
        self.test_web_content()
        self.test_sitemap()
        self.test_robots_txt()
        self.test_deployment_configs()
        self.test_service_worker()
        self.test_launcher()
        self.test_dependencies()
        self.test_game_files()
        self.test_performance()
        
        # Generate report
        success = self.generate_report()
        
        # Save report to file
        self.save_report()
        
        return success
    
    def save_report(self):
        """Save test report to file"""
        report_file = self.project_root / "TEST_REPORT.md"
        
        with open(report_file, 'w') as f:
            f.write("# 🧪 Test Report - Dino Runner v2.0\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**Results:** {self.passed} passed, {self.failed} failed\n\n")
            
            if self.failed == 0:
                f.write("✅ All tests passed!\n")
            else:
                f.write("❌ Some tests failed. Details:\n\n")
                for name, passed in self.results:
                    status = "✅" if passed else "❌"
                    f.write(f"{status} {name}\n")
        
        print(f"\n📄 Report saved to: TEST_REPORT.md")

def main():
    try:
        tester = DinoTester()
        success = tester.run_all_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
