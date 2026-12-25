# -*- coding: utf-8 -*-
"""
流程测试用例：登录查看反馈写反馈流程
流程步骤：
1. 登录
2. 查看反馈
3. 写反馈
"""
import pytest
import allure

from utils.logger import logger


@allure.epic("读书屋项目")
@allure.feature("个人中心模块")
@allure.story("反馈管理流程")
class TestFeedbackFlow:
    """登录查看反馈写反馈流程"""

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
            TestFeedbackFlow.token = token
            logger.info(f"[登录成功] token: {token[:20]}...")

    @pytest.mark.run(order=2)
    @allure.story("查看反馈列表")
    @allure.title("用例2-查看反馈列表")
    def test_list_feedback(self, http_client):
        """查看反馈列表"""
        with allure.step("获取token"):
            token = getattr(TestFeedbackFlow, 'token', None)
            assert token, "未获取到token，请先执行登录用例"
        with allure.step("准备查询参数"):
            params = {
                "curr": 1,
                "limit": 10
            }
            headers = {"Authorization": token}
            logger.info(f"[查看反馈列表] 请求参数: {params}")
        with allure.step("发送查询请求"):
            resp = http_client.send("GET", "/user/listUserFeedBackByPage", params=params, headers=headers)
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"查询反馈失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"查询反馈失败: {data.get('msg')}"
        with allure.step("校验返回数据"):
            result_data = data.get("data", {})
            assert result_data is not None, "返回数据为空"
            logger.info(f"[查看反馈列表成功] 当前页: {result_data.get('pageNum')}, 总数: {result_data.get('total')}")

    @pytest.mark.run(order=3)
    @allure.story("提交反馈")
    @allure.title("用例3-提交反馈")
    def test_add_feedback(self, http_client):
        """提交反馈"""
        with allure.step("获取token"):
            token = getattr(TestFeedbackFlow, 'token', None)
            assert token, "未获取到token，请先执行登录用例"
        with allure.step("准备反馈参数"):
            feedback_data = {
                "content": "这本书非常好看，强烈推荐！"
            }
            headers = {"Authorization": token}
            logger.info(f"[提交反馈] 请求参数: {feedback_data}")
        with allure.step("发送反馈请求"):
            resp = http_client.send("POST", "/user/addFeedBack", data=feedback_data, headers=headers)
        with allure.step("校验响应状态码"):
            assert resp.status_code == 200, f"提交反馈失败: {resp.text}"
        with allure.step("校验业务码"):
            data = resp.json()
            assert data.get("code") == "200", f"提交反馈失败: {data.get('msg')}"
        with allure.step("记录提交成功"):
            logger.info(f"[提交反馈成功]")
