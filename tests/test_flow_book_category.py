# -*- coding: utf-8 -*-
"""
流程测试用例3：作品分类与综合排行榜流程
提示词：帮我生成读书屋项目的测试用例，写一个作品分类相关的流程测试用例。

流程步骤：
1. 查看全部作品分类 GET /book/listBookCategory
2. 查看综合排行榜 GET /book/listRank，参数：type=0, limit=10
"""
import pytest
import allure

from utils.logger import logger


@allure.epic("读书屋项目")
@allure.feature("书籍模块")
class TestBookCategoryAndRank:
    """作品分类与排行榜流程"""

    @pytest.mark.run(order=1)
    @allure.story("作品分类")
    @allure.title("用例1-查看全部作品分类")
    def test_list_book_category(self, http_client):
        """查看全部作品分类"""
        with allure.step("发送请求"):
            resp = http_client.send("GET", "/book/listBookCategory")
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"查询失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"查询失败: {data.get('msg')}"
        with allure.step("校验返回数据"):
            category_list = data.get("data", [])
            assert isinstance(category_list, list), "返回数据格式错误"
            logger.info(f"[作品分类] 共 {len(category_list)} 个分类")

    @pytest.mark.run(order=2)
    @allure.story("综合排行榜")
    @allure.title("用例2-查看综合排行榜")
    def test_comprehensive_rank(self, http_client):
        """查看综合排行榜"""
        with allure.step("发送请求"):
            resp = http_client.send("GET", "/book/listRank", params={
                "type": 0,
                "limit": 10
            })
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"查询失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"查询失败: {data.get('msg')}"
        with allure.step("校验返回数据"):
            book_list = data.get("data", [])
            assert isinstance(book_list, list), "返回数据格式错误"
            logger.info(f"[综合排行榜] 共 {len(book_list)} 本书")
