# -*- coding: utf-8 -*-
import allure
import pytest
from utils.data_loader import load_yaml_data

data = load_yaml_data()

@allure.feature("书籍模块")
class TestSearch:
    @pytest.mark.parametrize("case", data["search"], ids=lambda x: x.get("desc", ""))
    @allure.story("书籍搜索")
    def test_search(self, http_client, case):
        allure.dynamic.title(f"搜索-{case.get('keyword') or '空关键字'}")
        with allure.step("发送搜索请求"):
            resp = http_client.send("GET", "/book/searchByPage", params=case)
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200
        with allure.step("校验业务码"):
            assert resp.json().get("code") == "200"