import json
from playwright.sync_api import sync_playwright
import re
from urllib.parse import urljoin, urlparse
import os

def extract_detailed_resources():
    """提取更详细的资源信息，包括角色和语音匹配"""

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto("https://10th.fate-go.jp/")
        page.wait_for_timeout(10000)
        page.wait_for_load_state('networkidle')

        content = page.content()

        # 解析详细的地区和角色信息
        detailed_regions = extract_detailed_regions(content)

        # 添加隐藏主图
        areas = ['ibaraki', 'tochigi', 'gunma', 'saitama', 'chiba', 'tokyo', 'kanagawa', 'yamanashi', 'nagano']

        for region in detailed_regions:
            for sub_region in region.get('sub_regions', []):
                area_name_en = get_area_english_name(sub_region['name'])
                if area_name_en and area_name_en in areas:
                    main_image_url = f"https://10th.fate-go.jp/assets/img/top/area/kanto/{area_name_en}/ph_main_1.webp"
                    # 测试文件是否存在
                    try:
                        result = page.evaluate(f"""
                            fetch('{main_image_url}', {{ method: 'HEAD' }})
                                .then(response => response.ok)
                                .catch(() => false)
                        """)
                        if result:
                            sub_region['resources']['main_image'] = main_image_url
                    except:
                        pass

        browser.close()

        # 生成详细的API数据
        detailed_api_data = {
            "metadata": {
                "website": "https://10th.fate-go.jp/",
                "title": "Fate/Grand Order 10th Anniversary - OVER THE SAME SKY",
                "description": "Fate/Grand Order 10周年記念全国縦断広告的完整资源数据",
                "extracted_at": "2025-08-16",
                "version": "2.0",
                "language": "jp/zh"
            },
            "summary": generate_summary(detailed_regions),
            "regions": detailed_regions,
            "api_documentation": {
                "endpoints": {
                    "GET /api/regions": "获取所有地区信息",
                    "GET /api/regions/{region_id}": "获取特定地区详情",
                    "GET /api/characters": "获取所有角色信息",
                    "GET /api/characters/{character_name}": "获取特定角色详情",
                    "GET /api/resources/audio": "获取所有音频资源",
                    "GET /api/resources/images": "获取所有图片资源",
                    "GET /api/download/{resource_type}/{filename}": "下载特定资源"
                },
                "response_format": "JSON",
                "authentication": "Not required",
                "rate_limit": "1000 requests per hour"
            }
        }

        return detailed_api_data

def extract_detailed_regions(content):
    """提取详细的地区信息"""
    regions = []

    # 使用更精确的正则表达式来提取单个项目
    single_items = re.findall(
        r'<li class="l-archive_block__singleitem"[^>]*data-v2="([^"]*)"[^>]*>(.*?)</li>',
        content,
        re.DOTALL
    )

    # 按地区组织数据
    region_data = {}

    for is_dual, item_content in single_items:
        # 提取角色名称
        name_match = re.search(r'<h4 class="name">([^<]+)</h4>', item_content)
        if not name_match:
            continue

        character_name = name_match.group(1).strip()

        # 提取台词
        dialogue_match = re.search(r'<p class="serif"[^>]*>([^<]+)</p>', item_content)
        dialogue = dialogue_match.group(1).strip() if dialogue_match else ""

        # 提取缩略图
        thumb_match = re.search(r'<img[^>]+src="([^"]+\.webp)"', item_content)
        thumbnail = f"https://10th.fate-go.jp{thumb_match.group(1)}" if thumb_match and thumb_match.group(1).startswith('/') else thumb_match.group(1) if thumb_match else None

        # 提取音频文件
        audio_matches = re.findall(r'data-src="([^"]+\.mp3)"', item_content)
        audio_files = [f"https://10th.fate-go.jp{audio}" if audio.startswith('/') else audio for audio in audio_matches]

        # 根据路径确定地区
        if thumbnail:
            path_parts = thumbnail.split('/')
            if len(path_parts) >= 8:
                region_type = path_parts[6]  # kanto, chugoku, etc.
                area_name = path_parts[7]    # ibaraki, chiba, etc.

                area_name_jp = get_area_japanese_name(area_name)

                if region_type not in region_data:
                    region_data[region_type] = {}
                if area_name_jp not in region_data[region_type]:
                    region_data[region_type][area_name_jp] = {
                        "area_id": area_name,
                        "area_name_jp": area_name_jp,
                        "characters": []
                    }

                character_data = {
                    "name": character_name,
                    "dialogue": dialogue,
                    "thumbnail": thumbnail,
                    "audio_files": audio_files,
                    "is_dual_character": is_dual == "1",
                    "resources": {
                        "main_image": f"https://10th.fate-go.jp/assets/img/top/area/{region_type}/{area_name}/ph_main_1.webp"
                    }
                }

                region_data[region_type][area_name_jp]["characters"].append(character_data)

    # 转换为最终格式
    for region_type, areas in region_data.items():
        region_name = "関東・甲信" if region_type == "kanto" else "中国・四国" if region_type == "chugoku" else region_type
        date = "6/29（日）・30（月）" if region_type == "kanto" else "7/27（日）・28（月）" if region_type == "chugoku" else ""

        region = {
            "region_id": region_type,
            "region_name": region_name,
            "date": date,
            "areas": list(areas.values()),
            "statistics": {
                "total_areas": len(areas),
                "total_characters": sum(len(area["characters"]) for area in areas.values()),
                "total_audio_files": sum(len(char["audio_files"]) for area in areas.values() for char in area["characters"])
            }
        }
        regions.append(region)

    return regions

def get_area_japanese_name(english_name):
    """将英文地区名转换为日文"""
    name_map = {
        'ibaraki': '茨城',
        'tochigi': '栃木',
        'gunma': '群馬',
        'saitama': '埼玉',
        'chiba': '千葉',
        'tokyo': '東京',
        'kanagawa': '神奈川',
        'yamanashi': '山梨',
        'nagano': '長野',
        'tottori': '鳥取',
        'shimane': '島根',
        'okayama': '岡山',
        'hiroshima': '広島',
        'yamaguchi': '山口',
        'tokushima': '徳島',
        'kagawa': '香川',
        'ehime': '愛媛',
        'kochi': '高知'
    }
    return name_map.get(english_name, english_name)

def get_area_english_name(japanese_name):
    """将日文地区名转换为英文"""
    name_map = {
        '茨城': 'ibaraki',
        '栃木': 'tochigi',
        '群馬': 'gunma',
        '埼玉': 'saitama',
        '千葉': 'chiba',
        '東京': 'tokyo',
        '神奈川': 'kanagawa',
        '山梨': 'yamanashi',
        '長野': 'nagano',
        '鳥取': 'tottori',
        '島根': 'shimane',
        '岡山': 'okayama',
        '広島': 'hiroshima',
        '山口': 'yamaguchi',
        '徳島': 'tokushima',
        '香川': 'kagawa',
        '愛媛': 'ehime',
        '高知': 'kochi'
    }
    return name_map.get(japanese_name)

def generate_summary(regions):
    """生成统计摘要"""
    total_areas = sum(len(region.get('areas', [])) for region in regions)
    total_characters = sum(region.get('statistics', {}).get('total_characters', 0) for region in regions)
    total_audio = sum(region.get('statistics', {}).get('total_audio_files', 0) for region in regions)

    return {
        "total_regions": len(regions),
        "total_areas": total_areas,
        "total_characters": total_characters,
        "total_audio_files": total_audio,
        "regions_breakdown": [
            {
                "region_name": region['region_name'],
                "areas_count": len(region.get('areas', [])),
                "characters_count": region.get('statistics', {}).get('total_characters', 0),
                "audio_files_count": region.get('statistics', {}).get('total_audio_files', 0)
            }
            for region in regions
        ]
    }

def main():
    print("🔍 生成详细的资源分析JSON...")

    try:
        # 提取详细数据
        detailed_data = extract_detailed_resources()

        # 保存详细JSON文件
        with open("fate_go_detailed_resources.json", 'w', encoding='utf-8') as f:
            json.dump(detailed_data, f, ensure_ascii=False, indent=2)

        print("✅ 详细JSON文件已保存: fate_go_detailed_resources.json")

        # 打印统计信息
        summary = detailed_data['summary']
        print(f"\n📊 详细统计:")
        print(f"  - 总地区数: {summary['total_regions']}")
        print(f"  - 总区域数: {summary['total_areas']}")
        print(f"  - 总角色数: {summary['total_characters']}")
        print(f"  - 总音频数: {summary['total_audio_files']}")

        print(f"\n🎯 各地区详情:")
        for region_info in summary['regions_breakdown']:
            print(f"  - {region_info['region_name']}: {region_info['areas_count']}区域, {region_info['characters_count']}角色, {region_info['audio_files_count']}音频")

    except Exception as e:
        print(f"❌ 生成失败: {str(e)}")

if __name__ == "__main__":
    main()
