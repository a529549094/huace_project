# -*- coding: utf-8 -*-
import pytest
from utils.http_client import HttpClient
from utils.logger import logger
from config.settings import BASE_URL

@pytest.fixture(scope="session")
def http_client():
    logger.info("[全局HTTP客户端] 初始化")
    client = HttpClient(BASE_URL)
    yield client
    client.session.close()
    logger.info("测试会话结束")

@pytest.fixture(scope="session")
def login_token(http_client):
    """全局登录Token（session级）"""
    resp = http_client.send("POST", "/user/login", data={
        "username": "15574113906",
        "password": "123456"
    })
    assert resp.status_code == 200, f"登录失败: {resp.text}"
    data = resp.json()
    assert data.get("code") == "200", f"登录失败: {data.get('msg')}"
    token = data.get("data", {}).get("token")
    logger.info(f"[全局登录成功] token: {token[:20] if token else 'None'}...")
    yield token
