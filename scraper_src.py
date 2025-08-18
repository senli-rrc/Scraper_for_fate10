from playwright.sync_api import sync_playwright
import re

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto("https://10th.fate-go.jp/")
    page.wait_for_timeout(10000)  # Wait for content to load
    page.wait_for_load_state('networkidle')  # Wait for dynamic content

    content = page.content()

    # Find all .mp3 URLs in data-src attributes (the correct pattern)
    mp3_links = re.findall(r'data-src="([^"]*\.mp3)"', content)

    print(f"Found {len(mp3_links)} MP3 links:")
    for link in mp3_links:
        # Convert relative URLs to absolute URLs
        if link.startswith('/'):
            full_url = f"https://10th.fate-go.jp{link}"
        else:
            full_url = link
        print(full_url)

    # Find all .webp URLs in src attributes (not data-src like MP3s)
    webp_links = re.findall(r'src="([^"]*ph_main_[^"]*\.webp)"', content)

    print(f"\nFound {len(webp_links)} ph_main WEBP links:")
    for link in webp_links:
        # Convert relative URLs to absolute URLs
        if link.startswith('/'):
            full_url = f"https://10th.fate-go.jp{link}"
        else:
            full_url = link
        print(full_url)

    # Download all found WEBP files
    for link in webp_links:
        # Convert relative URLs to absolute URLs
        if link.startswith('/'):
            full_url = f"https://10th.fate-go.jp{link}"
        else:
            full_url = link
        print(f"Downloading {full_url}...")



    # # Let's also check what Nagano WEBP files actually exist
    # nagano_webp_links = re.findall(r'src="([^"]*nagano[^"]*\.webp)"', content)
    # print(f"\nFound {len(nagano_webp_links)} Nagano WEBP files:")
    # for link in nagano_webp_links:
    #     if link.startswith('/'):
    #         full_url = f"https://10th.fate-go.jp{link}"
    #     else:
    #         full_url = link
    #     print(full_url)

    # # Test if the specific Nagano ph_main_1.webp file exists using a different method
    # missing_nagano_url = "https://10th.fate-go.jp/assets/img/top/area/kanto/nagano/ph_main_1.webp"
    # print(f"\nTesting if Nagano ph_main_1.webp exists: {missing_nagano_url}")

    # # Use page.evaluate to make a fetch request instead of navigation
    # try:
    #     result = page.evaluate(f"""
    #         fetch('{missing_nagano_url}', {{ method: 'HEAD' }})
    #             .then(response => ({{ status: response.status, ok: response.ok }}))
    #             .catch(error => ({{ error: error.message }}))
    #     """)

    #     if result.get('ok'):
    #         print(f"✅ Nagano ph_main_1.webp exists! (HTTP {result['status']})")
    #         print("   File is downloadable but not referenced in the page HTML")
    #     else:
    #         print(f"❌ Nagano ph_main_1.webp check failed (HTTP {result.get('status', 'unknown')})")
    #         if 'error' in result:
    #             print(f"   Error: {result['error']}")
    # except Exception as e:
    #     print(f"❌ Could not test Nagano ph_main_1.webp (Error: {str(e)})")

    # # Let's also test if other area ph_main_1.webp files exist
    # areas_to_test = ['chiba', 'tokyo', 'ibaraki', 'tochigi', 'gunma', 'saitama', 'kanagawa', 'yamanashi']
    # print(f"\nTesting ph_main_1.webp files for other areas:")

    # for area in areas_to_test:
    #     test_url = f"https://10th.fate-go.jp/assets/img/top/area/kanto/{area}/ph_main_1.webp"
    #     try:
    #         result = page.evaluate(f"""
    #             fetch('{test_url}', {{ method: 'HEAD' }})
    #                 .then(response => ({{ status: response.status, ok: response.ok }}))
    #                 .catch(error => ({{ error: error.message }}))
    #         """)

    #         if result.get('ok'):
    #             print(f"✅ {area}: ph_main_1.webp exists! (HTTP {result['status']})")
    #         else:
    #             print(f"❌ {area}: ph_main_1.webp not found (HTTP {result.get('status', 'unknown')})")
    #     except Exception as e:
    #         print(f"❌ {area}: Could not test ph_main_1.webp (Error: {str(e)})")

    browser.close()
