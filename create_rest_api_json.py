import json
from playwright.sync_api import sync_playwright
import re
from datetime import datetime

def create_rest_api_json():
    """创建专门为REST API设计的JSON文件"""

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto("https://10th.fate-go.jp/")
        page.wait_for_timeout(10000)
        page.wait_for_load_state('networkidle')

        content = page.content()

        # 提取所有MP3文件
        mp3_links = re.findall(r'data-src="([^"]*\.mp3)"', content)
        mp3_resources = [f"https://10th.fate-go.jp{link}" if link.startswith('/') else link for link in mp3_links]

        # 提取所有可见WEBP文件
        webp_links = re.findall(r'src="([^"]*\.webp)"', content)
        webp_resources = [f"https://10th.fate-go.jp{link}" if link.startswith('/') else link for link in webp_links]

        # 提取角色和地区数据
        characters_data = extract_characters_with_resources(content)

        # 添加隐藏的主图资源
        hidden_images = add_hidden_main_images(page)

        browser.close()

        # 创建REST API结构
        api_structure = {
            "api_info": {
                "name": "Fate/Grand Order 10th Anniversary API",
                "version": "1.0.0",
                "description": "REST API for FGO 10th Anniversary resources",
                "base_url": "https://api.fate10th.example.com",
                "generated_at": datetime.now().isoformat(),
                "data_source": "https://10th.fate-go.jp/"
            },
            "endpoints": {
                "characters": {
                    "get_all": "GET /api/v1/characters",
                    "get_by_id": "GET /api/v1/characters/{character_id}",
                    "get_by_region": "GET /api/v1/regions/{region_id}/characters",
                    "search": "GET /api/v1/characters/search?q={query}"
                },
                "resources": {
                    "audio": "GET /api/v1/resources/audio",
                    "images": "GET /api/v1/resources/images",
                    "download": "GET /api/v1/download/{resource_id}"
                },
                "regions": {
                    "get_all": "GET /api/v1/regions",
                    "get_by_id": "GET /api/v1/regions/{region_id}"
                }
            },
            "data": {
                "area_mappings": get_all_area_mappings(),
                "characters": characters_data,
                "resources": {
                    "audio_files": {
                        "count": len(mp3_resources),
                        "items": [
                            {
                                "id": f"audio_{i+1:03d}",
                                "filename": url.split('/')[-1],
                                "url": url,
                                "type": "audio/mpeg",
                                "region": extract_region_from_url(url),
                                "area": extract_area_from_url(url)
                            }
                            for i, url in enumerate(mp3_resources)
                        ]
                    },
                    "visible_images": {
                        "count": len(webp_resources),
                        "items": [
                            {
                                "id": f"img_{i+1:03d}",
                                "filename": url.split('/')[-1],
                                "url": url,
                                "type": "image/webp",
                                "category": "thumbnail" if "thumb" in url else "main",
                                "region": extract_region_from_url(url),
                                "area": extract_area_from_url(url)
                            }
                            for i, url in enumerate(webp_resources)
                        ]
                    },
                    "hidden_main_images": {
                        "count": len(hidden_images),
                        "items": [
                            {
                                "id": f"hidden_{i+1:03d}",
                                "filename": url.split('/')[-1],
                                "url": url,
                                "type": "image/webp",
                                "category": "main_hidden",
                                "region": extract_region_from_url(url),
                                "area": extract_area_from_url(url)
                            }
                            for i, url in enumerate(hidden_images)
                        ]
                    }
                },
                "statistics": {
                    "total_characters": len(characters_data),
                    "total_audio_files": len(mp3_resources),
                    "total_visible_images": len(webp_resources),
                    "total_hidden_images": len(hidden_images),
                    "regions_count": len(set(extract_region_from_url(url) for url in mp3_resources if extract_region_from_url(url))),
                    "areas_count": len(set(extract_area_from_url(url) for url in mp3_resources if extract_area_from_url(url)))
                }
            }
        }

        return api_structure

def extract_characters_with_resources(content):
    """提取角色信息及其相关资源"""
    characters = []

    # 提取角色信息
    character_blocks = re.findall(
        r'<li class="l-archive_block__singleitem"[^>]*>(.*?)</li>',
        content,
        re.DOTALL
    )

    for i, block in enumerate(character_blocks):
        # 角色名称
        name_match = re.search(r'<h4 class="name">([^<]+)</h4>', block)
        if not name_match:
            continue

        character_name = name_match.group(1).strip()

        # 台词
        dialogue_match = re.search(r'<p class="serif"[^>]*>([^<]+)</p>', block)
        dialogue = dialogue_match.group(1).strip() if dialogue_match else ""

        # 缩略图
        thumb_match = re.search(r'<img[^>]+src="([^"]+\.webp)"', block)
        thumbnail = f"https://10th.fate-go.jp{thumb_match.group(1)}" if thumb_match and thumb_match.group(1).startswith('/') else thumb_match.group(1) if thumb_match else None

        # 音频文件
        audio_matches = re.findall(r'data-src="([^"]+\.mp3)"', block)
        audio_files = [f"https://10th.fate-go.jp{audio}" if audio.startswith('/') else audio for audio in audio_matches]

        # 确定地区和区域
        region = extract_region_from_url(thumbnail) if thumbnail else None
        area = extract_area_from_url(thumbnail) if thumbnail else None

        # 生成正确的主图URL，匹配缩略图编号
        main_image = None
        if region and area and thumbnail:
            # 提取缩略图编号
            thumb_match = re.search(r'ph_thumb_(\d+)\.webp', thumbnail)
            if thumb_match:
                thumb_num = thumb_match.group(1)
                main_image = f"https://10th.fate-go.jp/assets/img/top/area/{region}/{area}/ph_main_{thumb_num}.webp"

        character = {
            "id": f"char_{i+1:03d}",
            "name": character_name,
            "dialogue": dialogue,
            "region": region,
            "area": area,
            "area_jp": get_area_japanese_name(area) if area else None,
            "resources": {
                "thumbnail": thumbnail,
                "audio_files": audio_files,
                "main_image": main_image
            },
            "metadata": {
                "audio_count": len(audio_files),
                "is_dual_character": len(audio_files) > 1
            }
        }

        characters.append(character)

    return characters

def add_hidden_main_images(page):
    """添加隐藏的主图资源"""
    # Define areas by region based on current website structure
    kanto_areas = ['ibaraki', 'tochigi', 'gunma', 'saitama', 'chiba', 'tokyo', 'kanagawa', 'yamanashi', 'nagano']
    chubu_areas = ['niigata', 'toyama', 'ishikawa', 'fukui', 'gifu', 'shizuoka', 'aichi']
    kansai_areas = ['mie', 'shiga', 'kyoto', 'osaka', 'hyogo', 'nara', 'wakayama']
    chugoku_areas = ['tottori', 'shimane', 'okayama', 'hiroshima', 'yamaguchi', 'tokushima', 'kagawa', 'ehime', 'kochi']
    kyushu_areas = ['fukuoka', 'saga', 'nagasaki', 'kumamoto', 'oita', 'miyazaki', 'kagoshima', 'okinawa']

    regions = [
        ('kanto', kanto_areas),
        ('chubu', chubu_areas),
        ('kansai', kansai_areas),
        ('chugoku', chugoku_areas),
        ('kyushu', kyushu_areas)
    ]

    hidden_images = []

    for region, areas in regions:
        for area in areas:
            test_url = f"https://10th.fate-go.jp/assets/img/top/area/{region}/{area}/ph_main_1.webp"
            try:
                result = page.evaluate(f"""
                    fetch('{test_url}', {{ method: 'HEAD' }})
                        .then(response => response.ok)
                        .catch(() => false)
                """)
                if result:
                    hidden_images.append(test_url)
            except:
                pass

    return hidden_images

def extract_region_from_url(url):
    """从URL提取地区信息"""
    if not url:
        return None
    parts = url.split('/')
    if len(parts) >= 7 and 'area' in parts:
        area_index = parts.index('area')
        if area_index + 1 < len(parts):
            return parts[area_index + 1]
    return None

def extract_area_from_url(url):
    """从URL提取区域信息"""
    if not url:
        return None
    parts = url.split('/')
    if len(parts) >= 8 and 'area' in parts:
        area_index = parts.index('area')
        if area_index + 2 < len(parts):
            return parts[area_index + 2]
    return None

def get_all_area_mappings():
    """Get all area name mappings"""
    return {
        # Kanto region (関東)
        'ibaraki': '茨城', 'tochigi': '栃木', 'gunma': '群馬', 'saitama': '埼玉',
        'chiba': '千葉', 'tokyo': '東京', 'kanagawa': '神奈川', 'yamanashi': '山梨',
        'nagano': '長野',

        # Chubu region (中部)
        'niigata': '新潟', 'toyama': '富山', 'ishikawa': '石川', 'fukui': '福井',
        'gifu': '岐阜', 'shizuoka': '静岡', 'aichi': '愛知',

        # Kansai region (関西)
        'mie': '三重', 'shiga': '滋賀', 'kyoto': '京都', 'osaka': '大阪',
        'hyogo': '兵庫', 'nara': '奈良', 'wakayama': '和歌山',

        # Chugoku region (中国) + Shikoku region (四国)
        'tottori': '鳥取', 'shimane': '島根', 'okayama': '岡山',
        'hiroshima': '広島', 'yamaguchi': '山口', 'tokushima': '徳島', 'kagawa': '香川',
        'ehime': '愛媛', 'kochi': '高知',

        # Kyushu region (九州)
        'fukuoka': '福岡', 'saga': '佐賀', 'nagasaki': '長崎', 'kumamoto': '熊本',
        'oita': '大分', 'miyazaki': '宮崎', 'kagoshima': '鹿児島', 'okinawa': '沖縄'
    }

def get_area_japanese_name(english_name):
    """英文地区名转日文"""
    name_map = get_all_area_mappings()
    return name_map.get(english_name, english_name)

def main():
    print("🚀 生成REST API专用JSON文件...")

    try:
        api_data = create_rest_api_json()

        # 保存API JSON文件
        with open("fate_go_rest_api.json", 'w', encoding='utf-8') as f:
            json.dump(api_data, f, ensure_ascii=False, indent=2)

        print("✅ REST API JSON文件已保存: fate_go_rest_api.json")

        # 统计信息
        stats = api_data['data']['statistics']
        print(f"\n📊 API数据统计:")
        print(f"  - 角色总数: {stats['total_characters']}")
        print(f"  - 音频文件: {stats['total_audio_files']}")
        print(f"  - 可见图片: {stats['total_visible_images']}")
        print(f"  - 隐藏图片: {stats['total_hidden_images']}")
        print(f"  - 地区数量: {stats['regions_count']}")
        print(f"  - 区域数量: {stats['areas_count']}")

        print(f"\n🔗 API端点示例:")
        for category, endpoints in api_data['endpoints'].items():
            print(f"  {category.upper()}:")
            for name, endpoint in endpoints.items():
                print(f"    - {endpoint}")

    except Exception as e:
        print(f"❌ 生成失败: {str(e)}")

if __name__ == "__main__":
    main()
