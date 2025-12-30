# Fate/Grand Order 10th Anniversary Website Scraper

## 📋 Project Overview

This project is a scraper and data manager for the Fate/Grand Order 10th Anniversary website: https://10th.fate-go.jp/. It extracts all major resources (images, audio files, character data) and generates a structured JSON file (`fate_go_rest_api.json`) suitable for use in a REST API.

## ✨ Features

- **All-in-One Scraper**: A single script (`scraper.py`) handles everything from scraping to data validation.
- **Resource Extraction**: Downloads all character-related assets, including images and audio.
- **Hidden Asset Discovery**: Automatically discovers and includes image files that are on the server but not directly linked in the HTML.
- **Data Validation**: Includes tools to check the integrity and correctness of the scraped data.
- **Organized Downloads**: Downloads all assets into clearly named folders per character.

## 🛠️ How to Use

This project uses a single, consolidated script, `scraper.py`, with several commands to manage the data.

### 1. Setup

First, make sure you have the necessary dependencies installed.

```bash
# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install
```

### 2. Available Commands

Here are the commands you can use with `scraper.py`:

```bash
python3 scraper.py [command]
```

- **`scrape`**: The main command. It scrapes the website, generates the `fate_go_rest_api.json` file, and creates a backup of the old file.
- **`download`**: Downloads all character resources (images, audio, etc.) based on the data in `fate_go_rest_api.json`.
- **`validate`**: Checks the `fate_go_rest_api.json` file for data integrity and consistency issues.
- **`fix-images`**: Corrects any mismatches between thumbnail and main image URLs in the JSON data.
- **`check-updates`**: Compares your local data with the live website to see if there are any new or removed assets.
- **`backup`**: Creates a simple, timestamped backup of your current `fate_go_rest_api.json` file.

### Quick Start Workflow

Here is a typical workflow for updating your data after the website has changed:

```bash
# 1. Check the website for any new content
python3 scraper.py check-updates

# 2. Scrape the website to get the latest data
# This will also automatically back up your previous JSON file.
python3 scraper.py scrape

# 3. (Optional) Download the new assets
python3 scraper.py download
```

## 📄 Generated File: `fate_go_rest_api.json`

The primary output of this project is the `fate_go_rest_api.json` file. It contains all the structured data scraped from the website, including:

- A list of all characters with their names, dialogue, and associated region/area.
- URLs for all resources (thumbnails, main images, audio files).
- Metadata and statistics about the scraped data.

This file is designed to be easily consumed by a REST API or any other application.