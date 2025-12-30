import json
import os
import requests
from urllib.parse import urlparse
import re
from pathlib import Path

def sanitize_filename(filename):
    """Remove or replace characters that are not safe for file/folder names"""
    # Replace problematic characters with underscores
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Replace multiple underscores with single underscore
    filename = re.sub(r'_+', '_', filename)
    # Remove leading/trailing underscores and spaces
    filename = filename.strip('_ ')
    return filename

def check_resource_availability(url):
    """Check if a resource is available by making a HEAD request"""
    try:
        response = requests.head(url, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error checking {url}: {str(e)}")
        return False

def download_file(url, filepath):
    """Download a file from URL to filepath"""
    # Check if file exists and is not empty
    if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
        return True

    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()

        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        return True
    except Exception as e:
        print(f"❌ Failed to download {url}: {str(e)}")
        return False

def create_character_folder(character_data, base_download_dir="character_downloads"):
    """Create folder and download resources for a character"""

    # Extract character info
    char_id = character_data.get('id', 'unknown')
    char_name = character_data.get('name', 'unknown')
    area_jp = character_data.get('area_jp', 'unknown')
    dialogue = character_data.get('dialogue', '')

    # Get resources
    resources = character_data.get('resources', {})
    thumbnail = resources.get('thumbnail')
    main_image = resources.get('main_image')
    audio_files = resources.get('audio_files', [])

    # If no main_image, try to construct it from thumbnail URL
    if not main_image and thumbnail:
        # Replace ph_thumb with ph_main in the thumbnail URL
        main_image = thumbnail.replace('ph_thumb', 'ph_main')

    # Create folder name: id_name_area_jp
    # If area_jp is invalid (like 'ph_thumb.webp'), use only id_name
    if area_jp and not area_jp.endswith('.webp') and area_jp != 'unknown':
        folder_name = f"{char_id}_{sanitize_filename(char_name)}_{sanitize_filename(area_jp)}"
    else:
        folder_name = f"{char_id}_{sanitize_filename(char_name)}"
    folder_path = os.path.join(base_download_dir, folder_name)

    print(f"\n🔍 Processing character: {char_name} ({area_jp})")

    # Define expected file paths
    main_image_file = os.path.join(folder_path, f"{folder_name}.webp") if main_image else None
    audio_file_paths = []
    for i, audio_url in enumerate(audio_files):
        if len(audio_files) == 1:
            audio_file_paths.append(os.path.join(folder_path, f"{folder_name}.mp3"))
        else:
            audio_file_paths.append(os.path.join(folder_path, f"{folder_name}_{i+1}.mp3"))

    # Check what is missing
    missing_main_image = main_image and (not os.path.exists(main_image_file) or os.path.getsize(main_image_file) == 0)
    
    missing_audio_indices = []
    for i, path in enumerate(audio_file_paths):
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            missing_audio_indices.append(i)

    # Check if dialogue file needs update
    dialogue_file = os.path.join(folder_path, f"{folder_name}.txt")
    dialogue_content = f"Character: {char_name}\nArea: {area_jp}\nID: {char_id}\nDialogue: {dialogue}\n"
    
    dialogue_needs_update = True
    if os.path.exists(dialogue_file):
        try:
            with open(dialogue_file, 'r', encoding='utf-8') as f:
                if f.read() == dialogue_content:
                    dialogue_needs_update = False
        except:
            pass

    # If nothing is missing and dialogue is up to date, we can skip availability checks and downloading
    if not missing_main_image and not missing_audio_indices and not dialogue_needs_update:
        print(f"  ✅ All files exist and are up to date for {folder_name}")
        return True

    print(f"📁 Folder: {folder_name}")

    # Check availability ONLY for missing resources
    # We need at least dialogue
    if not dialogue or dialogue.strip() == '':
        print(f"❌ No dialogue available for {char_name}, skipping...")
        return False

    # Check main image if missing
    if missing_main_image:
        if not check_resource_availability(main_image):
            print(f"❌ Main image not available: {main_image}")
            return False

    # Check missing audio files
    for i in missing_audio_indices:
        if not check_resource_availability(audio_files[i]):
            print(f"❌ Audio file not available: {audio_files[i]}")
            return False

    # Create folder
    try:
        os.makedirs(folder_path, exist_ok=True)
    except Exception as e:
        print(f"❌ Failed to create folder {folder_path}: {str(e)}")
        return False

    # Update dialogue file
    if dialogue_needs_update:
        try:
            with open(dialogue_file, 'w', encoding='utf-8') as f:
                f.write(dialogue_content)
            print(f"✅ Created/Updated dialogue file: {os.path.basename(dialogue_file)}")
        except Exception as e:
            print(f"❌ Failed to create dialogue file: {str(e)}")
            return False
    else:
        print(f"  ⏭️  Dialogue file up to date")

    # Download main image if available
    if main_image:
        if download_file(main_image, main_image_file):
            if missing_main_image:
                print(f"✅ Downloaded main image: {os.path.basename(main_image_file)}")
            else:
                print(f"  ⏭️  Main image exists: {os.path.basename(main_image_file)}")
        else:
            print(f"❌ Failed to download main image")
            return False
    else:
        print(f"  ℹ️  No main image available for this character")

    # Download audio files if available
    for i, audio_url in enumerate(audio_files):
        path = audio_file_paths[i]
        if download_file(audio_url, path):
            if i in missing_audio_indices:
                print(f"✅ Downloaded audio: {os.path.basename(path)}")
            else:
                print(f"  ⏭️  Audio file exists: {os.path.basename(path)}")
        else:
            print(f"❌ Failed to download audio file")
            return False
    
    if not audio_files:
        print(f"  ℹ️  No audio files available for this character")

    print(f"🎉 Successfully processed {char_name}!")
    return True

def main():
    """Main function to process all characters"""

    # Load the JSON file
    json_file = "fate_go_rest_api.json"

    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ Failed to load JSON file: {str(e)}")
        return

    # Get characters data
    characters = data.get('data', {}).get('characters', [])

    if not characters:
        print("❌ No characters found in JSON file")
        return

    print(f"🚀 Starting download process for {len(characters)} characters...")

    # Create base download directory
    base_download_dir = "character_downloads"
    os.makedirs(base_download_dir, exist_ok=True)

    # Process each character
    successful_downloads = 0
    skipped_characters = 0

    for character in characters:
        char_name = character.get('name', 'Unknown')

        # Skip characters without required resources
        resources = character.get('resources', {})
        dialogue = character.get('dialogue', '')

        # Check if character has minimum requirements
        has_dialogue = dialogue and dialogue.strip() != ''

        if not has_dialogue:
            print(f"\n⏭️  Skipping {char_name}: No dialogue")
            skipped_characters += 1
            continue

        # Try to download resources for this character
        if create_character_folder(character, base_download_dir):
            successful_downloads += 1
        else:
            skipped_characters += 1

    # Print summary
    print(f"\n📊 Download Summary:")
    print(f"  ✅ Successfully processed: {successful_downloads} characters")
    print(f"  ⏭️  Skipped: {skipped_characters} characters")
    print(f"  📁 Download folder: {os.path.abspath(base_download_dir)}")

    if successful_downloads > 0:
        print(f"\n🎉 Download completed! Check the '{base_download_dir}' folder for your files.")
    else:
        print(f"\n😔 No characters were successfully downloaded.")

if __name__ == "__main__":
    main()
