# BranchTale

一个基于终端的互动文字冒险游戏，由 AI 驱动。

## 特色

- 5 种故事流派：奇幻 / 科幻 / 武侠 / 末日 / 恐怖
- 创建角色，踏入独一无二的冒险
- 每回合做选择，每个决定影响故事走向
- 也可以自由输入任意行动，不受选项限制
- 支持阿里云通义千问（DashScope）和 OpenRouter

## 快速开始

```bash
# 1. 安装依赖
cd branchtale
source .venv/bin/activate

# 2. 设置 API 密钥
cp .env.example .env
# 编辑 .env，填入你的 API key

# 3. 运行游戏
python -m branchtale
```

## API 密钥配置

编辑 `.env` 文件：

**阿里云通义千问（推荐）**：
```
BRANCHTALE_PROVIDER=dashscope
DASHSCOPE_API_KEY=sk-你的密钥
BRANCHTALE_MODEL=qwen-turbo   # 可选：qwen-turbo / qwen-plus / qwen-max
```

在 [百炼控制台](https://bailian.console.aliyun.com) 获取 API Key。

**OpenRouter（备选）**：
```
BRANCHTALE_PROVIDER=openrouter
OPENROUTER_API_KEY=sk-or-你的密钥
```

在 [openrouter.ai](https://openrouter.ai) 免费注册获取。

## 玩法

1. 选一个故事流派
2. 给角色起名字
3. 阅读 AI 生成的故事
4. 从选项中选择，或自由输入任意行动！

## 依赖

- Python 3.10+
- 阿里云通义千问 API Key（有免费额度）或 OpenRouter API Key（免费可用）
