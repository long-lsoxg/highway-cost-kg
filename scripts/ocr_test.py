#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
定额 PDF OCR 识别测试
识别第 1 章（路基工程）的定额表
"""

import fitz
import os
import sys

# 尝试导入 paddleocr
try:
    from paddleocr import PaddleOCR
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("⚠️  paddleocr 未安装，将使用 pytesseract")

# 尝试导入 pytesseract
try:
    import pytesseract
    from PIL import Image
    TESS_AVAILABLE = True
except ImportError:
    TESS_AVAILABLE = False

raw_dir = "/home/admin/.openclaw/workspace/highway-cost-kg/data/raw"
output_dir = "/home/admin/.openclaw/workspace/highway-cost-kg/data/processed"

os.makedirs(output_dir, exist_ok=True)

print("=" * 70)
print("🔧 OCR 识别测试 - 公路预算定额")
print("=" * 70)

# 检查 OCR 工具
print(f"\nPaddleOCR 可用：{'✅' if OCR_AVAILABLE else '❌'}")
print(f"Pytesseract 可用：{'✅' if TESS_AVAILABLE else '❌'}")

if not OCR_AVAILABLE and not TESS_AVAILABLE:
    print("\n❌ 没有可用的 OCR 引擎")
    print("\n安装命令:")
    print("  uv pip install paddleocr paddlepaddle")
    print("  或")
    print("  uv pip install pytesseract pillow")
    sys.exit(1)

# 初始化 OCR
if OCR_AVAILABLE:
    print("\n🚀 初始化 PaddleOCR...")
    ocr = PaddleOCR(use_angle_cls=True, lang='ch', show_log=False)
    print("✅ PaddleOCR 就绪")
else:
    print("\n⚠️  使用 pytesseract（需要系统安装 tesseract）")

# 打开 PDF
pdf_path = os.path.join(raw_dir, "JTGT3832-2018 公路工程预算定额（上）.pdf")
print(f"\n📖 打开 PDF: {os.path.basename(pdf_path)}")

doc = fitz.open(pdf_path)
print(f"✅ PDF 页数：{len(doc)}")

# 第 1 章通常在目录之后，大约从第 15-25 页开始
# 先识别几页看看
test_pages = [15, 16, 17, 18, 19, 20]

print(f"\n📋 测试识别第 {test_pages[0]+1}-{test_pages[-1]+1} 页...")
print("=" * 70)

results = []

for page_num in test_pages:
    if page_num >= len(doc):
        break
    
    page = doc[page_num]
    
    # 将页面渲染为图片（300 DPI）
    mat = fitz.Matrix(2, 2)  # 2 倍缩放
    pix = page.get_pixmap(matrix=mat)
    
    # 保存为临时图片
    img_path = f"/tmp/page_{page_num+1}.png"
    pix.save(img_path)
    
    print(f"\n【第 {page_num+1} 页】")
    
    # OCR 识别
    if OCR_AVAILABLE:
        result = ocr.ocr(img_path, cls=True)
        if result and result[0]:
            lines = [line[1][0] for line in result[0]]
            print(f"   识别到 {len(lines)} 行文字")
            
            # 显示前 5 行
            for i, line in enumerate(lines[:8]):
                if len(line) > 5:
                    print(f"     {line}")
            
            results.append({
                'page': page_num + 1,
                'lines': lines
            })
        else:
            print("   未识别到文字")
    else:
        # pytesseract
        text = pytesseract.image_to_string(Image.open(img_path), lang='chi_sim+eng')
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        print(f"   识别到 {len(lines)} 行文字")
        for line in lines[:8]:
            print(f"     {line}")

doc.close()

print("\n" + "=" * 70)
print("✅ OCR 测试完成")
print("=" * 70)

# 分析结果
print("\n📊 结果分析:")
total_lines = sum(len(r['lines']) for r in results)
print(f"   测试页数：{len(results)}")
print(f"   总行数：{total_lines}")

# 查找定额编号格式（如 1-1-1）
import re
quota_pattern = re.compile(r'\d+-\d+-\d+')
found_quotas = []

for r in results:
    for line in r['lines']:
        match = quota_pattern.search(line)
        if match:
            found_quotas.append({
                'page': r['page'],
                'line': line
            })

if found_quotas:
    print(f"\n🎯 发现定额编号：{len(found_quotas)} 条")
    for q in found_quotas[:10]:
        print(f"   第{q['page']}页：{q['line'][:80]}")
else:
    print("\n⚠️  未找到定额编号格式")
    print("   可能需要调整 OCR 参数或识别区域")

print("\n" + "=" * 70)
