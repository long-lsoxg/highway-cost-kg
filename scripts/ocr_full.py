#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
公路预算定额 PDF 全书 OCR 识别
输出：定额表 CSV + 清单表 CSV
"""

import fitz
import os
import re
import csv
import json
from datetime import datetime

# 尝试导入 OCR 库
OCR_ENGINE = None

try:
    import easyocr
    OCR_ENGINE = "easyocr"
    print("✅ 使用 EasyOCR")
except ImportError:
    pass

if not OCR_ENGINE:
    try:
        import pytesseract
        from PIL import Image
        OCR_ENGINE = "pytesseract"
        print("✅ 使用 Pytesseract")
    except ImportError:
        pass

if not OCR_ENGINE:
    print("❌ 未找到可用的 OCR 引擎")
    print("请运行：uv pip install easyocr 或 uv pip install pytesseract pillow")
    exit(1)

# 配置
RAW_DIR = "/home/admin/.openclaw/workspace/highway-cost-kg/data/raw"
OUTPUT_DIR = "/home/admin/.openclaw/workspace/highway-cost-kg/data/processed"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 定额编号模式
QUOTA_PATTERN = re.compile(r'(\d+-\d+-\d+)')

def init_ocr():
    """初始化 OCR 引擎"""
    if OCR_ENGINE == "easyocr":
        return easyocr.Reader(['ch_sim', 'en'], gpu=False, verbose=False)
    return None

def ocr_page(img_path, ocr_reader=None):
    """对单页图片进行 OCR"""
    if OCR_ENGINE == "easyocr" and ocr_reader:
        result = ocr_reader.readtext(img_path, detail=1)
        lines = [item[1] for item in result if len(item[1]) > 1]
        return lines
    elif OCR_ENGINE == "pytesseract":
        from PIL import Image
        text = pytesseract.image_to_string(Image.open(img_path), lang='chi_sim+eng')
        return [l.strip() for l in text.split('\n') if l.strip()]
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
            quota_name = line[name_start:name_start+50].strip()
            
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
            if not current_quota['unit'] and any(u in line for u in ['m³', 'm2', '100m', 't', 'km']):
                current_quota['unit'] = line[:20].strip()
            if not current_quota['base_price']:
                # 尝试提取数字（价格）
                prices = re.findall(r'[\d,]+\.?\d*', line)
                if prices:
                    current_quota['base_price'] = prices[0].replace(',', '')
    
    if current_quota:
        quotas.append(current_quota)
    
    return quotas

def process_pdf(pdf_path, ocr_reader=None):
    """处理单个 PDF 文件"""
    print(f"\n📖 处理：{os.path.basename(pdf_path)}")
    
    doc = fitz.open(pdf_path)
    all_quotas = []
    
    # 跳过封面和目录（前 15 页）
    start_page = 15
    
    for page_num in range(start_page, len(doc)):
        if page_num % 50 == 0:
            print(f"   进度：{page_num - start_page}/{len(doc) - start_page} 页")
        
        page = doc[page_num]
        
        # 渲染为图片（2 倍缩放）
        mat = fitz.Matrix(2, 2)
        pix = page.get_pixmap(matrix=mat)
        
        # 保存临时图片
        img_path = f"/tmp/ocr_page_{page_num}.png"
        pix.save(img_path)
        
        # OCR 识别
        lines = ocr_page(img_path, ocr_reader)
        
        # 提取定额
        quotas = extract_quotas_from_lines(lines, page_num + 1)
        all_quotas.extend(quotas)
        
        # 清理临时文件
        try:
            os.remove(img_path)
        except:
            pass
    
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
    print("🚀 公路预算定额 OCR 识别")
    print("=" * 70)
    print(f"\n⏰ 开始时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🔧 OCR 引擎：{OCR_ENGINE}")
    
    # 初始化 OCR
    print("\n🔧 初始化 OCR...")
    ocr_reader = init_ocr()
    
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
        quotas = process_pdf(pdf_path, ocr_reader)
        print(f"   ✅ {pdf_name}: {len(quotas)} 条定额")
        all_quotas.extend(quotas)
    
    # 保存结果
    output_path = os.path.join(OUTPUT_DIR, "quotas_ocr.csv")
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
