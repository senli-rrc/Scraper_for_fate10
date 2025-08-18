import json
from playwright.sync_api import sync_playwright
import re
from urllib.parse import urljoin, urlparse
import os

def extract_resources_from_website():
    """分析网站并提取资源，生成REST API友好的JSON文件"""

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto("https://10th.fate-go.jp/")
        page.wait_for_timeout(10000)
        page.wait_for_load_state('networkidle')

        content = page.content()

        # 提取所有MP3音频文件
        mp3_links = re.findall(r'data-src="([^"]*\.mp3)"', content)
        mp3_resources = []
        for link in mp3_links:
            if link.startswith('/'):
                full_url = f"https://10th.fate-go.jp{link}"
            else:
                full_url = link
            mp3_resources.append(full_url)

        # 提取所有WEBP图片文件
        webp_links = re.findall(r'src="([^"]*\.webp)"', content)
        webp_resources = []
        for link in webp_links:
            if link.startswith('/'):
                full_url = f"https://10th.fate-go.jp{link}"
            else:
                full_url = link
            webp_resources.append(full_url)

        # 测试并添加隐藏的ph_main_1.webp文件
        areas = ['ibaraki', 'tochigi', 'gunma', 'saitama', 'chiba', 'tokyo', 'kanagawa', 'yamanashi', 'nagano']
        hidden_main_images = []

        print("检测隐藏的主图文件...")
        for area in areas:
            test_url = f"https://10th.fate-go.jp/assets/img/top/area/kanto/{area}/ph_main_1.webp"
            try:
                result = page.evaluate(f"""
                    fetch('{test_url}', {{ method: 'HEAD' }})
                        .then(response => ({{ status: response.status, ok: response.ok }}))
                        .catch(error => ({{ error: error.message }}))
                """)

                if result.get('ok'):
                    hidden_main_images.append(test_url)
                    print(f"✅ 发现隐藏图片: {area}/ph_main_1.webp")
            except Exception as e:
                print(f"❌ 检测失败 {area}: {str(e)}")

        # 解析HTML结构中的地区信息
        regions_data = extract_regions_from_html(content, mp3_resources, webp_resources, hidden_main_images)

        browser.close()

        # 生成API友好的JSON结构
        api_data = {
            "metadata": {
                "website": "https://10th.fate-go.jp/",
                "title": "Fate/Grand Order 10周年记念全国縦断広告 OVER THE SAME SKY",
                "extracted_at": "2025-08-16",
                "total_resources": {
                    "audio_files": len(mp3_resources),
                    "visible_images": len(webp_resources),
                    "hidden_main_images": len(hidden_main_images),
                    "total_regions": len(regions_data)
                }
            },
            "regions": regions_data,
            "resources": {
                "audio": {
                    "total_count": len(mp3_resources),
                    "files": mp3_resources
                },
                "images": {
                    "visible": {
                        "total_count": len(webp_resources),
                        "files": webp_resources
                    },
                    "hidden_main_images": {
                        "total_count": len(hidden_main_images),
                        "files": hidden_main_images
                    }
                }
            },
            "api_endpoints": {
                "get_all_regions": "/api/regions",
                "get_region_by_name": "/api/regions/{region_name}",
                "get_audio_files": "/api/resources/audio",
                "get_images": "/api/resources/images",
                "download_resource": "/api/download/{resource_type}/{filename}"
            }
        }

        return api_data

def extract_regions_from_html(content, mp3_resources, webp_resources, hidden_main_images):
    """从HTML中提取地区信息和相关资源"""
    regions = []

    # 提取地区块信息
    region_blocks = re.findall(r'<article class="l-archive_block"[^>]*>(.*?)</article>', content, re.DOTALL)

    for block in region_blocks:
        # 提取地区名称
        region_name_match = re.search(r'<span class="name">([^<]+)</span>', block)
        if not region_name_match:
            continue

        region_name = region_name_match.group(1)

        # 提取日期
        date_match = re.search(r'<span class="date">([^<]+)</span>', block)
        date = date_match.group(1) if date_match else ""

        # 提取子地区信息
        sub_regions = []
        sub_region_blocks = re.findall(r'<li class="l-archive_block__item"[^>]*>(.*?)</li>', block, re.DOTALL)

        for sub_block in sub_region_blocks:
            # 提取子地区名称
            sub_name_match = re.search(r'<h5 class="l-archive_block__item__head">([^<]+)</h5>', sub_block)
            if not sub_name_match:
                continue

            sub_region_name = sub_name_match.group(1)

            # 提取角色信息
            characters = []
            character_blocks = re.findall(r'<li class="l-archive_block__item__ch"[^>]*>(.*?)</li>', sub_block, re.DOTALL)

            for char_block in character_blocks:
                char_name_match = re.search(r'<p class="name">([^<]+)</p>', char_block)
                thumb_img_match = re.search(r'src="([^"]*\.webp)"', char_block)

                if char_name_match:
                    character = {
                        "name": char_name_match.group(1),
                        "thumbnail": f"https://10th.fate-go.jp{thumb_img_match.group(1)}" if thumb_img_match and thumb_img_match.group(1).startswith('/') else thumb_img_match.group(1) if thumb_img_match else None
                    }
                    characters.append(character)

            # 查找相关的音频和图片资源
            sub_region_lower = sub_region_name.lower()
            related_audio = [url for url in mp3_resources if sub_region_lower in url.lower()]
            related_images = [url for url in webp_resources if sub_region_lower in url.lower()]
            related_hidden = [url for url in hidden_main_images if sub_region_lower in url.lower()]

            sub_region_data = {
                "name": sub_region_name,
                "characters": characters,
                "resources": {
                    "audio": related_audio,
                    "thumbnail_images": related_images,
                    "main_image": related_hidden[0] if related_hidden else None
                }
            }
            sub_regions.append(sub_region_data)

        region_data = {
            "region_name": region_name,
            "date": date,
            "sub_regions": sub_regions,
            "total_characters": sum(len(sr["characters"]) for sr in sub_regions),
            "total_audio_files": sum(len(sr["resources"]["audio"]) for sr in sub_regions)
        }
        regions.append(region_data)

    return regions

def save_json_file(data, filename="fate_go_resources.json"):
    """保存JSON数据到文件"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✅ JSON文件已保存: {filename}")

def main():
    print("🔍 开始分析 https://10th.fate-go.jp/ 网站...")

    try:
        # 提取网站资源
        api_data = extract_resources_from_website()

        # 保存JSON文件
        save_json_file(api_data)

        # 打印统计信息
        print("\n📊 提取统计:")
        print(f"  - 音频文件: {api_data['metadata']['total_resources']['audio_files']} 个")
        print(f"  - 可见图片: {api_data['metadata']['total_resources']['visible_images']} 个")
        print(f"  - 隐藏主图: {api_data['metadata']['total_resources']['hidden_main_images']} 个")
        print(f"  - 地区数量: {api_data['metadata']['total_resources']['total_regions']} 个")

        print("\n✅ 分析完成！生成的JSON文件可用于REST API。")

    except Exception as e:
        print(f"❌ 分析失败: {str(e)}")

if __name__ == "__main__":
    main()
