#!/usr/bin/env python3
"""
公路预算定额 PDF 解析脚本
将 PDF 定额表解析为结构化 CSV 数据

用法：python parse_pdf.py <pdf 文件路径>
"""

import sys
import os
import re
import pandas as pd

try:
    import fitz  # PyMuPDF
except ImportError:
    print("错误：请先安装 PyMuPDF: pip install PyMuPDF")
    sys.exit(1)


def extract_tables_from_pdf(pdf_path):
    """
    从 PDF 中提取表格数据
    返回：list of DataFrame
    """
    doc = fitz.open(pdf_path)
    tables = []
    
    print(f"📄 打开 PDF: {pdf_path}")
    print(f"📊 共 {len(doc)} 页")
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        print(f"\n--- 第 {page_num + 1} 页 ---")
        
        # 获取页面文本（用于分析结构）
        text = page.get_text()
        
        # 简单策略：提取包含"定额编号"或类似关键词的行
        # 这是初始版本，需要根据实际 PDF 格式调整
        
        lines = text.split('\n')
        current_quota = None
        quota_data = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 尝试识别定额行（示例模式，需要根据实际 PDF 调整）
            # 模式：定额编号 + 定额名称 + 单位 + 基价...
            # 例如："1-1-1  人工开挖普通土  1000m³  1520.50  ..."
            
            quota_match = re.match(r'^(\d+-\d+-\d+)\s+(.+?)\s+(\d+m³|\d+t|\d+ ㎡)\s+([\d.]+)', line)
            if quota_match:
                if current_quota:
                    quota_data.append(current_quota)
                current_quota = {
                    'quota_code': quota_match.group(1),
                    'quota_name': quota_match.group(2),
                    'unit': quota_match.group(3),
                    'base_price': quota_match.group(4),
                    'page': page_num + 1
                }
                print(f"  ✓ 发现定额：{current_quota['quota_code']} - {current_quota['quota_name']}")
        
        if current_quota:
            quota_data.append(current_quota)
        
        if quota_data:
            tables.append(pd.DataFrame(quota_data))
    
    doc.close()
    return tables


def parse_quota_pdf(pdf_path, output_dir='data/processed'):
    """
    解析定额 PDF 并保存为 CSV
    """
    os.makedirs(output_dir, exist_ok=True)
    
    tables = extract_tables_from_pdf(pdf_path)
    
    if not tables:
        print("\n⚠️  未从 PDF 中提取到定额数据")
        print("提示：PDF 格式可能需要特殊处理，请检查 PDF 结构")
        return None
    
    # 合并所有表格
    df = pd.concat(tables, ignore_index=True)
    
    # 保存 CSV
    output_path = os.path.join(output_dir, 'quotas_raw.csv')
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    
    print(f"\n✅ 解析完成！")
    print(f"📁 输出文件：{output_path}")
    print(f"📊 共 {len(df)} 条定额记录")
    print(f"\n前 5 条数据预览：")
    print(df.head().to_string())
    
    return df


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法：python parse_pdf.py <pdf 文件路径>")
        print("示例：python parse_pdf.py data/raw/公路工程预算定额.pdf")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    if not os.path.exists(pdf_path):
        print(f"错误：文件不存在：{pdf_path}")
        sys.exit(1)
    
    parse_quota_pdf(pdf_path)
