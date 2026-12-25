# -*- coding: utf-8 -*-
import allure
import pytest
from utils.data_loader import load_yaml_data

data = load_yaml_data()

@allure.feature("认证模块")
class TestLogin:
    @pytest.mark.parametrize("case", data["login"] + data["invalid_login"], ids=lambda x: x.get("desc", ""))
    @allure.story("用户登录")
    def test_login(self, http_client, case):
        allure.dynamic.title(f"登录-{case.get('username', '')}")
        with allure.step("发送登录请求"):
            resp = http_client.send("POST", "/user/login", data=case)
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200
        with allure.step("校验业务码"):
            assert resp.json().get("code") == case.get("expected_code")