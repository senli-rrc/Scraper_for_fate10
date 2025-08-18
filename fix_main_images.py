#!/usr/bin/env python3
"""
Fix main_image URLs to match thumbnail numbers.
If thumbnail is ph_thumb_2.webp, main_image should be ph_main_2.webp
"""

import json
import re

def fix_main_images():
    # Read the JSON file
    with open('fate_go_rest_api.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    fixed_count = 0

    for char in data['data']['characters']:
        thumbnail = char['resources']['thumbnail']
        main_image = char['resources']['main_image']

        # Extract thumb number
        thumb_match = re.search(r'ph_thumb_(\d+)\.webp', thumbnail)
        main_match = re.search(r'ph_main_(\d+)\.webp', main_image)

        if thumb_match and main_match:
            thumb_num = thumb_match.group(1)
            main_num = main_match.group(1)

            if thumb_num != main_num:
                # Fix the main_image URL
                new_main_image = re.sub(r'ph_main_\d+\.webp', f'ph_main_{thumb_num}.webp', main_image)
                char['resources']['main_image'] = new_main_image

                print(f"✅ Fixed {char['id']} - {char['name']}: ph_main_{main_num}.webp → ph_main_{thumb_num}.webp")
                fixed_count += 1

    # Write the fixed JSON back
    with open('fate_go_rest_api.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"\n🎉 Fixed {fixed_count} characters!")

if __name__ == "__main__":
    fix_main_images()
