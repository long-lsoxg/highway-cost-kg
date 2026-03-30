#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速 OCR 测试 - 使用 pytesseract
测试定额 PDF 前几页的识别效果
"""

import fitz
import os
import re

# 检查 pytesseract
try:
    import pytesseract
    from PIL import Image
    print("✅ pytesseract 已安装")
except ImportError:
    print("❌ pytesseract 未安装")
    exit(1)

RAW_DIR = "/home/admin/.openclaw/workspace/highway-cost-kg/data/raw"
OUTPUT_DIR = "/home/admin/.openclaw/workspace/highway-cost-kg/data/processed"

# 找到定额（上）PDF
pdf_files = [f for f in os.listdir(RAW_DIR) if f.endswith('.pdf') and '上' in f]
if not pdf_files:
    print("❌ 未找到定额（上）PDF")
    exit(1)

pdf_path = os.path.join(RAW_DIR, pdf_files[0])

print("=" * 70)
print("🔍 快速 OCR 测试 - 公路预算定额")
print("=" * 70)
print(f"\n📄 文件：{pdf_files[0]}")

doc = fitz.open(pdf_path)
print(f"✅ PDF 页数：{len(doc)}")

# 测试页码（跳过封面目录，从第 16 页开始）
test_pages = [16, 17, 18, 19, 20, 25, 30, 50]

print(f"\n📋 测试识别 {len(test_pages)} 个页面...")
print("=" * 70)

results = []
quota_pattern = re.compile(r'(\d+-\d+-\d+)')

for page_num in test_pages:
    if page_num >= len(doc):
        continue
    
    page = doc[page_num]
    
    # 渲染为图片（3 倍缩放提高识别率）
    mat = fitz.Matrix(3, 3)
    pix = page.get_pixmap(matrix=mat)
    
    # 保存临时图片
    img_path = f"/tmp/test_page_{page_num}.png"
    pix.save(img_path)
    
    print(f"\n【第 {page_num + 1} 页】")
    
    try:
        # OCR 识别（中文 + 英文）
        text = pytesseract.image_to_string(Image.open(img_path), lang='chi_sim+eng')
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        
        print(f"   识别到 {len(lines)} 行文字")
        
        # 查找定额编号
        found_quotas = []
        for line in lines:
            match = quota_pattern.search(line)
            if match:
                found_quotas.append({
                    'code': match.group(1),
                    'line': line[:100]
                })
        
        if found_quotas:
            print(f"   🎯 发现 {len(found_quotas)} 条定额:")
            for q in found_quotas[:5]:
                print(f"      {q['code']} | {q['line']}")
        else:
            print(f"   ⚠️  未发现定额编号")
        
        # 显示前 5 行原文
        if lines:
            print(f"   📝 文字预览:")
            for line in lines[:5]:
                print(f"      {line[:80]}")
        
        results.append({
            'page': page_num + 1,
            'lines': len(lines),
            'quotas': len(found_quotas),
            'text': '\n'.join(lines[:10])
        })
        
    except Exception as e:
        print(f"   ❌ 识别失败：{e}")
    
    # 清理临时文件
    try:
        os.remove(img_path)
    except:
        pass

doc.close()

print("\n" + "=" * 70)
print("📊 测试结果汇总")
print("=" * 70)

total_lines = sum(r['lines'] for r in results)
total_quotas = sum(r['quotas'] for r in results)

print(f"   测试页数：{len(results)}")
print(f"   总行数：{total_lines}")
print(f"   发现定额：{total_quotas} 条")

# 评估效果
print("\n" + "=" * 70)
print("📈 效果评估")
print("=" * 70)

if total_quotas > 0:
    avg_quotas_per_page = total_quotas / len(results)
    print(f"   ✅ 可以识别到定额编号")
    print(f"   📊 平均每页 {avg_quotas_per_page:.1f} 条定额")
    
    # 估算全书
    estimated_total = int(avg_quotas_per_page * 1300)  # 1300 页有效内容
    print(f"   🔮 估算全书定额数量：约 {estimated_total} 条")
    
    print("\n   💡 建议:")
    print("   - pytesseract 可以识别，但准确率需要验证")
    print("   - 建议继续全书 OCR，然后人工校对")
else:
    print(f"   ❌ 未识别到定额编号")
    print("\n   💡 建议:")
    print("   - pytesseract 中文识别效果不佳")
    print("   - 需要换用其他 OCR 方案（easyocr/在线 API）")

print("=" * 70)

# 保存测试报告
report_path = os.path.join(OUTPUT_DIR, "ocr_test_report.txt")
with open(report_path, 'w', encoding='utf-8') as f:
    f.write("OCR 测试报告\n")
    f.write("=" * 70 + "\n\n")
    f.write(f"测试文件：{pdf_files[0]}\n")
    f.write(f"测试页数：{len(results)}\n")
    f.write(f"OCR 引擎：pytesseract\n\n")
    
    for r in results:
        f.write(f"第 {r['page']} 页：{r['lines']} 行，{r['quotas']} 条定额\n")
        f.write(f"文字预览：{r['text'][:200]}\n\n")

print(f"\n📁 测试报告已保存：{report_path}")
print("=" * 70)
