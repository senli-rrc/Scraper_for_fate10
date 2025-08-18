#!/usr/bin/env python3
"""
Check the current website structure to understand changes
"""

from playwright.sync_api import sync_playwright
import re

def analyze_website_changes():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto("https://10th.fate-go.jp/")
        page.wait_for_timeout(10000)
        page.wait_for_load_state('networkidle')

        content = page.content()
        
        # Check character blocks structure
        character_blocks = re.findall(
            r'<li class="l-archive_block__singleitem"[^>]*>(.*?)</li>',
            content,
            re.DOTALL
        )
        
        print(f"📊 Website Analysis:")
        print(f"  - Found {len(character_blocks)} character blocks")
        
        # Analyze first few blocks
        for i, block in enumerate(character_blocks[:3]):
            print(f"\n🔍 Character Block {i+1}:")
            
            # Check for name
            name_match = re.search(r'<h4 class="name">([^<]+)</h4>', block)
            if name_match:
                print(f"  - Name: {name_match.group(1).strip()}")
            
            # Check for dialogue
            dialogue_match = re.search(r'<p class="serif"[^>]*>([^<]+)</p>', block)
            if dialogue_match:
                print(f"  - Dialogue found: Yes")
            else:
                print(f"  - Dialogue found: No")
            
            # Check for images
            img_matches = re.findall(r'<img[^>]+src="([^"]+)"', block)
            print(f"  - Images found: {len(img_matches)}")
            for img in img_matches:
                print(f"    - {img}")
            
            # Check for audio
            audio_matches = re.findall(r'data-src="([^"]+\.mp3)"', block)
            print(f"  - Audio files found: {len(audio_matches)}")
            for audio in audio_matches:
                print(f"    - {audio}")
        
        # Check for MP3 files
        mp3_links = re.findall(r'data-src="([^"]*\.mp3)"', content)
        print(f"\n🎵 Total MP3 files found: {len(mp3_links)}")
        
        # Check for WEBP files
        webp_links = re.findall(r'src="([^"]*\.webp)"', content)
        print(f"🖼️ Total WEBP files found: {len(webp_links)}")
        
        # Check if there are any new HTML patterns
        print(f"\n🔍 HTML Structure Analysis:")
        
        # Look for different character block patterns
        alternative_blocks = re.findall(
            r'<li[^>]*class="[^"]*item[^"]*"[^>]*>(.*?)</li>',
            content,
            re.DOTALL
        )
        print(f"  - Alternative character blocks: {len(alternative_blocks)}")
        
        # Check for different name patterns
        all_names = re.findall(r'<h[1-6][^>]*class="[^"]*name[^"]*"[^>]*>([^<]+)</h[1-6]>', content)
        print(f"  - Total names found: {len(all_names)}")
        
        browser.close()

if __name__ == "__main__":
    analyze_website_changes()
