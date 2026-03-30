#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查 PDF 是文字版还是扫描版"""

import fitz
import glob
import os

# 使用 glob 查找 PDF
raw_dir = "/home/admin/.openclaw/workspace/highway-cost-kg/data/raw"
pdf_files = glob.glob(os.path.join(raw_dir, "*上*.pdf"))

if not pdf_files:
    print("未找到定额（上）PDF")
    print(f"搜索目录：{raw_dir}")
    exit(1)

pdf_path = pdf_files[0]
print("=" * 70)
print("🔍 检查 PDF 类型")
print("=" * 70)
print(f"\n📄 文件：{os.path.basename(pdf_path)}")
print(f"📁 路径：{pdf_path}")

doc = fitz.open(pdf_path)

print(f"\n✅ PDF 页数：{len(doc)}")

# 检查几页
test_pages = [15, 20, 50, 100, 200]

for page_num in test_pages:
    if page_num >= len(doc):
        continue
    
    page = doc[page_num]
    text = page.get_text()
    images = page.get_images()
    
    print(f"\n【第 {page_num+1} 页】")
    print(f"   文字字符数：{len(text)}")
    print(f"   图片数量：{len(images)}")
    
    if len(text) < 50 and len(images) > 0:
        print(f"   ⚠️  扫描版页面（图片）")
    elif len(text) > 100:
        print(f"   ✅ 文字版页面")
        lines = [l.strip() for l in text.split('\n') if l.strip()][:5]
        for line in lines:
            print(f"      {line[:80]}")

doc.close()

print("\n" + "=" * 70)
print("📊 结论:")
print("=" * 70)
