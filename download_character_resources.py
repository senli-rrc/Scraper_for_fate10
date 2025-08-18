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

    # Create folder name: id_name_area_jp
    folder_name = f"{char_id}_{sanitize_filename(char_name)}_{sanitize_filename(area_jp)}"
    folder_path = os.path.join(base_download_dir, folder_name)

    print(f"\n🔍 Processing character: {char_name} ({area_jp})")
    print(f"📁 Folder: {folder_name}")

    # Check availability of all required resources
    resources_to_check = []

    # We need at least dialogue
    if not dialogue or dialogue.strip() == '':
        print(f"❌ No dialogue available for {char_name}, skipping...")
        return False

    # Check main image if available
    if main_image:
        if check_resource_availability(main_image):
            resources_to_check.append(('main_image', main_image))
        else:
            print(f"❌ Main image not available: {main_image}")
            return False

    # Check audio files if available
    available_audio = []
    for audio_url in audio_files:
        if check_resource_availability(audio_url):
            available_audio.append(audio_url)
        else:
            print(f"❌ Audio file not available: {audio_url}")
            return False

    # If we have audio files, all must be available
    if audio_files and len(available_audio) != len(audio_files):
        print(f"❌ Not all audio files available for {char_name}, skipping...")
        return False

    # Create folder
    try:
        os.makedirs(folder_path, exist_ok=True)
        print(f"✅ Created folder: {folder_path}")
    except Exception as e:
        print(f"❌ Failed to create folder {folder_path}: {str(e)}")
        return False

    # Download dialogue as .txt file
    dialogue_file = os.path.join(folder_path, f"{folder_name}.txt")
    try:
        with open(dialogue_file, 'w', encoding='utf-8') as f:
            f.write(f"Character: {char_name}\n")
            f.write(f"Area: {area_jp}\n")
            f.write(f"ID: {char_id}\n")
            f.write(f"Dialogue: {dialogue}\n")
        print(f"✅ Created dialogue file: {os.path.basename(dialogue_file)}")
    except Exception as e:
        print(f"❌ Failed to create dialogue file: {str(e)}")
        return False

    # Download main image if available
    if main_image:
        main_image_file = os.path.join(folder_path, f"{folder_name}.webp")
        if download_file(main_image, main_image_file):
            print(f"✅ Downloaded main image: {os.path.basename(main_image_file)}")
        else:
            print(f"❌ Failed to download main image")
            return False

    # Download audio files if available
    for i, audio_url in enumerate(available_audio):
        if len(available_audio) == 1:
            audio_file = os.path.join(folder_path, f"{folder_name}.mp3")
        else:
            audio_file = os.path.join(folder_path, f"{folder_name}_{i+1}.mp3")

        if download_file(audio_url, audio_file):
            print(f"✅ Downloaded audio: {os.path.basename(audio_file)}")
        else:
            print(f"❌ Failed to download audio file")
            return False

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
        has_main_image = resources.get('main_image') is not None
        has_audio = len(resources.get('audio_files', [])) > 0

        if not has_dialogue:
            print(f"\n⏭️  Skipping {char_name}: No dialogue")
            skipped_characters += 1
            continue

        if not has_main_image and not has_audio:
            print(f"\n⏭️  Skipping {char_name}: No main image or audio files")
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
