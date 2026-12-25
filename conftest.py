# -*- coding: utf-8 -*-
import base64
import hashlib
import hmac
import json
import os
import time
import uuid

import pytest

from config.settings import BASE_URL, DB_CONFIG, TEST_ACCOUNT, TOKEN_SECRET
from notify_feishu import notify
from utils.db_client import DBClient
from utils.http_client import HttpClient
from utils.logger import logger


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """Jenkins 构建结束后推送结果到 Lark 群；本地运行不推送"""
    if not os.getenv("BUILD_NUMBER"):
        return
    try:
        notify(int(exitstatus))
    except Exception as exc:
        logger.warning(f"[Lark] 推送失败: {exc}")


@pytest.fixture(scope="session")
def http_client():
    """全局 HTTP 客户端（session 级，复用连接）"""
    logger.info("[全局HTTP客户端] 初始化")
    client = HttpClient(BASE_URL)
    yield client
    client.session.close()
    logger.info("测试会话结束")


@pytest.fixture(scope="session")
def db():
    """全局数据库连接（session 级），用于造数、落库校验与清理"""
    client = DBClient(**DB_CONFIG)
    client.connect()
    yield client
    client.close()


@pytest.fixture(scope="session")
def auth_headers(http_client):
    """获取登录态：账号不存在时先注册，返回带 Token 的请求头"""
    account = TEST_ACCOUNT
    http_client.send("POST", "/api/auth/register", json=account)
    resp = http_client.send("POST", "/api/auth/login", json=account)
    assert resp.status_code == 200, f"测试账号登录失败: {resp.text}"
    token = resp.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def student_factory(db):
    """学生数据工厂：直接落库造数，用例结束后按学号清理"""
    created = []

    def _create(name="自动化学生", math=90, english=80, chinese=70):
        student_no = f"AT{uuid.uuid4().hex[:10].upper()}"
        db.execute(
            "INSERT INTO students (student_no, name, math, english, chinese, total_score) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (student_no, name, math, english, chinese, round(math + english + chinese, 2)),
        )
        created.append(student_no)
        return {
            "student_no": student_no,
            "name": name,
            "math": math,
            "english": english,
            "chinese": chinese,
            "total_score": round(math + english + chinese, 2),
        }

    yield _create
    for student_no in created:
        db.execute("DELETE FROM students WHERE student_no = %s", (student_no,))


@pytest.fixture
def new_username(db):
    """生成唯一用户名，用例结束后清理对应的 users 记录"""
    username = f"at_{uuid.uuid4().hex[:12]}"
    yield username
    db.execute("DELETE FROM users WHERE username = %s", (username,))


@pytest.fixture
def student_cleanup(db):
    """登记接口创建出来的学号，用例结束后统一清理"""
    numbers = []

    def _track(student_no):
        numbers.append(student_no)
        return student_no

    yield _track
    for student_no in numbers:
        db.execute("DELETE FROM students WHERE student_no = %s", (student_no,))


def _b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=")


@pytest.fixture(scope="session")
def expired_token():
    """用后端签名密钥构造一个已过期的 JWT，用于 Token 过期场景"""
    now = int(time.time())
    header = _b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    payload = _b64(json.dumps({"sub": "1", "username": TEST_ACCOUNT["username"],
                               "iat": now - 7200, "exp": now - 3600}).encode())
    signing = header + b"." + payload
    signature = _b64(hmac.new(TOKEN_SECRET.encode(), signing, hashlib.sha256).digest())
    return (signing + b"." + signature).decode()
