# -*- coding: utf-8 -*-
"""
流程测试用例2：排行榜与新书榜单查看流程
提示词：帮我生成读书屋项目的测试用例，写一个排行榜相关的流程测试用例。

流程步骤：
1. 查看点击榜单 GET /book/listClickRank
2. 查看新书榜单 GET /book/listNewRank
3. 查看更新榜单 GET /book/listUpdateRank
"""
import pytest
import allure

from utils.logger import logger


@allure.epic("读书屋项目")
@allure.feature("书籍模块")
class TestBookRank:
    """排行榜查看流程"""

    @pytest.mark.run(order=1)
    @allure.story("点击榜单")
    @allure.title("用例1-查看点击榜单")
    def test_click_rank(self, http_client):
        """查看点击榜单"""
        with allure.step("发送请求"):
            resp = http_client.send("GET", "/book/listClickRank")
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"查询失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"查询失败: {data.get('msg')}"
        with allure.step("校验返回数据"):
            book_list = data.get("data", [])
            assert isinstance(book_list, list), "返回数据格式错误"
            logger.info(f"[点击榜单] 共 {len(book_list)} 本书")

    @pytest.mark.run(order=2)
    @allure.story("新书榜单")
    @allure.title("用例2-查看新书榜单")
    def test_new_rank(self, http_client):
        """查看新书榜单"""
        with allure.step("发送请求"):
            resp = http_client.send("GET", "/book/listNewRank")
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"查询失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"查询失败: {data.get('msg')}"
        with allure.step("校验返回数据"):
            book_list = data.get("data", [])
            assert isinstance(book_list, list), "返回数据格式错误"
            logger.info(f"[新书榜单] 共 {len(book_list)} 本书")

    @pytest.mark.run(order=3)
    @allure.story("更新榜单")
    @allure.title("用例3-查看更新榜单")
    def test_update_rank(self, http_client):
        """查看更新榜单"""
        with allure.step("发送请求"):
            resp = http_client.send("GET", "/book/listUpdateRank")
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"查询失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"查询失败: {data.get('msg')}"
        with allure.step("校验返回数据"):
            book_list = data.get("data", [])
            assert isinstance(book_list, list), "返回数据格式错误"
            logger.info(f"[更新榜单] 共 {len(book_list)} 本书")
