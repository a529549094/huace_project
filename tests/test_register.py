# -*- coding: utf-8 -*-
"""注册接口用例：数据来自 data/register.yaml（表格式参数化）

YAML 一行 = 一组入参 + 期望结果，参数 id 为「标题-用例编号前 8 位」。
"""
import allure
import json
import pytest

from config.settings import TEST_ACCOUNT
from utils.case_runner import run_case
from utils.data_loader import case_id, load_interface

PASSWORD = "Passw0rd!"
DATA = load_interface("register")


def _context(unique_username):
    return {
        "唯一用户名": unique_username,
        "正确密码": PASSWORD,
        "测试账号": TEST_ACCOUNT["username"],
        "测试密码": TEST_ACCOUNT["password"],
    }


@allure.epic("学生成绩管理系统")
@allure.feature("认证-注册")
class TestRegister:
    @allure.story("注册接口-参数校验与正常注册")
    @allure.title("注册接口-{case[title]}")
    @pytest.mark.parametrize("case", DATA["cases"], ids=case_id)
    def test_register_cases(self, http_client, db, new_username, case):
        """注册接口：POST /api/auth/register（数据见 data/register.yaml）"""
        with allure.step(f"执行用例：{case['title']}"):
            run_case(http_client, DATA["interface"], case, _context(new_username))
        if case.get("post") == "db_user":
            with allure.step("校验账号已落库"):
                row = db.query_one("SELECT id, username, created_at FROM users WHERE username = %s",
                                   (new_username,))
                assert row
                allure.attach(json.dumps(row, ensure_ascii=False, default=str),
                              "数据库记录", allure.attachment_type.JSON)
