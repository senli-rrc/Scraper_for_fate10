#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
A consolidated script for scraping, managing, and validating data from the
Fate/Grand Order 10th Anniversary website (https://10th.fate-go.jp/).
"""

import argparse
import json
import os
import re
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse, urljoin

import requests
from playwright.sync_api import sync_playwright

# --- CONFIGURATION ---
BASE_URL = "https://10th.fate-go.jp/"
API_JSON_FILE = "fate_go_rest_api.json"
BACKUP_DIR = "backups"
DOWNLOAD_DIR = "character_downloads"

# --- CORE SCRAPING LOGIC (from create_rest_api_json.py) ---

def get_area_mappings():
    """Returns a mapping of English area names to Japanese."""
    return {
        'ibaraki': '茨城', 'tochigi': '栃木', 'gunma': '群馬', 'saitama': '埼玉',
        'chiba': '千葉', 'tokyo': '東京', 'kanagawa': '神奈川', 'yamanashi': '山梨',
        'nagano': '長野', 'tottori': '鳥取', 'shimane': '島根', 'okayama': '岡山',
        'hiroshima': '広島', 'yamaguchi': '山口', 'tokushima': '徳島', 'kagawa': '香川',
        'ehime': '愛媛', 'kochi': '高知',
        # Add other regions as they appear on the site
    }

def get_japanese_name(english_name):
    """Converts an English area name to Japanese."""
    return get_area_mappings().get(english_name, english_name)

def extract_region_from_url(url):
    """Extracts the region (e.g., 'kanto') from a resource URL."""
    if not url:
        return None
    match = re.search(r'/area/([^/]+)/', url)
    return match.group(1) if match else None

def extract_area_from_url(url):
    """Extracts the area (e.g., 'ibaraki') from a resource URL."""
    if not url:
        return None
    match = re.search(r'/area/[^/]+/([^/]+)/', url)
    return match.group(1) if match else None

def scrape_website_data():
    """
    Scrapes the website to extract character data, resources, and discovers hidden images.
    """
    print("🚀 Starting website scrape...")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        print(f"Navigating to {BASE_URL}...")
        page.goto(BASE_URL, wait_until='networkidle', timeout=60000)
        content = page.content()

        print("Extracting visible resources...")
        mp3_links = re.findall(r'data-src="([^"]*\.mp3)"', content)
        mp3_resources = [urljoin(BASE_URL, link) for link in mp3_links]
        webp_links = re.findall(r'src="([^"]*\.webp)"', content)
        webp_resources = [urljoin(BASE_URL, link) for link in webp_links]

        print("Extracting character data...")
        characters = extract_character_data(content)

        print("Discovering hidden main images...")
        hidden_images = discover_hidden_images(page, characters)

        browser.close()

    print("✅ Scrape complete.")
    return characters, mp3_resources, webp_resources, hidden_images

def extract_character_data(content):
    """Extracts detailed information for each character from the HTML content."""
    characters = []
    character_blocks = re.findall(
        r'<li class="l-archive_block__singleitem"[^>]*>(.*?)</li>', content, re.DOTALL
    )

    for i, block in enumerate(character_blocks):
        name_match = re.search(r'<h4 class="name">([^<]+)</h4>', block)
        if not name_match:
            continue

        character_name = name_match.group(1).strip()
        dialogue_match = re.search(r'<p class="serif"[^>]*>([^<]+)</p>', block)
        dialogue = dialogue_match.group(1).strip() if dialogue_match else ""

        thumb_match = re.search(r'<img[^>]+src="([^"]+\.webp)"', block)
        thumbnail = urljoin(BASE_URL, thumb_match.group(1)) if thumb_match else None

        audio_matches = re.findall(r'data-src="([^"]+\.mp3)"', block)
        audio_files = [urljoin(BASE_URL, audio) for audio in audio_matches]

        region = extract_region_from_url(thumbnail)
        area = extract_area_from_url(thumbnail)

        main_image = None
        if thumbnail:
            thumb_num_match = re.search(r'ph_thumb_(\d+)\.webp', thumbnail)
            if thumb_num_match and region and area:
                thumb_num = thumb_num_match.group(1)
                main_image = f"{BASE_URL}assets/img/top/area/{region}/{area}/ph_main_{thumb_num}.webp"

        characters.append({
            "id": f"char_{i+1:03d}",
            "name": character_name,
            "dialogue": dialogue,
            "region": region,
            "area": area,
            "area_jp": get_japanese_name(area) if area else None,
            "resources": {
                "thumbnail": thumbnail,
                "audio_files": audio_files,
                "main_image": main_image
            },
            "metadata": {
                "audio_count": len(audio_files),
                "is_dual_character": len(audio_files) > 1
            }
        })
    return characters

def discover_hidden_images(page, characters):
    """
    Discovers main images that are not explicitly linked in the HTML by testing URLs.
    """
    hidden_images = set()
    areas_to_check = {
        (char['region'], char['area'])
        for char in characters if char['region'] and char['area']
    }

    for region, area in areas_to_check:
        # Check for main image variants, e.g., ph_main_1.webp, ph_main_2.webp
        for i in range(1, 3):
            test_url = f"{BASE_URL}assets/img/top/area/{region}/{area}/ph_main_{i}.webp"
            try:
                response = page.request.head(test_url)
                if response.ok:
                    hidden_images.add(test_url)
            except Exception:
                continue # Ignore errors for non-existent files
    return sorted(list(hidden_images))

def generate_rest_api_json(characters, mp3s, webps, hidden_images):
    """Generates the final JSON structure for the REST API."""
    print("Generating REST API JSON file...")
    api_structure = {
        "api_info": {
            "name": "Fate/Grand Order 10th Anniversary API",
            "version": "1.0.0",
            "description": "REST API for FGO 10th Anniversary website resources",
            "generated_at": datetime.now().isoformat(),
            "data_source": BASE_URL
        },
        "data": {
            "area_mappings": get_area_mappings(),
            "characters": characters,
            "resources": {
                "audio": [
                    {"id": f"audio_{i+1:03d}", "url": url, "filename": os.path.basename(urlparse(url).path)}
                    for i, url in enumerate(sorted(mp3s))
                ],
                "images": {
                    "visible": [
                        {"id": f"img_{i+1:03d}", "url": url, "filename": os.path.basename(urlparse(url).path)}
                        for i, url in enumerate(sorted(webps))
                    ],
                    "hidden": [
                        {"id": f"hidden_{i+1:03d}", "url": url, "filename": os.path.basename(urlparse(url).path)}
                        for i, url in enumerate(sorted(hidden_images))
                    ],
                }
            },
            "statistics": {
                "total_characters": len(characters),
                "total_audio_files": len(mp3s),
                "total_visible_images": len(webps),
                "total_hidden_images": len(hidden_images),
                "regions_count": len(set(c['region'] for c in characters if c['region'])),
                "areas_count": len(set(c['area'] for c in characters if c['area']))
            }
        }
    }

    with open(API_JSON_FILE, 'w', encoding='utf-8') as f:
        json.dump(api_structure, f, ensure_ascii=False, indent=2)

    print(f"✅ Successfully created {API_JSON_FILE}")

def run_scrape():
    """Main function to run the full scrape and JSON generation process."""
    characters, mp3s, webps, hidden_images = scrape_website_data()
    generate_rest_api_json(characters, mp3s, webps, hidden_images)
    print_summary(API_JSON_FILE)

# --- DOWNLOAD LOGIC (from download_character_resources.py) ---

def download_file(url, filepath):
    """Downloads a single file if it doesn't already exist."""
    if filepath.exists() and filepath.stat().st_size > 0:
        return True, "exists"
    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        return True, "downloaded"
    except requests.RequestException as e:
        print(f"    ❌ Failed to download {url}: {e}")
        return False, "failed"

def run_download():
    """Downloads all resources for all characters defined in the JSON file."""
    if not os.path.exists(API_JSON_FILE):
        print(f"❌ {API_JSON_FILE} not found. Run 'scrape' first.")
        return

    print(f"🚀 Starting resource download from {API_JSON_FILE}...")
    with open(API_JSON_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    characters = data.get('data', {}).get('characters', [])
    base_download_path = Path(DOWNLOAD_DIR)
    base_download_path.mkdir(exist_ok=True)
    
    total_files = 0
    downloaded_files = 0

    for char in characters:
        char_name = char.get('name', 'Unknown')
        char_id = char.get('id', 'unknown')
        area_jp = char.get('area_jp', 'unknown_area')
        folder_name = f"{char_id}_{char_name.replace(' ', '_')}_{area_jp}"
        char_folder = base_download_path / folder_name
        char_folder.mkdir(exist_ok=True)
        
        print(f"Processing {char_name} in folder {folder_name}...")

        # Download thumbnail
        thumb_url = char.get('resources', {}).get('thumbnail')
        if thumb_url:
            total_files += 1
            filename = os.path.basename(urlparse(thumb_url).path)
            success, status = download_file(thumb_url, char_folder / filename)
            if status == "downloaded":
                downloaded_files += 1
                print(f"  - Downloaded thumbnail: {filename}")

        # Download main image
        main_image_url = char.get('resources', {}).get('main_image')
        if main_image_url:
            total_files += 1
            filename = os.path.basename(urlparse(main_image_url).path)
            success, status = download_file(main_image_url, char_folder / filename)
            if status == "downloaded":
                downloaded_files += 1
                print(f"  - Downloaded main image: {filename}")

        # Download audio files
        audio_urls = char.get('resources', {}).get('audio_files', [])
        for i, audio_url in enumerate(audio_urls):
            total_files += 1
            suffix = f"_{i+1}" if len(audio_urls) > 1 else ""
            filename = f"{char_id}{suffix}.mp3"
            success, status = download_file(audio_url, char_folder / filename)
            if status == "downloaded":
                downloaded_files += 1
                print(f"  - Downloaded audio: {filename}")

    print(f"\n✅ Download process complete.")
    print(f"  - Total files considered: {total_files}")
    print(f"  - Newly downloaded files: {downloaded_files}")
    print(f"  - Resources are in the '{DOWNLOAD_DIR}' directory.")


# --- VALIDATION LOGIC (from validate_data.py) ---

def run_validate():
    """Validates the generated JSON file for correctness and consistency."""
    if not os.path.exists(API_JSON_FILE):
        print(f"❌ {API_JSON_FILE} not found. Run 'scrape' first.")
        return

    print(f"🔍 Validating {API_JSON_FILE}...")
    with open(API_JSON_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    issues = []
    characters = data['data']['characters']
    stats = data['data']['statistics']

    # 1. Check character count
    if len(characters) != stats['total_characters']:
        issues.append(f"Character count mismatch: {len(characters)} vs {stats['total_characters']} reported.")

    # 2. Check for missing fields and empty values
    for char in characters:
        if not char.get('id') or not char.get('name'):
            issues.append(f"Character with missing ID or name found.")
        if not char.get('resources', {}).get('thumbnail'):
            issues.append(f"Character {char.get('id')} is missing a thumbnail.")

    # 3. Check for main image consistency
    mismatches = 0
    for char in characters:
        thumb = char['resources'].get('thumbnail')
        main = char['resources'].get('main_image')
        if thumb and main:
            thumb_num = re.search(r'_(\d+)\.webp', os.path.basename(thumb))
            main_num = re.search(r'_(\d+)\.webp', os.path.basename(main))
            if thumb_num and main_num and thumb_num.group(1) != main_num.group(1):
                mismatches += 1
    if mismatches > 0:
        issues.append(f"{mismatches} characters have thumbnail/main image number mismatches.")
    
    # 4. Check a few resource links
    print("Checking a few resource links...")
    links_to_check = []
    if characters:
        links_to_check.append(characters[0]['resources']['thumbnail'])
        if characters[0]['resources'].get('audio_files'):
            links_to_check.append(characters[0]['resources']['audio_files'][0])
    
    for link in links_to_check:
        if not link: continue
        try:
            res = requests.head(link, timeout=10)
            if not res.ok:
                issues.append(f"Resource link check failed for {link} (Status: {res.status_code})")
        except requests.RequestException as e:
            issues.append(f"Could not connect to {link}: {e}")

    if not issues:
        print("\n✅ Validation PASSED. No major issues found.")
    else:
        print("\n❌ Validation FAILED with the following issues:")
        for issue in issues:
            print(f"  - {issue}")
    
    return not issues

# --- OTHER UTILITY LOGIC ---

def run_fix_images():
    """Fixes inconsistencies between thumbnail and main image URLs."""
    if not os.path.exists(API_JSON_FILE):
        print(f"❌ {API_JSON_FILE} not found. Run 'scrape' first.")
        return
        
    print("🔧 Fixing main image URLs based on thumbnails...")
    with open(API_JSON_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    fixed_count = 0
    for char in data['data']['characters']:
        thumbnail = char['resources'].get('thumbnail')
        main_image = char['resources'].get('main_image')

        if not thumbnail or not main_image:
            continue

        thumb_match = re.search(r'ph_thumb_(\d+)\.webp', thumbnail)
        if thumb_match:
            correct_num = thumb_match.group(1)
            correct_main_image = re.sub(r'ph_main_\d+\.webp', f'ph_main_{correct_num}.webp', main_image)
            if char['resources']['main_image'] != correct_main_image:
                char['resources']['main_image'] = correct_main_image
                fixed_count += 1
                
    if fixed_count > 0:
        with open(API_JSON_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"✅ Fixed {fixed_count} image URL mismatches.")
    else:
        print("✅ No image URL mismatches found.")

def run_check_updates():
    """Compares local data with the live website to detect changes."""
    if not os.path.exists(API_JSON_FILE):
        print(f"❌ {API_JSON_FILE} not found. Run 'scrape' first to create a baseline.")
        return

    print("🔍 Checking website for updates...")
    with open(API_JSON_FILE, 'r', encoding='utf-8') as f:
        local_data = json.load(f)
    
    local_stats = local_data['data']['statistics']

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(BASE_URL, wait_until='networkidle')
        content = page.content()
        browser.close()

    remote_chars = len(re.findall(r'<li class="l-archive_block__singleitem"', content))
    remote_mp3s = len(re.findall(r'data-src="[^"]*\.mp3"', content))

    print("\n--- Change Report ---")
    char_diff = remote_chars - local_stats['total_characters']
    mp3_diff = remote_mp3s - local_stats['total_audio_files']
    
    if char_diff == 0 and mp3_diff == 0:
        print("✅ Your data appears to be up-to-date.")
    else:
        print("🚨 Changes detected!")
        print(f"  - Characters: {local_stats['total_characters']} -> {remote_chars} ({char_diff:+.0f})")
        print(f"  - Audio Files: {local_stats['total_audio_files']} -> {remote_mp3s} ({mp3_diff:+.0f})")
        print("\n💡 Recommendation: Run 'scrape' to update your data.")

def create_backup():
    """Creates a timestamped backup of the current JSON file."""
    if not os.path.exists(API_JSON_FILE):
        print(f"❌ {API_JSON_FILE} not found. Nothing to back up.")
        return

    backup_path = Path(BACKUP_DIR)
    backup_path.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = backup_path / f"{Path(API_JSON_FILE).stem}_{timestamp}.json"
    shutil.copy(API_JSON_FILE, backup_file)
    print(f"✅ Backup created at {backup_file}")

def print_summary(file_path):
    """Prints a summary of the data in the given JSON file."""
    if not os.path.exists(file_path):
        return
        
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    stats = data.get('data', {}).get('statistics', {})
    if not stats:
        return
        
    print("\n--- Scrape Summary ---")
    print(f"  - Total Characters: {stats.get('total_characters', 0)}")
    print(f"  - Total Audio Files: {stats.get('total_audio_files', 0)}")
    print(f"  - Total Visible Images: {stats.get('total_visible_images', 0)}")
    print(f"  - Total Hidden Images: {stats.get('total_hidden_images', 0)}")
    print(f"  - Regions: {stats.get('regions_count', 0)}")
    print(f"  - Areas: {stats.get('areas_count', 0)}")
    print("----------------------\n")
    

# --- MAIN CLI ---

def main():
    parser = argparse.ArgumentParser(
        description="Fate/Grand Order 10th Anniversary Website Scraper and Manager.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    
    parser.add_argument(
        "command",
        choices=["scrape", "download", "validate", "fix-images", "check-updates", "backup"],
        help="""
The command to execute:
- scrape:        Run the full website scraper and generate the JSON file.
- download:      Download all character resources (images, audio).
- validate:      Validate the integrity of the JSON file.
- fix-images:    Fix mismatches in main image URLs.
- check-updates: Check the live website for changes against your local data.
- backup:        Create a timestamped backup of the current JSON file.
"""
    )

    args = parser.parse_args()

    if args.command == "scrape":
        create_backup()
        run_scrape()
    elif args.command == "download":
        run_download()
    elif args.command == "validate":
        run_validate()
    elif args.command == "fix-images":
        run_fix_images()
    elif args.command == "check-updates":
        run_check_updates()
    elif args.command == "backup":
        create_backup()

if __name__ == "__main__":
    main()
