# 🎯 Fate/Grand Order 10th Anniversary Website Update Guide

This guide explains how to handle future website updates automatically and efficiently.

## 🚀 Quick Start - When Website Updates

### Method 1: Automated Detection (Recommended)
```bash
# 1. Check for updates
python3 update_detector.py

# 2. If changes detected, follow the recommended sequence:
python3 update_detector.py --backup
python3 create_rest_api_json.py
python3 fix_main_images.py
python3 download_character_resources.py
```

### Method 2: Manual Update
```bash
# 1. Create backup
cp fate_go_rest_api.json fate_go_rest_api_backup_$(date +%Y%m%d).json

# 2. Update data
python3 create_rest_api_json.py

# 3. Fix any issues
python3 fix_main_images.py
```

## 📊 What the Update Detector Checks

The `update_detector.py` script monitors:
- **Character count changes** (new/removed characters)
- **Audio file count changes** (new/removed MP3s)
- **Image file count changes** (new/removed WEBPs)

## 🔧 Handling Different Types of Updates

### 1. New Characters Added (Most Common)
**What happens:** New characters appear on the website
**Signs:** Character count increases
**Actions needed:**
1. Run update detector
2. Update JSON data
3. Check for new regions/areas
4. Download new character resources

### 2. New Regions Added
**What happens:** Entirely new geographical regions (like when Kyushu was added)
**Signs:** New area names in character data
**Actions needed:**
1. Update `get_area_japanese_name()` function in `create_rest_api_json.py`
2. Add new areas to `add_hidden_main_images()` function
3. Re-run data generation

### 3. Website Structure Changes
**What happens:** HTML structure changes, breaking the scraper
**Signs:** Dramatically different character counts or missing data
**Actions needed:**
1. Run `analyze_website.py` to inspect new structure
2. Update regex patterns in `create_rest_api_json.py`
3. Test thoroughly

### 4. Resource URL Changes
**What happens:** File paths or naming conventions change
**Signs:** Broken download links, 404 errors
**Actions needed:**
1. Check new URL patterns
2. Update URL generation logic
3. Re-validate all links

## 📁 File Organization

```
Scraper_for_fate10/
├── 🔧 Core Scripts
│   ├── create_rest_api_json.py      # Main data generator
│   ├── update_detector.py           # Update detection
│   └── fix_main_images.py          # Image URL fixer
├── 📊 Analysis Tools
│   ├── analyze_website.py          # Website structure analyzer
│   └── download_character_resources.py  # Resource downloader
├── 📄 Data Files
│   ├── fate_go_rest_api.json       # Current data
│   └── backups/                    # Backup files
└── 📦 Downloads
    └── character_downloads/         # Downloaded resources
```

## 🛠️ Customizing for Future Updates

### Adding New Area Names
If new areas are added, update the mapping in `create_rest_api_json.py`:

```python
def get_area_japanese_name(english_name):
    name_map = {
        # Add new areas here
        'new_area': '新エリア',
        # Existing areas...
    }
    return name_map.get(english_name, english_name)
```

### Adding New Regions
If entirely new regions are added, update the `add_hidden_main_images()` function:

```python
def add_hidden_main_images(page):
    # Add new region
    new_region_areas = ['area1', 'area2', 'area3']
    
    regions = [
        ('kanto', kanto_areas),
        ('chugoku', chugoku_areas), 
        ('kyushu', kyushu_areas),
        ('new_region', new_region_areas)  # Add here
    ]
```

## ⚠️ Common Issues and Solutions

### Issue 1: Mismatched Thumbnail/Main Images
**Problem:** ph_thumb_2.webp paired with ph_main_1.webp
**Solution:** Run `python3 fix_main_images.py`

### Issue 2: Missing Japanese Area Names
**Problem:** New areas show English names instead of Japanese
**Solution:** Update `get_area_japanese_name()` function

### Issue 3: Download Failures
**Problem:** Resources fail to download
**Solution:** 
1. Check URL patterns
2. Verify resource availability
3. Update URL generation logic

### Issue 4: Unexpected Character Count
**Problem:** Character count seems wrong
**Solution:**
1. Run `python3 analyze_website.py`
2. Check HTML structure changes
3. Update regex patterns if needed

## 🔄 Automation Options

### Daily Check (Recommended)
Create a script to check for updates daily:

```bash
#!/bin/bash
# daily_check.sh
cd /path/to/Scraper_for_fate10
python3 update_detector.py > daily_check.log 2>&1
```

### GitHub Actions (Advanced)
Set up automatic checks using GitHub Actions to monitor updates.

### Webhook Integration (Advanced)
Monitor the website using external services and trigger updates automatically.

## 🎯 Best Practices

1. **Always backup before updating**
2. **Test the update detector regularly**
3. **Keep track of what changes between updates**
4. **Validate data after each update**
5. **Monitor for breaking changes**

## 🆘 Emergency Recovery

If something goes wrong:

1. **Restore from backup:**
   ```bash
   cp backups/fate_go_rest_api_YYYYMMDD_HHMMSS.json fate_go_rest_api.json
   ```

2. **Start fresh:**
   ```bash
   rm fate_go_rest_api.json
   python3 create_rest_api_json.py
   ```

3. **Check website manually:**
   - Visit https://10th.fate-go.jp/
   - Compare with your data
   - Identify what changed

## 📞 Support Checklist

When asking for help, provide:
- [ ] Output of `python3 update_detector.py`
- [ ] Error messages (if any)
- [ ] Last working version timestamp
- [ ] What you were trying to do when it broke

---

*This guide will help you maintain your Fate/GO scraper as the website evolves. Keep it updated as you discover new patterns!*
