#!/usr/bin/env python3
"""
Quick validation script to check data integrity after updates
"""

import json
import re
import requests
from datetime import datetime

def validate_data():
    """Validate the current JSON data for common issues"""
    
    print("🔍 Validating fate_go_rest_api.json...")
    
    # Load data
    try:
        with open('fate_go_rest_api.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Failed to load JSON: {e}")
        return False
    
    characters = data['data']['characters']
    issues = []
    
    print(f"📊 Validating {len(characters)} characters...")
    
    # Check 1: Thumbnail/Main image number matching
    print("\n1️⃣ Checking thumbnail/main image consistency...")
    mismatches = 0
    for char in characters:
        thumbnail = char['resources']['thumbnail']
        main_image = char['resources']['main_image']
        
        if thumbnail and main_image:
            thumb_match = re.search(r'ph_thumb_(\d+)\.webp', thumbnail)
            main_match = re.search(r'ph_main_(\d+)\.webp', main_image)
            
            if thumb_match and main_match:
                if thumb_match.group(1) != main_match.group(1):
                    mismatches += 1
                    issues.append(f"Mismatch: {char['id']} - {char['name']}")
    
    if mismatches == 0:
        print("   ✅ All thumbnail/main image numbers match")
    else:
        print(f"   ❌ Found {mismatches} mismatches")
    
    # Check 2: Missing Japanese area names
    print("\n2️⃣ Checking Japanese area names...")
    missing_jp = 0
    for char in characters:
        if char['area'] and char['area'] != 'ph_thumb.webp':  # Skip keyvisual
            if not char['area_jp'] or char['area_jp'] == char['area']:
                missing_jp += 1
                issues.append(f"Missing JP name: {char['id']} - {char['area']}")
    
    if missing_jp == 0:
        print("   ✅ All areas have Japanese names")
    else:
        print(f"   ❌ Found {missing_jp} areas without Japanese names")
    
    # Check 3: Data consistency
    print("\n3️⃣ Checking data consistency...")
    stats = data['data']['statistics']
    actual_chars = len(characters)
    reported_chars = stats['total_characters']
    
    if actual_chars == reported_chars:
        print(f"   ✅ Character count consistent: {actual_chars}")
    else:
        print(f"   ❌ Character count mismatch: {actual_chars} vs {reported_chars}")
        issues.append(f"Character count mismatch")
    
    # Check 4: Required fields
    print("\n4️⃣ Checking required fields...")
    missing_fields = 0
    for char in characters:
        required_fields = ['id', 'name', 'resources']
        for field in required_fields:
            if field not in char or not char[field]:
                missing_fields += 1
                issues.append(f"Missing {field}: {char.get('id', 'unknown')}")
    
    if missing_fields == 0:
        print("   ✅ All required fields present")
    else:
        print(f"   ❌ Found {missing_fields} missing required fields")
    
    # Summary
    print("\n" + "="*50)
    if not issues:
        print("🎉 VALIDATION PASSED - No issues found!")
        print("Your data is ready to use.")
    else:
        print(f"⚠️ VALIDATION FOUND {len(issues)} ISSUES:")
        for issue in issues[:10]:  # Show first 10 issues
            print(f"  - {issue}")
        if len(issues) > 10:
            print(f"  ... and {len(issues) - 10} more issues")
        
        print("\n🔧 Recommended fixes:")
        if mismatches > 0:
            print("  - Run: python3 fix_main_images.py")
        if missing_jp > 0:
            print("  - Update area name mapping in create_rest_api_json.py")
        print("  - Re-run: python3 create_rest_api_json.py")
    
    return len(issues) == 0

def quick_link_test():
    """Test a few random links to make sure they're accessible"""
    print("\n🔗 Testing random resource links...")
    
    try:
        with open('fate_go_rest_api.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
    except:
        print("❌ Cannot load JSON for link testing")
        return
    
    # Test a few character resources
    test_count = min(3, len(data['data']['characters']))
    tested = 0
    working = 0
    
    for i, char in enumerate(data['data']['characters'][:test_count]):
        if char['resources']['main_image']:
            tested += 1
            try:
                response = requests.head(char['resources']['main_image'], timeout=5)
                if response.status_code == 200:
                    working += 1
                    print(f"  ✅ {char['name']}: Main image OK")
                else:
                    print(f"  ❌ {char['name']}: Main image failed ({response.status_code})")
            except:
                print(f"  ❌ {char['name']}: Main image unreachable")
    
    if working == tested:
        print(f"🎉 All {tested} tested links are working!")
    else:
        print(f"⚠️ {working}/{tested} links working")

if __name__ == "__main__":
    print("🛠️ Fate/GO Data Validator")
    print("=" * 40)
    
    is_valid = validate_data()
    
    if is_valid:
        quick_link_test()
    
    print(f"\n📅 Validation completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if not is_valid:
        exit(1)
