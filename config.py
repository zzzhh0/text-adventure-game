"""Configuration for BranchTale."""

import os
from dotenv import load_dotenv

load_dotenv()

# LLM provider settings
# Supported providers: "openrouter" or "dashscope" (阿里云通义千问)
LLM_PROVIDER = os.getenv("BRANCHTALE_PROVIDER", "dashscope").lower()

# OpenRouter settings (fallback)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Alibaba DashScope settings (通义千问)
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
DASHSCOPE_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

# Active model and key based on provider
if LLM_PROVIDER == "openrouter":
    DEFAULT_MODEL = os.getenv("BRANCHTALE_MODEL", "google/gemma-3-12b-it:free")
    API_KEY = OPENROUTER_API_KEY
    BASE_URL = OPENROUTER_BASE_URL
else:
    DEFAULT_MODEL = os.getenv("BRANCHTALE_MODEL", "qwen-turbo")
    API_KEY = DASHSCOPE_API_KEY
    BASE_URL = DASHSCOPE_BASE_URL

# Game settings
MAX_HISTORY_TURNS = 12  # number of turns to keep in context window
MAX_TURNS = 50  # hard cap on story length

# Genre definitions
GENRES = {
    "1": {
        "name": "奇幻冒险",
        "prompt": "fantasy adventure with magic, dragons, and ancient quests",
    },
    "2": {
        "name": "科幻悬疑",
        "prompt": "sci-fi mystery set in a futuristic world with advanced technology",
    },
    "3": {
        "name": "武侠江湖",
        "prompt": "wuxia martial arts epic in ancient China with secret clans",
    },
    "4": {
        "name": "末日生存",
        "prompt": "post-apocalyptic survival story in a ruined world",
    },
    "5": {
        "name": "恐怖怪谈",
        "prompt": "horror mystery with supernatural elements and creeping dread",
    },
}
