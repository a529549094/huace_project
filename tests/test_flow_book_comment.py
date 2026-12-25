# -*- coding: utf-8 -*-
"""
流程测试用例：登录到书籍评论流程
流程步骤：
1. 登录
2. 搜索书籍
3. 查看书籍详情
4. 评论书籍
"""
import pytest
import allure

from utils.logger import logger


@allure.epic("读书屋项目")
@allure.feature("书籍模块")
@allure.story("书籍评论流程")
class TestBookCommentFlow:
    """登录到书籍评论流程"""

    @pytest.mark.run(order=1)
    @allure.story("用户登录")
    @allure.title("用例1-用户登录")
    def test_login(self, http_client):
        """用户登录获取token"""
        with allure.step("准备登录参数"):
            login_data = {
                "username": "15574113906",
                "password": "123456"
            }
            logger.info(f"[登录] 请求参数: {login_data}")
        with allure.step("发送登录请求"):
            resp = http_client.send("POST", "/user/login", data=login_data)
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"登录请求失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"登录失败: {data.get('msg')}"
        with allure.step("提取token并保存"):
            token = data.get("data", {}).get("token")
            assert token, "token为空"
            TestBookCommentFlow.token = token
            logger.info(f"[登录成功] token: {token[:20]}...")

    @pytest.mark.run(order=2)
    @allure.story("搜索书籍")
    @allure.title("用例2-搜索书籍")
    def test_search_book(self, http_client):
        """搜索书籍并获取书籍ID"""
        with allure.step("准备搜索参数"):
            search_params = {
                "curr": 1,
                "limit": 10,
                "keyword": "斗破苍穹"
            }
            logger.info(f"[搜索书籍] 请求参数: {search_params}")
        with allure.step("发送搜索请求"):
            resp = http_client.send("GET", "/book/searchByPage", params=search_params)
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"搜索请求失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"搜索失败: {data.get('msg')}"
        with allure.step("提取书籍ID"):
            book_list = data.get("data", {}).get("list", [])
            assert len(book_list) > 0, "未搜索到书籍"
            book_id = book_list[0].get("id")
            assert book_id, "书籍ID为空"
            TestBookCommentFlow.book_id = book_id
            logger.info(f"[搜索成功] 找到 {len(book_list)} 本书, 选中书籍ID: {book_id}")

    @pytest.mark.run(order=3)
    @allure.story("查看书籍详情")
    @allure.title("用例3-查看书籍详情")
    def test_book_detail(self, http_client):
        """查看书籍详情"""
        with allure.step("获取书籍ID"):
            book_id = getattr(TestBookCommentFlow, 'book_id', None)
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
            book_name = book_data.get("bookName")
            assert book_name, "书籍名称为空"
            TestBookCommentFlow.book_name = book_name
            logger.info(f"[查看详情成功] 书名: {book_name}")

    @pytest.mark.run(order=4)
    @allure.story("评论书籍")
    @allure.title("用例4-评论书籍")
    def test_book_comment(self, http_client):
        """评论书籍"""
        with allure.step("获取书籍ID"):
            book_id = getattr(TestBookCommentFlow, 'book_id', None)
            assert book_id, "未获取到书籍ID，请先执行搜索用例"
        with allure.step("获取token"):
            token = getattr(TestBookCommentFlow, 'token', None)
            assert token, "未获取到token，请先执行登录用例"
        with allure.step("准备评论参数"):
            comment_data = {
                "bookId": book_id,
                "commentContent": "这本书非常好看，强烈推荐！"
            }
            logger.info(f"[评论书籍] 请求参数: {comment_data}")
        with allure.step("发送评论请求"):
            headers = {"Authorization": token}
            resp = http_client.send("POST", "/book/addBookComment", data=comment_data, headers=headers)
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"评论请求失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"评论失败: {data.get('msg')}"
        with allure.step("记录评论成功"):
            logger.info(f"[评论成功] 书籍ID: {book_id}")
