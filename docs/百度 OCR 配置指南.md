# 百度 OCR API 配置指南

## 📋 步骤

### 1. 注册/登录百度账号

访问：https://cloud.baidu.com/

- 已有百度账号 → 直接登录
- 没有账号 → 注册一个（手机号即可）

### 2. 进入文字识别控制台

访问：https://console.bce.baidu.com/ai/#/ai/ocr/overview/index

### 3. 创建应用

1. 点击「应用管理」或「创建应用」
2. 填写应用信息：
   - **应用名称**：公路定额 OCR（随意填）
   - **应用类型**：选择「其他应用」
   - **描述**：公路工程造价定额识别（可选）
3. 点击「创建」

### 4. 获取 API 密钥

创建成功后，在应用列表中找到刚创建的应用：

- **API Key**（也叫 Client ID）
- **Secret Key**（也叫 Client Secret）

复制这两个密钥。

### 5. 配置到脚本

打开脚本：
```
/home/admin/.openclaw/workspace/highway-cost-kg/scripts/ocr_baidu.py
```

找到这两行（约第 22-23 行）：
```python
API_KEY = "你的 API_KEY"
SECRET_KEY = "你的 SECRET_KEY"
```

替换为你刚复制的密钥：
```python
API_KEY = "实际你的 API_Key_xxxxxxxxxxxx"
SECRET_KEY = "实际你的 Secret_Key_xxxxxxxxxxxx"
```

保存文件。

### 6. 运行脚本

```bash
cd /home/admin/.openclaw/workspace/highway-cost-kg
python3 scripts/ocr_baidu.py
```

---

## 💰 费用说明

**免费额度**：
- 通用文字识别：500 次/天
- 我们的 PDF：1376 页
- 预计耗时：3 天（每天 500 页）

**付费方案**（如需加速）：
- 约 0.004 元/次
- 1376 页 ≈ 5.5 元

---

## ⏱️ 预计时间

- 每页识别：约 1-2 秒
- 1376 页：约 30-50 分钟
- 加上免费额度限制：分 3 天完成

---

## 📞 需要帮助？

有问题随时问蛋蛋 🐣
