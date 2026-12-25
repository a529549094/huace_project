# -*- coding: utf-8 -*-
"""登录接口用例：数据来自 data/login.yaml（表格式参数化）

YAML 一行 = 一组入参 + 期望结果，参数 id 为「标题-用例编号前 8 位」。
"""
import allure
import pytest

from config.settings import TEST_ACCOUNT
from utils.case_runner import run_case
from utils.data_loader import case_id, load_interface

PASSWORD = "Passw0rd!"
DATA = load_interface("login")


def _context():
    return {
        "正确密码": PASSWORD,
        "测试账号": TEST_ACCOUNT["username"],
        "测试密码": TEST_ACCOUNT["password"],
        "不存在账号": "no_such_user_001",
    }


@allure.epic("学生成绩管理系统")
@allure.feature("认证-登录")
class TestLogin:
    @allure.story("登录接口-正常登录与异常校验")
    @allure.title("登录接口-{case[title]}")
    @pytest.mark.parametrize("case", DATA["cases"], ids=case_id)
    def test_login_cases(self, http_client, auth_headers, case):
        """登录接口：POST /api/auth/login（数据见 data/login.yaml）"""
        with allure.step(f"执行用例：{case['title']}"):
            run_case(http_client, DATA["interface"], case, _context(), auth_headers=auth_headers)
