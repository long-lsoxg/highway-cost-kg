# 公路工程造价知识图谱

## 项目目标
实现工程量清单→定额的智能组价匹配

## 目录结构
```
highway-cost-kg/
├── data/
│   ├── raw/              # 原始 PDF 文件
│   │   └── 定额.pdf        # 放这里
│   └── processed/        # 处理后的 CSV/Excel
│       ├── quotas.csv    # 定额表
│       ├── bills.csv     # 清单表
│       └── mappings.csv  # 清单 - 定额匹配关系
├── scripts/
│   ├── parse_pdf.py      # PDF 解析脚本
│   ├── import_neo4j.py   # 导入 Neo4j
│   └── query.py          # 查询接口
├── docs/                 # 文档
└── requirements.txt      # Python 依赖
```

## 快速开始

### 1. 准备数据
将公路预算定额 PDF 放入 `data/raw/` 目录

### 2. 安装依赖
```bash
cd /home/admin/.openclaw/workspace/highway-cost-kg
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

### 3. 解析 PDF
```bash
python scripts/parse_pdf.py data/raw/定额.pdf
```

### 4. 导入 Neo4j
```bash
python scripts/import_neo4j.py
```

## 当前状态
- [ ] 环境搭建
- [ ] PDF 解析
- [ ] 数据导入
- [ ] 查询功能
