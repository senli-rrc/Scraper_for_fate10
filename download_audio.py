import os
import requests
from urllib.parse import urlparse
import time

def download_audio_file(url, folder_path):
    """Download a single audio file from URL to the specified folder"""
    try:
        # Parse the URL to get the filename
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)

        # Create the full path for the file
        file_path = os.path.join(folder_path, filename)

        # Skip if file already exists
        if os.path.exists(file_path):
            print(f"✅ Skipped (already exists): {filename}")
            return True

        # Make the request
        response = requests.get(url, stream=True)
        response.raise_for_status()

        # Write the file
        with open(file_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        print(f"✅ Downloaded: {filename}")
        return True

    except Exception as e:
        print(f"❌ Failed to download {url}: {str(e)}")
        return False

def main():
    # List of MP3 URLs to download
    mp3_urls = [
        "https://10th.fate-go.jp/assets/img/top/area/kanto/ibaraki/voice_1_cn4578ig.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/ibaraki/voice_2_ojcy3mwz.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/tochigi/voice_1_h127fvux.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/tochigi/voice_2_b1eymfcj.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/gunma/voice_1_m6ubjur2.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/gunma/voice_2_7q5nwqwb.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/saitama/voice_1_wug0qwrd.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/saitama/voice_2_45xbszx0.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/chiba/voice_1_i3eqmtxo.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/chiba/voice_2_kamzawus.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/tokyo/voice_1_766nhabe.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/tokyo/voice_2_poymivji.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/kanagawa/voice_1_nmxpit3r.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/kanagawa/voice_2_26vfy0vw.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/yamanashi/voice_1-1_hc70s27g.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/yamanashi/voice_1-2_cb6osldu.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/yamanashi/voice_2-1_jyb6h7bh.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/yamanashi/voice_2-2_ca9sv5ao.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/nagano/voice_1_3swac6uh.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/kanto/nagano/voice_2_f5irz2bc.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/chugoku/tottori/voice_1_2gexboy1.mp3",
        "https://10th.fate-go.jp/assets/img/top/area/chugoku/tottori/voice_2_gcxb6qon.mp3"
    ]

    # Create download folder
    download_folder = "downloaded_audio"
    os.makedirs(download_folder, exist_ok=True)

    print(f"📁 Download folder: {os.path.abspath(download_folder)}")
    print(f"🎵 Starting download of {len(mp3_urls)} audio files...\n")

    # Download each file
    successful_downloads = 0
    failed_downloads = 0

    for i, url in enumerate(mp3_urls, 1):
        print(f"[{i}/{len(mp3_urls)}] Downloading: {os.path.basename(urlparse(url).path)}")

        if download_audio_file(url, download_folder):
            successful_downloads += 1
        else:
            failed_downloads += 1

        # Small delay to be respectful to the server
        time.sleep(0.5)

    # Summary
    print(f"\n📊 Download Summary:")
    print(f"✅ Successful: {successful_downloads}")
    print(f"❌ Failed: {failed_downloads}")
    print(f"📁 Files saved to: {os.path.abspath(download_folder)}")

if __name__ == "__main__":
    main()
