#!/usr/bin/env python3
"""
Website Update Detection and Management Tool
Automatically detects changes on the Fate/Grand Order 10th Anniversary website
and provides guidance on what actions to take.
"""

import json
import os
from datetime import datetime
from playwright.sync_api import sync_playwright
import re

class FateGOUpdateDetector:
    def __init__(self):
        self.base_url = "https://10th.fate-go.jp/"
        self.data_file = "fate_go_rest_api.json"
        self.backup_dir = "backups"
        
    def load_current_data(self):
        """Load current JSON data"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def create_backup(self):
        """Create a timestamped backup of current data"""
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
        
        if os.path.exists(self.data_file):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = f"{self.backup_dir}/fate_go_rest_api_{timestamp}.json"
            
            with open(self.data_file, 'r', encoding='utf-8') as src:
                with open(backup_file, 'w', encoding='utf-8') as dst:
                    dst.write(src.read())
            
            print(f"📁 Backup created: {backup_file}")
            return backup_file
        return None
    
    def detect_changes(self):
        """Detect changes on the website"""
        print("🔍 Checking website for updates...")
        
        current_data = self.load_current_data()
        if not current_data:
            print("❌ No existing data found. Run create_rest_api_json.py first.")
            return None
        
        # Get current website data
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(self.base_url)
            page.wait_for_timeout(10000)
            page.wait_for_load_state('networkidle')
            
            content = page.content()
            
            # Count characters on website
            character_blocks = re.findall(
                r'<li class="l-archive_block__singleitem"[^>]*>(.*?)</li>',
                content,
                re.DOTALL
            )
            
            # Count MP3 files
            mp3_links = re.findall(r'data-src="([^"]*\.mp3)"', content)
            
            # Count WEBP files
            webp_links = re.findall(r'src="([^"]*\.webp)"', content)
            
            browser.close()
        
        # Compare with existing data
        changes = self.compare_data(current_data, len(character_blocks), len(mp3_links), len(webp_links))
        
        return changes
    
    def compare_data(self, current_data, new_char_count, new_mp3_count, new_webp_count):
        """Compare current data with website data"""
        current_chars = len(current_data['data']['characters'])
        current_mp3s = current_data['data']['statistics']['total_audio_files']
        current_webps = current_data['data']['statistics']['total_visible_images']
        
        changes = {
            'characters': {
                'current': current_chars,
                'website': new_char_count,
                'difference': new_char_count - current_chars
            },
            'mp3_files': {
                'current': current_mp3s,
                'website': new_mp3_count,
                'difference': new_mp3_count - current_mp3s
            },
            'webp_files': {
                'current': current_webps,
                'website': new_webp_count,
                'difference': new_webp_count - current_webps
            }
        }
        
        return changes
    
    def print_change_summary(self, changes):
        """Print a summary of detected changes"""
        if not changes:
            return
        
        print("\n📊 Change Detection Results:")
        print("=" * 50)
        
        total_changes = 0
        
        for resource_type, data in changes.items():
            current = data['current']
            website = data['website']
            diff = data['difference']
            
            if diff != 0:
                status = "🆕 INCREASED" if diff > 0 else "🔻 DECREASED"
                print(f"{resource_type.upper()}: {current} → {website} ({diff:+d}) {status}")
                total_changes += abs(diff)
            else:
                print(f"{resource_type.upper()}: {current} (no change) ✅")
        
        if total_changes > 0:
            print(f"\n🚨 CHANGES DETECTED! Total changes: {total_changes}")
            return True
        else:
            print(f"\n✅ NO CHANGES DETECTED - Your data is up to date!")
            return False
    
    def provide_update_guidance(self, changes):
        """Provide step-by-step guidance for handling updates"""
        if not changes:
            return
        
        has_changes = any(data['difference'] != 0 for data in changes.values())
        
        if not has_changes:
            print("\n🎉 No action needed - your data is current!")
            return
        
        print("\n" + "="*60)
        print("🔧 RECOMMENDED UPDATE ACTIONS")
        print("="*60)
        
        print("\n1️⃣ CREATE BACKUP (RECOMMENDED)")
        print("   Run: python3 update_detector.py --backup")
        print("   This preserves your current data before making changes.")
        
        print("\n2️⃣ UPDATE THE DATA")
        print("   Run: python3 create_rest_api_json.py")
        print("   This will fetch the latest data from the website.")
        
        print("\n3️⃣ CHECK FOR NEW REGIONS/AREAS")
        if changes['characters']['difference'] > 0:
            print("   ⚠️  New characters detected!")
            print("   - Check if new regions/areas were added")
            print("   - Update area name mapping if needed")
            print("   - Run: python3 analyze_website.py")
        
        print("\n4️⃣ VALIDATE THE DATA")
        print("   Run: python3 fix_main_images.py")
        print("   This ensures thumbnail/main image consistency.")
        
        print("\n5️⃣ UPDATE DOWNLOADS (OPTIONAL)")
        print("   Run: python3 download_character_resources.py")
        print("   This downloads resources for any new characters.")
        
        print("\n📋 QUICK UPDATE SEQUENCE:")
        print("   python3 update_detector.py --backup")
        print("   python3 create_rest_api_json.py")
        print("   python3 fix_main_images.py")
        print("   python3 download_character_resources.py")
        
        # Specific warnings
        if changes['characters']['difference'] > 10:
            print("\n⚠️  WARNING: Large character increase detected!")
            print("   This might indicate a major website update.")
            print("   Consider manually reviewing the changes.")
        
        if changes['mp3_files']['difference'] < 0:
            print("\n⚠️  WARNING: Audio files decreased!")
            print("   This might indicate removed content or changed file paths.")
        
        if changes['webp_files']['difference'] < 0:
            print("\n⚠️  WARNING: Image files decreased!")
            print("   This might indicate removed content or changed file paths.")

def main():
    import sys
    
    detector = FateGOUpdateDetector()
    
    if "--backup" in sys.argv:
        detector.create_backup()
        return
    
    if "--help" in sys.argv:
        print("🔧 Fate/GO Website Update Detector")
        print("Usage:")
        print("  python3 update_detector.py           # Check for updates")
        print("  python3 update_detector.py --backup  # Create backup only")
        print("  python3 update_detector.py --help    # Show this help")
        return
    
    # Main update detection
    changes = detector.detect_changes()
    if changes:
        has_changes = detector.print_change_summary(changes)
        detector.provide_update_guidance(changes)
        
        if has_changes:
            print(f"\n💡 TIP: Run this script regularly to stay updated!")
            print(f"   Consider setting up a daily/weekly check.")

if __name__ == "__main__":
    main()
