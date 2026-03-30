#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试 PDF 解析"""

import fitz
import os
import sys

# 脚本所在目录
script_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(script_dir)
raw_dir = os.path.join(base_dir, "data", "raw")

print("=" * 70)
print("📖 公路预算定额 PDF 结构分析")
print("=" * 70)

# 查找 PDF 文件
pdf_files = [f for f in os.listdir(raw_dir) if f.endswith('.pdf')]
print(f"\n📁 找到 {len(pdf_files)} 个 PDF 文件:")
for f in pdf_files:
    filepath = os.path.join(raw_dir, f)
    size_mb = os.path.getsize(filepath) / 1024 / 1024
    print(f"   - {f} ({size_mb:.1f}MB)")

# 解析第一个 PDF
if pdf_files:
    pdf_name = pdf_files[0]
    filepath = os.path.join(raw_dir, pdf_name)
    
    print(f"\n{'=' * 70}")
    print(f"📄 解析：{pdf_name}")
    print(f"{'=' * 70}")
    
    doc = fitz.open(filepath)
    print(f"\n✅ PDF 页数：{len(doc)}")
    print(f"📋 PDF 元数据:")
    for key in ['title', 'author', 'subject', 'creator']:
        val = doc.metadata.get(key)
        if val:
            print(f"   {key}: {val}")
    
    # 分析前 10 页有内容的页面
    print(f"\n{'=' * 70}")
    print("📋 前 10 页内容结构分析")
    print(f"{'=' * 70}")
    
    pages_shown = 0
    for i in range(len(doc)):
        if pages_shown >= 15:
            break
            
        page = doc[i]
        text = page.get_text()
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        
        # 跳过空白页
        if len(lines) < 3:
            continue
        
        pages_shown += 1
        page = doc[i]
        text = page.get_text()
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        
        # 查找可能包含定额编号的行（如 1-1-1 格式）
        quota_lines = []
        for line in lines:
            if len(line) > 10 and ('定额' in line or any(c.isdigit() for c in line)):
                quota_lines.append(line)
        
        print(f"\n【第 {i+1}/{len(doc)} 页】")
        print(f"   总行数：{len(lines)}")
        print(f"   相关行：{len(quota_lines)}")
        
        # 显示前 5 条相关行
        if quota_lines:
            print("   内容预览:")
            for ql in quota_lines[:5]:
                print(f"     • {ql[:100]}")
    
    doc.close()
    
    print(f"\n{'=' * 70}")
    print("✅ PDF 结构分析完成")
    print(f"{'=' * 70}")
    
    # 总结
    print("\n📊 总结:")
    print("   - 这是文字版 PDF（可选中复制）还是扫描版（图片）？")
    print("   - 定额表是表格形式还是纯文本形式？")
    print("   - 需要进一步分析表格结构")
