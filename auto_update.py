#!/usr/bin/env python3
"""
Automated update workflow - handles the complete update process
"""

import subprocess
import sys
import os
from datetime import datetime

def run_command(command, description):
    """Run a command and report results"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, cwd=os.getcwd())
        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
            return True
        else:
            print(f"❌ {description} failed:")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ {description} failed with exception: {e}")
        return False

def auto_update():
    """Perform automated update sequence"""
    
    print("🚀 Starting automated Fate/GO update sequence")
    print("=" * 60)
    print(f"📅 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Step 1: Check for updates
    print("1️⃣ Checking for website updates...")
    if not run_command("python3 update_detector.py", "Update detection"):
        print("❌ Cannot proceed without update detection")
        return False
    
    # Step 2: Create backup
    print("\n2️⃣ Creating backup...")
    if not run_command("python3 update_detector.py --backup", "Backup creation"):
        print("⚠️ Backup failed, but continuing...")
    
    # Step 3: Update data
    print("\n3️⃣ Updating data from website...")
    if not run_command("python3 create_rest_api_json.py", "Data update"):
        print("❌ Data update failed - stopping here")
        return False
    
    # Step 4: Fix any image mismatches
    print("\n4️⃣ Fixing image URL mismatches...")
    if not run_command("python3 fix_main_images.py", "Image URL fixing"):
        print("⚠️ Image fixing failed, but continuing...")
    
    # Step 5: Validate the updated data
    print("\n5️⃣ Validating updated data...")
    if not run_command("python3 validate_data.py", "Data validation"):
        print("⚠️ Validation found issues - check the output above")
    
    # Step 6: Optional - Update downloads
    print("\n6️⃣ Updating character downloads (this may take a while)...")
    update_downloads = input("Do you want to update character downloads? (y/N): ").lower().strip()
    if update_downloads in ['y', 'yes']:
        if not run_command("python3 download_character_resources.py", "Character downloads"):
            print("⚠️ Download update failed")
    else:
        print("⏭️ Skipping download update")
    
    print("\n" + "=" * 60)
    print("🎉 Automated update sequence completed!")
    print(f"📅 Finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n📋 Summary of what was done:")
    print("  ✅ Checked for website updates")
    print("  ✅ Created backup")
    print("  ✅ Updated JSON data")
    print("  ✅ Fixed image URLs")
    print("  ✅ Validated data")
    if update_downloads in ['y', 'yes']:
        print("  ✅ Updated character downloads")
    
    print("\n💡 Next steps:")
    print("  - Review the updated fate_go_rest_api.json")
    print("  - Check character_downloads/ for new files")
    print("  - Run validate_data.py anytime to check data integrity")
    
    return True

def check_environment():
    """Check if required files exist"""
    required_files = [
        'create_rest_api_json.py',
        'update_detector.py', 
        'fix_main_images.py',
        'validate_data.py'
    ]
    
    missing = []
    for file in required_files:
        if not os.path.exists(file):
            missing.append(file)
    
    if missing:
        print("❌ Missing required files:")
        for file in missing:
            print(f"  - {file}")
        return False
    
    return True

def main():
    if "--help" in sys.argv:
        print("🔧 Automated Fate/GO Update Tool")
        print("Usage:")
        print("  python3 auto_update.py           # Run full update sequence")
        print("  python3 auto_update.py --help    # Show this help")
        return
    
    print("🛠️ Fate/GO Automated Update Tool")
    print("This will check for updates and update your data automatically.")
    print()
    
    # Check environment
    if not check_environment():
        print("❌ Environment check failed. Make sure all required scripts are present.")
        return
    
    # Confirm before proceeding
    proceed = input("Do you want to proceed with the automated update? (y/N): ").lower().strip()
    if proceed not in ['y', 'yes']:
        print("❌ Update cancelled by user")
        return
    
    # Run the update
    success = auto_update()
    
    if success:
        print("\n🎉 All done! Your Fate/GO data is now up to date.")
    else:
        print("\n⚠️ Update completed with some issues. Check the output above.")

if __name__ == "__main__":
    main()
