#!/usr/bin/env python3
"""
🦖 DINO RUNNER v2.0 - ONE-CLICK LAUNCHER
=========================================
Run this file to start the entire game ecosystem:
- Local web server (http://localhost:8000)
- Desktop game (Pygame)
- Automatic browser opening

Usage: python3 launcher.py
"""

import os
import sys
import webbrowser
import subprocess
import time
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading

class GameLauncher:
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.web_dir = self.base_dir / 'web'
        self.src_dir = self.base_dir / 'src'
        self.port = 8000
        self.host = 'localhost'
    
    def check_dependencies(self):
        """Check if required dependencies are installed"""
        print("🔍 Checking dependencies...")
        missing = []
        
        try:
            import pygame
            print("✅ pygame installed")
        except ImportError:
            missing.append('pygame')
        
        print("✅ All required packages available\n")
        
        if missing:
            print(f"❌ Missing packages: {', '.join(missing)}")
            print(f"   Install with: pip install -r requirements.txt")
            return False
        
        return True
    
    def start_web_server(self):
        """Start local web server for web interface"""
        print(f"🌐 Starting web server on http://{self.host}:{self.port}")
        
        os.chdir(self.web_dir)
        
        class MyHTTPRequestHandler(SimpleHTTPRequestHandler):
            def end_headers(self):
                # Add CORS headers
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
                self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
                super().end_headers()
            
            def log_message(self, format, *args):
                print(f"📡 {format % args}")
        
        server = HTTPServer((self.host, self.port), MyHTTPRequestHandler)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        
        print(f"✅ Web server running (press Ctrl+C to stop)\n")
        
        return server
    
    def open_browser(self):
        """Open game in default browser after server starts"""
        time.sleep(2)  # Wait for server to start
        url = f'http://{self.host}:{self.port}/index.html'
        print(f"\n🎮 Opening browser: {url}\n")
        webbrowser.open(url)
    
    def show_menu(self):
        """Show launcher menu"""
        print("=" * 60)
        print("🦖 DINO RUNNER v2.0 - LAUNCHER")
        print("=" * 60)
        print("\nChoose how to play:\n")
        print("1️⃣  WEB VERSION (Recommended)")
        print("   - Play in browser at http://localhost:8000")
        print("   - No installation needed")
        print("   - Responsive design for all devices\n")
        
        print("2️⃣  DESKTOP VERSION (Python/Pygame)")
        print("   - Native Pygame application")
        print("   - Better performance")
        print("   - Offline support\n")
        
        print("3️⃣  BOTH (Start web + open browser)")
        print("   - Run web server + desktop game")
        print("   - Best of both worlds\n")
        
        print("=" * 60)
    
    def run_web_only(self):
        """Run web version only"""
        print("\n🌐 Starting Web Version\n")
        server = self.start_web_server()
        
        # Open browser in background thread
        browser_thread = threading.Thread(target=self.open_browser, daemon=True)
        browser_thread.start()
        
        try:
            print("🎮 Web game is running!")
            print(f"📍 URL: http://{self.host}:{self.port}")
            print("\n💡 Open this URL in your browser to play")
            print("⚠️  Press Ctrl+C to stop the server\n")
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n🛑 Server stopped")
            sys.exit(0)
    
    def run_desktop_only(self):
        """Run desktop game only"""
        print("\n🖥️  Starting Desktop Version\n")
        
        sys.path.insert(0, str(self.src_dir.parent))
        
        try:
            from src import GameManager, WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_CAPTION, TARGET_FPS
            import pygame
            
            pygame.init()
            pygame.mixer.init()
            
            screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
            pygame.display.set_caption(WINDOW_CAPTION)
            
            game_manager = GameManager(WINDOW_WIDTH, WINDOW_HEIGHT)
            
            running = True
            clock = pygame.time.Clock()
            
            print("🎮 Game started! Press ESC to quit.\n")
            
            while running:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            running = False
                
                keys = pygame.key.get_pressed()
                mouse_pos = pygame.mouse.get_pos()
                mouse_pressed = pygame.mouse.get_pressed()[0]
                
                dt = clock.get_time() / 1000.0
                game_manager.update(dt, keys, mouse_pos, mouse_pressed)
                
                game_manager.draw(screen)
                pygame.display.flip()
                clock.tick(TARGET_FPS)
            
            game_manager.save_high_score()
            pygame.quit()
            print("\n🛑 Game closed")
            
        except Exception as e:
            print(f"❌ Error starting desktop game: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    
    def run_both(self):
        """Run both web and desktop versions"""
        print("\n🚀 Starting Both Versions\n")
        
        # Start web server in background
        server = self.start_web_server()
        
        # Open browser
        browser_thread = threading.Thread(target=self.open_browser, daemon=True)
        browser_thread.start()
        
        print("\n💡 Web version running at http://localhost:8000")
        print("🎮 Starting desktop game in 3 seconds...\n")
        time.sleep(3)
        
        # Run desktop game
        self.run_desktop_only()
    
    def run(self):
        """Main launcher flow"""
        if not self.check_dependencies():
            sys.exit(1)
        
        self.show_menu()
        
        choice = input("Enter your choice (1-3): ").strip()
        
        if choice == '1':
            self.run_web_only()
        elif choice == '2':
            self.run_desktop_only()
        elif choice == '3':
            self.run_both()
        else:
            print("❌ Invalid choice. Please enter 1, 2, or 3.")
            sys.exit(1)

def main():
    """Entry point"""
    try:
        launcher = GameLauncher()
        launcher.run()
    except KeyboardInterrupt:
        print("\n\n🛑 Launcher stopped")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
