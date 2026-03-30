#!/usr/bin/env python3
"""
将定额数据导入 Neo4j 图数据库

使用前请确保：
1. Neo4j 已安装并运行
2. 已安装 neo4j 驱动：pip install neo4j
3. 修改下方的 Neo4j 连接配置
"""

import os
import pandas as pd
from neo4j import GraphDatabase

# ========== Neo4j 配置 ==========
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "your_password"  # 首次使用请修改
# ================================


class QuotaImporter:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
    
    def close(self):
        self.driver.close()
    
    def create_schema(self):
        """创建索引和约束"""
        with self.driver.session() as session:
            # 创建定额编号索引
            session.run("CREATE INDEX IF NOT EXISTS FOR (q:Quota) ON (q.quota_code)")
            # 创建清单编码索引
            session.run("CREATE INDEX IF NOT EXISTS FOR (b:Bill) ON (b.bill_code)")
            print("✅ 索引创建完成")
    
    def import_quota(self, quota_data):
        """导入定额数据"""
        with self.driver.session() as session:
            for _, row in quota_data.iterrows():
                session.run("""
                    MERGE (q:Quota {quota_code: $quota_code})
                    SET q.quota_name = $quota_name,
                        q.chapter = $chapter,
                        q.section = $section,
                        q.unit = $unit,
                        q.base_price = toFloat($base_price),
                        q.work_content = $work_content
                """, {
                    "quota_code": row.get("定额编号", ""),
                    "quota_name": row.get("定额名称", ""),
                    "chapter": row.get("章节", ""),
                    "section": row.get("节", ""),
                    "unit": row.get("单位", ""),
                    "base_price": row.get("基价", 0),
                    "work_content": row.get("工作内容", "")
                })
        print(f"✅ 导入 {len(quota_data)} 条定额记录")
    
    def import_bill(self, bill_data):
        """导入清单数据"""
        with self.driver.session() as session:
            for _, row in bill_data.iterrows():
                session.run("""
                    MERGE (b:Bill {bill_code: $bill_code})
                    SET b.bill_name = $bill_name,
                        b.feature = $feature,
                        b.unit = $unit
                """, {
                    "bill_code": row.get("清单编码", ""),
                    "bill_name": row.get("清单名称", ""),
                    "feature": row.get("项目特征", ""),
                    "unit": row.get("计量单位", "")
                })
        print(f"✅ 导入 {len(bill_data)} 条清单记录")
    
    def create_mappings(self, mapping_data):
        """创建清单 - 定额匹配关系"""
        with self.driver.session() as session:
            for _, row in mapping_data.iterrows():
                session.run("""
                    MATCH (b:Bill {bill_code: $bill_code})
                    MATCH (q:Quota {quota_code: $quota_code})
                    MERGE (b)-[r:RECOMMENDS {relation_type: $relation_type, priority: $priority}]->(q)
                    SET r.match_rule = $match_rule
                """, {
                    "bill_code": row.get("清单编码", ""),
                    "quota_code": row.get("定额编号", ""),
                    "relation_type": row.get("关系类型", "主定额"),
                    "priority": int(row.get("优先级", 1)),
                    "match_rule": row.get("匹配规则", "")
                })
        print(f"✅ 创建 {len(mapping_data)} 条匹配关系")
    
    def query_example(self, bill_code):
        """示例查询：根据清单编码查询推荐定额"""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (b:Bill {bill_code: $bill_code})-[r:RECOMMENDS]->(q:Quota)
                RETURN b.bill_name AS bill_name, 
                       q.quota_code AS quota_code, 
                       q.quota_name AS quota_name,
                       r.relation_type AS relation_type,
                       r.priority AS priority
                ORDER BY r.priority
            """, {"bill_code": bill_code})
            return list(result)


def main():
    # 数据路径
    data_dir = "data/processed"
    quota_file = os.path.join(data_dir, "定额表.csv")
    bill_file = os.path.join(data_dir, "清单表.csv")
    mapping_file = os.path.join(data_dir, "清单 - 定额匹配表.csv")
    
    # 检查文件
    for f in [quota_file, bill_file, mapping_file]:
        if not os.path.exists(f):
            print(f"⚠️  文件不存在：{f}")
            return
    
    # 读取数据
    print("📖 读取数据文件...")
    quota_df = pd.read_csv(quota_file)
    bill_df = pd.read_csv(bill_file)
    mapping_df = pd.read_csv(mapping_file)
    
    print(f"  定额表：{len(quota_df)} 条")
    print(f"  清单表：{len(bill_df)} 条")
    print(f"  匹配表：{len(mapping_df)} 条")
    
    # 导入 Neo4j
    print("\n🔌 连接 Neo4j...")
    importer = QuotaImporter(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
    
    try:
        importer.create_schema()
        importer.import_quota(quota_df)
        importer.import_bill(bill_df)
        importer.create_mappings(mapping_df)
        
        # 测试查询
        print("\n🔍 测试查询...")
        if len(bill_df) > 0:
            test_code = bill_df.iloc[0]["清单编码"]
            results = importer.query_example(test_code)
            print(f"  清单 {test_code} 的推荐定额：")
            for r in results:
                print(f"    - {r['quota_code']} {r['quota_name']} ({r['relation_type']})")
        
        print("\n✅ 导入完成！")
    except Exception as e:
        print(f"\n❌ 导入失败：{e}")
    finally:
        importer.close()


if __name__ == "__main__":
    main()
