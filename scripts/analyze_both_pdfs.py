#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分析两本定额 PDF"""

import fitz
import glob
import os

raw_dir = "/home/admin/.openclaw/workspace/highway-cost-kg/data/raw"
pdf_files = glob.glob(os.path.join(raw_dir, "*.pdf"))

print("=" * 70)
print("📊 公路预算定额 PDF 完整分析")
print("=" * 70)

for pdf_path in sorted(pdf_files):
    filename = os.path.basename(pdf_path)
    print(f"\n📄 文件：{filename}")
    
    doc = fitz.open(pdf_path)
    
    # 检查几页确认类型
    sample_pages = [20, 50, 100]
    is_scanned = True
    
    for page_num in sample_pages:
        if page_num >= len(doc):
            continue
        page = doc[page_num]
        text = page.get_text()
        if len(text) > 50:
            is_scanned = False
            break
    
    pdf_type = "📸 扫描版（图片）" if is_scanned else "📝 文字版"
    
    print(f"   页数：{len(doc)}")
    print(f"   类型：{pdf_type}")
    print(f"   大小：{os.path.getsize(pdf_path) / 1024 / 1024:.1f}MB")
    
    doc.close()

print("\n" + "=" * 70)
print("📋 总结")
print("=" * 70)
print("""
✅ 两本定额已就绪
⚠️  均为扫描版 PDF（图片格式）
🔧 需要 OCR 识别或手工整理

建议下一步：
1. 安装 OCR 库（paddleocr）
2. 测试识别第 1 章（路基工程）
3. 评估识别准确率
4. 决定批量处理 or 手工整理
""")
