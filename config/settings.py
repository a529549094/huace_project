# -*- coding: utf-8 -*-
import os

# 通过环境变量切换环境：TEST_ENV=dev|test|prod
ENV = os.getenv("TEST_ENV", "dev")

ENV_CONFIG = {
    "dev": {
        "api_base_url": "http://127.0.0.1:8000",
    },
    "test": {
        "api_base_url": "__BASE_URL_TEST__",
    },
    "prod": {
        "api_base_url": "__BASE_URL_PROD__",
    }
}

current_env = ENV_CONFIG.get(ENV, ENV_CONFIG["dev"])
# 允许通过环境变量直接覆盖，避免改代码切环境
BASE_URL = os.getenv("TEST_API_BASE_URL", current_env["api_base_url"])

# 数据库配置（仅用于造数/落库校验/清理），优先读取环境变量，默认指向本地 dev 库
DB_CONFIG = {
    "host": os.getenv("TEST_DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("TEST_DB_PORT", "3306")),
    "user": os.getenv("TEST_DB_USER", "root"),
    "password": os.getenv("TEST_DB_PASSWORD", "123456"),
    "database": os.getenv("TEST_DB_NAME", "student_management"),
    "charset": "utf8mb4",
}

# 测试账号（首次运行自动注册）
TEST_ACCOUNT = {
    "username": os.getenv("TEST_USERNAME", "autotest_runner"),
    "password": os.getenv("TEST_PASSWORD", "autotest_123456"),
}

# 后端 JWT 签名密钥：仅用于构造"过期 Token"用例，需与后端 SECRET_KEY 保持一致
TOKEN_SECRET = os.getenv("TEST_TOKEN_SECRET", "student-management-dev-only-secret-key-change-me")

# AI 语义断言配置（不落密钥，从环境变量读取）
AI_ASSERT_CONFIG = {
    "api_key": os.getenv("DASHSCOPE_API_KEY", ""),
    "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "model": "__AI_MODEL__"
}
