# 🎯 Fate/Grand Order 10th Anniversary Website Update Guide

This guide explains how to handle future website updates efficiently using the consolidated `scraper.py` script.

## 🚀 Quick Start - When the Website Updates

### Recommended Method: Automated Workflow

The new `scraper.py` script simplifies the update process. Here is the recommended workflow:

```bash
# 1. Check for any changes on the live website.
python3 scraper.py check-updates

# 2. If changes are detected, run the main scrape command.
# This automatically creates a backup before scraping.
python3 scraper.py scrape

# 3. (Optional) Validate the newly generated data for integrity.
python3 scraper.py validate

# 4. (Optional) Download all the new resources.
python3 scraper.py download
```

## 🔧 Understanding the `scraper.py` Commands

The `scraper.py` script centralizes all the functionality of the old scripts.

- **`check-updates`**: Compares your local `fate_go_rest_api.json` with the live website and reports any differences in character or audio file counts.
- **`scrape`**: The main data generation command. It re-scrapes the website and overwrites your `fate_go_rest_api.json` with the new data.
- **`fix-images`**: This command is now integrated into the `scrape` process, but you can run it manually if needed to correct image URLs.
- **`download`**: Downloads all resources into the `character_downloads` directory.

## 🛠️ Handling Different Types of Updates

### 1. New Characters or Assets Added (Most Common)
**Signs**: `check-updates` shows an increase in characters or audio files.
**Action**:
1.  Run `python3 scraper.py scrape`.
2.  Run `python3 scraper.py download` to get the new files.

### 2. Website Structure Changes (Major Update)
**Signs**: The scraper fails with errors, or `check-updates` reports a drastic or nonsensical change in numbers (e.g., from 37 characters to 0).
**Action**:
1.  This is a breaking change. The scraper's core logic (e.g., regular expressions or Playwright selectors) in `scraper.py` will need to be updated.
2.  You may need to analyze the new HTML structure of the website to adapt the scraping functions.

## 🆘 Emergency Recovery

If an update goes wrong and your `fate_go_rest_api.json` file becomes corrupted:

1.  **Restore from backup**: The `scrape` command automatically creates a backup in the `backups/` directory. You can restore a previous version from there.
    ```bash
    cp backups/fate_go_rest_api_[timestamp].json fate_go_rest_api.json
    ```

2.  **Start fresh**: If you don't have a backup, you can attempt a fresh scrape. If the scraper is broken, this will not work until the script is fixed.
    ```bash
    # Delete the corrupted file
    rm fate_go_rest_api.json

    # Try to scrape again
    python3 scraper.py scrape
    ```

---
*This guide provides the essential steps for maintaining your data. The `scraper.py` script is designed to make this process as simple as possible.*