# 执行器配置：默认指向本机 8090 的模拟线上环境，可通过环境变量覆盖。
import os

BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8090/api").rstrip("/")
TIMEOUT = float(os.getenv("API_TIMEOUT", "10"))

ADMIN = {
    "username": os.getenv("API_USER", "admin"),
    "password": os.getenv("API_PASSWORD", "Admin@123"),
}
