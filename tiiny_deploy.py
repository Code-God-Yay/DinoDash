#!/usr/bin/env python3
"""
Tiiny.host Upload Script - Deploy web folder to Tiiny.host instantly
Usage: python3 tiiny_deploy.py
"""

import os
import sys
import zipfile
try:
    import requests
except ImportError:
    requests = None
import json
from pathlib import Path
from datetime import datetime

# Configuration
WEB_FOLDER = "./web"
TIINY_UPLOAD_URL = "https://tiiny.host/"
UPLOAD_ENDPOINT = "https://tiiny.host/upload"

class TiinyDeployer:
    def __init__(self):
        self.web_path = Path(WEB_FOLDER)
        self.zip_file = f"dino_runner_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        self.upload_url = None
        
    def check_web_folder(self):
        """Verify web folder exists"""
        if not self.web_path.exists():
            print(f"❌ ERROR: '{WEB_FOLDER}' folder not found!")
            print(f"   Please run this script from the project root directory")
            sys.exit(1)
        
        index_html = self.web_path / "index.html"
        if not index_html.exists():
            print(f"❌ ERROR: index.html not found in {WEB_FOLDER}/")
            sys.exit(1)
        
        print(f"✅ Web folder found: {self.web_path}")
        return True
    
    def create_zip(self):
        """Create ZIP file of web folder"""
        print(f"\n📦 Creating ZIP file: {self.zip_file}")
        
        try:
            with zipfile.ZipFile(self.zip_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(self.web_path):
                    # Skip node_modules and other unnecessary directories
                    dirs[:] = [d for d in dirs if d not in ['node_modules', '.git', '__pycache__']]
                    
                    for file in files:
                        file_path = Path(root) / file
                        arcname = file_path.relative_to(self.web_path.parent)
                        zipf.write(file_path, arcname)
                        print(f"   Added: {arcname}")
            
            zip_size = os.path.getsize(self.zip_file)
            print(f"✅ ZIP created: {self.zip_file} ({zip_size / 1024:.2f} KB)")
            return True
        except Exception as e:
            print(f"❌ ERROR creating ZIP: {e}")
            return False
    
    def upload_to_tiiny(self):
        """Upload ZIP to Tiiny.host"""
        print(f"\n🚀 Uploading to Tiiny.host...")
        
        try:
            with open(self.zip_file, 'rb') as f:
                files = {'file': f}
                print(f"   Sending {self.zip_file}...")
                
                # Try multiple approaches
                response = self._try_upload(files)
                
                if response and response.status_code == 200:
                    print(f"✅ Upload successful!")
                    self._handle_response(response)
                    return True
                else:
                    print(f"❌ Upload failed: Status {response.status_code if response else 'No response'}")
                    if response:
                        print(f"   Response: {response.text[:200]}")
                    return False
                    
        except Exception as e:
            print(f"❌ ERROR uploading: {e}")
            print(f"\n   Alternative: Upload manually at https://tiiny.host/")
            return False
    
    def _try_upload(self, files):
        """Try different upload methods"""
        headers = {
            'User-Agent': 'Dino-Runner-Deployer/1.0'
        }
        
        # Method 1: Direct POST
        if requests is None:
            print("   requests library not available; cannot perform automated upload")
            return None

        try:
            response = requests.post(
                UPLOAD_ENDPOINT,
                files=files,
                headers=headers,
                timeout=30
            )
            return response
        except Exception as e:
            print(f"   Method 1 failed: {e}")
        
        # Method 2: With additional headers
        try:
            response = requests.post(
                UPLOAD_ENDPOINT,
                files=files,
                headers={**headers, 'Accept': 'application/json'},
                timeout=30
            )
            return response
        except Exception as e:
            print(f"   Method 2 failed: {e}")
        
        return None
    
    def _handle_response(self, response):
        """Handle upload response"""
        try:
            data = response.json()
            if 'url' in data:
                self.upload_url = data['url']
                print(f"\n🎉 Your site is live at: {self.upload_url}")
                return True
        except:
            pass
        
        # Try parsing from HTML response
        if 'tiiny.host' in response.text:
            import re
            match = re.search(r'(https://[a-zA-Z0-9]+\.tiiny\.host)', response.text)
            if match:
                self.upload_url = match.group(1)
                print(f"\n🎉 Your site is live at: {self.upload_url}")
                return True
        
        return False
    
    def show_instructions(self):
        """Show manual upload instructions"""
        print(f"\n" + "="*60)
        print("📋 MANUAL UPLOAD INSTRUCTIONS")
        print("="*60)
        print(f"\n1. Go to: https://tiiny.host/")
        print(f"2. Drag and drop your 'web' folder (or the ZIP file below)")
        print(f"3. Wait for upload to complete")
        print(f"4. Share your unique link!")
        print(f"\n📁 Folder to upload: {self.web_path}")
        print(f"📦 ZIP file created: {self.zip_file}")
        print(f"\nℹ️  Try uploading the ZIP file: {self.zip_file}")
        print(f"    (Current directory: {os.getcwd()})")
        print("="*60)
    
    def cleanup(self):
        """Optional: Remove ZIP file"""
        if self.upload_url:
            response = input(f"\n🗑️  Delete ZIP file '{self.zip_file}' after upload? (y/n): ").strip().lower()
            if response == 'y':
                try:
                    os.remove(self.zip_file)
                    print(f"✅ Deleted: {self.zip_file}")
                except Exception as e:
                    print(f"❌ Could not delete: {e}")
    
    def deploy(self):
        """Execute full deployment"""
        print("🦖 DINO RUNNER - TIINY.HOST DEPLOYER")
        print("="*60)
        
        # Step 1: Verify web folder
        if not self.check_web_folder():
            return False
        
        # Step 2: Create ZIP
        if not self.create_zip():
            return False
        
        # Step 3: Upload
        if self.upload_to_tiiny():
            self.cleanup()
            return True
        else:
            # Show manual instructions if automated upload fails
            self.show_instructions()
            print(f"\n✅ ZIP file ready for manual upload: {self.zip_file}")
            return True

def main():
    deployer = TiinyDeployer()
    success = deployer.deploy()
    
    if success:
        print("\n✨ Deployment setup complete!")
        print("   - GitHub Pages: Enable in repo settings")
        print("   - Netlify: Connect at https://app.netlify.com")
        print("   - Vercel: Connect at https://vercel.com/new")
        print("   - Tiiny.host: Use the ZIP file or go to https://tiiny.host/")
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
