# -*- coding: utf-8 -*-
import os

ENV = os.getenv("HUACE_ENV", "dev")

ENV_CONFIG = {
    "dev": {
        "api_base_url": "http://novel.hctestedu.com",
    },
    "test": {
        "api_base_url": "http://test-api.example.com",
    },
    "prod": {
        "api_base_url": "https://api.example.com",
    }
}

current_env = ENV_CONFIG.get(ENV, ENV_CONFIG["dev"])
BASE_URL = current_env["api_base_url"]

# AI 断言配置
AI_ASSERT_CONFIG = {
    "api_key": os.getenv("DASHSCOPE_API_KEY", "your-api-key"),
    "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "model": "qwen-turbo"
}