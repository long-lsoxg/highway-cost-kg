#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
百度 OCR 识别 - 公路预算定额 PDF
使用百度智能云 OCR API（通用文字识别）

API 文档：https://cloud.baidu.com/doc/OCR/index.html
免费额度：500 次/天
"""

import fitz
import os
import re
import csv
import json
import time
import base64
import requests
from datetime import datetime

# ========== 配置 ==========
# 百度智能云 OCR API 配置
# 获取方式：https://console.bce.baidu.com/ai/
# 1. 创建应用
# 2. 获取 API Key 和 Secret Key
API_KEY = "你的 API_KEY"
SECRET_KEY = "你的 SECRET_KEY"

# OCR API 端点
OCR_URL = "https://aip.baidubce.com/rest/2.0/ocr/v1/general_basic"
TOKEN_URL = "https://aip.baidubce.com/oauth/2.0/token"

# 文件路径
RAW_DIR = "/home/admin/.openclaw/workspace/highway-cost-kg/data/raw"
OUTPUT_DIR = "/home/admin/.openclaw/workspace/highway-cost-kg/data/processed"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 定额编号模式
QUOTA_PATTERN = re.compile(r'(\d+-\d+-\d+)')
# =========================


def get_access_token():
    """获取百度 OCR 访问令牌"""
    params = {
        "grant_type": "client_credentials",
        "client_id": API_KEY,
        "client_secret": SECRET_KEY
    }
    
    try:
        response = requests.post(TOKEN_URL, params=params)
        result = response.json()
        
        if "access_token" in result:
            return result["access_token"]
        else:
            print(f"❌ 获取 Token 失败：{result}")
            return None
    except Exception as e:
        print(f"❌ 网络错误：{e}")
        return None


def ocr_image_base64(img_base64, access_token):
    """对 base64 图片进行 OCR 识别"""
    url = f"{OCR_URL}?access_token={access_token}"
    
    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    data = {
        "image": img_base64,
        "language_type": "CHN_ENG",  # 中英文混合
        "detect_direction": "false",
        "detect_language": "false",
        "probability": "false"
    }
    
    try:
        response = requests.post(url, headers=headers, data=data)
        result = response.json()
        
        if "words_result" in result:
            words = [item["words"] for item in result["words_result"]]
            return words
        else:
            print(f"   OCR 失败：{result}")
            return []
    except Exception as e:
        print(f"   网络错误：{e}")
        return []


def extract_quotas_from_lines(lines, page_num):
    """从 OCR 结果中提取定额记录"""
    quotas = []
    current_quota = None
    
    for line in lines:
        # 尝试匹配定额编号
        match = QUOTA_PATTERN.search(line)
        if match:
            # 保存上一条
            if current_quota:
                quotas.append(current_quota)
            
            # 开始新定额
            quota_code = match.group(1)
            # 提取定额名称（编号后面的文字）
            name_start = match.end()
            quota_name = line[name_start:name_start+60].strip()
            
            current_quota = {
                'quota_code': quota_code,
                'quota_name': quota_name,
                'page': page_num,
                'raw_line': line,
                'unit': '',
                'base_price': ''
            }
        elif current_quota and len(line) > 5:
            # 补充信息（单位、价格等）
            if not current_quota['unit'] and any(u in line for u in ['m³', 'm2', '100m', 't', 'km', '㎡']):
                current_quota['unit'] = line[:20].strip()
            if not current_quota['base_price']:
                # 尝试提取数字（价格）
                prices = re.findall(r'[\d,]+\.?\d*', line)
                if prices:
                    current_quota['base_price'] = prices[0].replace(',', '')
    
    if current_quota:
        quotas.append(current_quota)
    
    return quotas


def process_pdf(pdf_path, access_token):
    """处理单个 PDF 文件"""
    print(f"\n📖 处理：{os.path.basename(pdf_path)}")
    
    doc = fitz.open(pdf_path)
    all_quotas = []
    
    # 跳过封面和目录（前 15 页）
    start_page = 15
    
    for page_num in range(start_page, len(doc)):
        if page_num % 50 == 0:
            print(f"   进度：{page_num - start_page}/{len(doc) - start_page} 页 ({(page_num - start_page) / (len(doc) - start_page) * 100:.1f}%)")
        
        page = doc[page_num]
        
        # 渲染为图片（2 倍缩放）
        mat = fitz.Matrix(2, 2)
        pix = page.get_pixmap(matrix=mat)
        
        # 转为 PNG 格式
        img_data = pix.tobytes("png")
        img_base64 = base64.b64encode(img_data).decode('utf-8')
        
        # OCR 识别
        lines = ocr_image_base64(img_base64, access_token)
        
        # 提取定额
        quotas = extract_quotas_from_lines(lines, page_num + 1)
        all_quotas.extend(quotas)
        
        # 清理
        del img_data
        del img_base64
        
        # 避免频率限制（百度免费额度 500 次/天）
        # 每页暂停 0.5 秒
        time.sleep(0.5)
    
    doc.close()
    return all_quotas


def save_quotas(quotas, output_path):
    """保存定额为 CSV"""
    with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=['quota_code', 'quota_name', 'unit', 'base_price', 'page', 'raw_line'])
        writer.writeheader()
        writer.writerows(quotas)
    print(f"✅ 保存 {len(quotas)} 条定额到：{output_path}")


def main():
    print("=" * 70)
    print("🚀 百度 OCR 识别 - 公路预算定额")
    print("=" * 70)
    print(f"\n⏰ 开始时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 检查配置
    if API_KEY == "你的 API_KEY" or SECRET_KEY == "你的 SECRET_KEY":
        print("\n❌ 请先配置百度 OCR API 密钥")
        print("\n获取方式:")
        print("1. 访问：https://console.bce.baidu.com/ai/")
        print("2. 登录/注册百度账号")
        print("3. 创建文字识别应用")
        print("4. 获取 API Key 和 Secret Key")
        print("5. 填入脚本中的 API_KEY 和 SECRET_KEY")
        return
    
    # 获取访问令牌
    print("\n🔑 获取访问令牌...")
    access_token = get_access_token()
    
    if not access_token:
        print("❌ 获取令牌失败，请检查 API_KEY 和 SECRET_KEY")
        return
    
    print("✅ 令牌获取成功")
    
    # 查找 PDF 文件
    pdf_files = [f for f in os.listdir(RAW_DIR) if f.endswith('.pdf')]
    if not pdf_files:
        print(f"❌ 未找到 PDF 文件：{RAW_DIR}")
        return
    
    print(f"📁 找到 {len(pdf_files)} 个 PDF 文件")
    
    # 处理每个 PDF
    all_quotas = []
    for pdf_name in sorted(pdf_files):
        pdf_path = os.path.join(RAW_DIR, pdf_name)
        quotas = process_pdf(pdf_path, access_token)
        print(f"   ✅ {pdf_name}: {len(quotas)} 条定额")
        all_quotas.extend(quotas)
    
    # 保存结果
    output_path = os.path.join(OUTPUT_DIR, "quotas_baidu_ocr.csv")
    save_quotas(all_quotas, output_path)
    
    print("\n" + "=" * 70)
    print(f"⏰ 结束时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📊 总计：{len(all_quotas)} 条定额")
    print("=" * 70)
    
    # 预览
    if all_quotas:
        print("\n📋 前 10 条定额预览:")
        for q in all_quotas[:10]:
            print(f"   {q['quota_code']} | {q['quota_name'][:30]} | {q['unit']} | {q['base_price']}")


if __name__ == "__main__":
    main()
