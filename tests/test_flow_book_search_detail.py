# -*- coding: utf-8 -*-
"""
流程测试用例1：书籍搜索与详情查看流程
提示词：帮我生成读书屋项目的测试用例，写一个书籍搜索与详情查看的流程测试用例。

流程步骤：
1. 搜索书籍 GET /book/searchByPage，参数：curr=1, limit=10, keyword=斗破苍穹
2. 获取第一本书籍的 id
3. 查看书籍详情 GET /book/queryBookDetail/{id}，参数：id=书籍ID
"""
import pytest
import allure

from utils.logger import logger


@allure.epic("读书屋项目")
@allure.feature("书籍模块")
class TestBookSearchAndDetail:
    """书籍搜索与详情查看流程"""

    @pytest.mark.run(order=1)
    @allure.story("搜索书籍")
    @allure.title("用例1-搜索书籍")
    def test_search_book(self, http_client):
        """搜索书籍并获取书籍ID"""
        with allure.step("发送搜索请求"):
            resp = http_client.send("GET", "/book/searchByPage", params={
                "curr": 1,
                "limit": 10,
                "keyword": "斗破苍穹"
            })
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"搜索失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"搜索失败: {data.get('msg')}"
        with allure.step("提取书籍ID"):
            book_list = data.get("data", {}).get("list", [])
            assert len(book_list) > 0, "未搜索到书籍"
            book_id = book_list[0].get("id")
            assert book_id, "书籍ID为空"
            logger.info(f"[搜索书籍成功] 找到 {len(book_list)} 本书, 第一个书籍ID: {book_id}")
            # 将书籍ID存入类属性供后续用例使用
            TestBookSearchAndDetail.book_id = book_id

    @pytest.mark.run(order=2)
    @allure.story("查看书籍详情")
    @allure.title("用例2-查看书籍详情")
    def test_book_detail(self, http_client):
        """查看书籍详情"""
        with allure.step("准备请求参数"):
            book_id = getattr(TestBookSearchAndDetail, 'book_id', None)
            assert book_id, "未获取到书籍ID，请先执行搜索用例"
        with allure.step("发送详情请求"):
            resp = http_client.send("GET", f"/book/queryBookDetail/{book_id}")
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"查询详情失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"查询详情失败: {data.get('msg')}"
        with allure.step("校验书籍信息"):
            book_data = data.get("data", {})
            assert book_data.get("id") == book_id, "书籍ID不匹配"
            assert book_data.get("bookName"), "书籍名称为空"
            logger.info(f"[查看书籍详情成功] 书名: {book_data.get('bookName')}")
