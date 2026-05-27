# AIkefu - 企业微信AI客服完整方案

这是一个完整的企业微信自建应用 + 外部联系人 API 的 AI 客服实现方案。

## 项目结构

```
.
├── main.py                 # 主应用入口
├── config.py               # 配置文件
├── requirements.txt        # 项目依赖
├── .env.example            # 环境变量示例
├── .gitignore             # Git 忽略文件
└── utils/
    ├── __init__.py
    ├── access_token.py    # Access Token 管理
    ├── crypto.py          # 企业微信加密解密
    ├── ai_service.py      # AI 大模型对接
    └── messenger.py       # 消息发送模块
```

## 功能特性

- ✅ 企业微信 Access Token 自动获取与缓存
- ✅ Webhook 消息接收与解密
- ✅ 通义千问大模型集成
- ✅ 单聊与群聊消息自动回复
- ✅ 消息加密与签名验证

## 前期准备

1. **企业微信账号**：注册并完成企业认证
2. **云服务器**：阿里云、腾讯云等，需有公网 IP
3. **已备案域名**：用于接收 Webhook 回调
4. **大模型 API Key**：阿里云百炼平台申请通义千问 API Key

## 企业微信后台配置

### 1. 创建自建应用
- 登录企业微信管理后台，进入「应用管理」->「自建」->「创建应用」
- 填写应用名称、上传头像，设置可见范围
- 保存以下凭证：
  - `CorpID`（企业ID）：在「我的企业」最下方查看
  - `AgentID`（应用ID）：在应用详情页顶部
  - `Secret`（应用密钥）：在应用详情页点击「查看」获取

### 2. 开启外部客户接口权限
- 进入「客户与上下游」->「客户联系」
- 找到「可调用接口的应用」，勾选刚创建的应用

### 3. 配置消息接收服务器（Webhook）
- 在自建应用详情页，找到「接收消息」->「设置API接收」
- 随机生成并保存 `Token` 和 `EncodingAESKey`
- URL 暂时空着，等部署服务器后填入

## 部署步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的配置信息
```

### 3. 运行应用

```bash
python main.py
```

### 4. 配置 HTTPS

使用 Nginx 反向代理 + SSL 证书（如 Let's Encrypt），配置示例：

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location /wecom/callback {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 5. 完成企业微信后台配置

- 在企业微信后台 Webhook 配置中填入你的 HTTPS 回调地址
- 配置企业可信 IP，填入服务器公网 IP

## 使用说明

1. **创建外部群**：用企业微信创建一个外部群，拉进员工和普通微信用户（客户）
2. **添加机器人**：在群里添加你的 AI 客服应用
3. **测试对话**：用普通微信号在群里 @机器人 提问

## 自定义配置

### 修改系统提示词

编辑 `main.py` 中的 `SYSTEM_PROMPT` 变量：

```python
SYSTEM_PROMPT = """你是一个专业的企业微信AI客服助手。请用友好、专业的语气回答用户的问题。
回答要简洁明了，避免使用复杂术语。如果遇到无法回答的问题，请礼貌地说明并建议联系人工客服。"""
```

### 更换 AI 模型

修改 `utils/ai_service.py` 中的 `default_model`：

```python
self.default_model = "qwen-plus"  # qwen-turbo, qwen-plus, qwen-max
```

## 进阶功能

### 1. 人机协作

在代码中添加逻辑，当 AI 无法回答或用户情绪激动时，自动艾特人工客服。

### 2. RAG 知识库集成

可以接入企业知识库，让 AI 回答更专业准确。

### 3. CRM/ERP 数据打通

使用 Function Calling 能力，让 AI 可以查询业务系统数据。

## 许可证

MIT License
