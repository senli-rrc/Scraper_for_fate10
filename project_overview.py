#!/usr/bin/env python3
"""
Project overview and tool summary
"""

import os
import json
from datetime import datetime

def show_project_overview():
    """Show complete project overview"""
    
    print("🎯 Fate/Grand Order 10th Anniversary Scraper Project")
    print("=" * 70)
    print(f"📅 Overview generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Current data summary
    if os.path.exists('fate_go_rest_api.json'):
        with open('fate_go_rest_api.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        stats = data['data']['statistics']
        print("📊 CURRENT DATA SUMMARY")
        print("-" * 30)
        print(f"  Characters: {stats['total_characters']}")
        print(f"  Audio files: {stats['total_audio_files']}")  
        print(f"  Visible images: {stats['total_visible_images']}")
        print(f"  Hidden images: {stats['total_hidden_images']}")
        print(f"  Regions: {stats['regions_count']}")
        print(f"  Areas: {stats['areas_count']}")
        
        # Show region breakdown
        regions = {}
        for char in data['data']['characters']:
            region = char.get('region', 'unknown')
            regions[region] = regions.get(region, 0) + 1
        
        print(f"  Region breakdown:")
        for region, count in sorted(regions.items()):
            if region != 'keyvisual':
                print(f"    - {region}: {count} characters")
    else:
        print("❌ No data file found (fate_go_rest_api.json)")
    
    print()
    
    # Available tools
    print("🛠️ AVAILABLE TOOLS")
    print("-" * 20)
    
    tools = [
        ("create_rest_api_json.py", "📝 Main data generator - scrapes website and creates JSON"),
        ("update_detector.py", "🔍 Detects website changes and provides update guidance"),
        ("auto_update.py", "⚡ Automated update workflow - handles everything"),
        ("fix_main_images.py", "🖼️ Fixes thumbnail/main image URL mismatches"),
        ("validate_data.py", "✅ Validates data integrity and tests links"),
        ("analyze_website.py", "🔬 Analyzes website HTML structure for debugging"),
        ("download_character_resources.py", "📥 Downloads character resources to folders"),
        ("UPDATE_GUIDE.md", "📖 Comprehensive guide for handling updates")
    ]
    
    for script, description in tools:
        if os.path.exists(script):
            print(f"  ✅ {script:<30} {description}")
        else:
            print(f"  ❌ {script:<30} MISSING!")
    
    print()
    
    # Quick commands
    print("⚡ QUICK COMMANDS")
    print("-" * 20)
    print("  Check for updates:     python3 update_detector.py")
    print("  Auto-update everything: python3 auto_update.py")
    print("  Validate current data:  python3 validate_data.py")
    print("  Update data manually:   python3 create_rest_api_json.py")
    print("  Fix image URLs:         python3 fix_main_images.py")
    print("  Download resources:     python3 download_character_resources.py")
    print()
    
    # File status
    print("📁 PROJECT FILES")
    print("-" * 20)
    
    important_files = [
        "fate_go_rest_api.json",
        "character_downloads/",
        "backups/",
        "env/"
    ]
    
    for file in important_files:
        if os.path.exists(file):
            if os.path.isdir(file):
                count = len(os.listdir(file)) if os.path.exists(file) else 0
                print(f"  ✅ {file:<25} (directory with {count} items)")
            else:
                size = os.path.getsize(file) / 1024  # KB
                print(f"  ✅ {file:<25} ({size:.1f} KB)")
        else:
            print(f"  ❌ {file:<25} MISSING!")
    
    print()
    
    # Next steps
    print("🚀 NEXT STEPS WHEN WEBSITE UPDATES")
    print("-" * 40)
    print("1. Run: python3 update_detector.py")
    print("2. If changes detected, run: python3 auto_update.py")
    print("3. Or manually follow the steps in UPDATE_GUIDE.md")
    print()
    print("💡 TIPS:")
    print("  - Check for updates weekly")
    print("  - Always backup before major updates")
    print("  - Use validate_data.py to check data integrity")
    print("  - Read UPDATE_GUIDE.md for detailed instructions")

if __name__ == "__main__":
    show_project_overview()
