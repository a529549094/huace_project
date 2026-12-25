# -*- coding: utf-8 -*-
"""学生列表接口用例：数据来自 data/student_list.yaml（表格式参数化）

YAML 一行 = 一组 URL 参数 + 期望结果；pre 列声明该行所需的前置数据。
"""
import allure
import pytest

from utils.case_runner import run_case
from utils.data_loader import case_id, load_interface

DATA = load_interface("student_list")


@allure.epic("学生成绩管理系统")
@allure.feature("学生管理-列表查询")
class TestStudentList:
    @allure.story("学生列表-分页/查询/排序/鉴权")
    @allure.title("学生列表接口-{case[title]}")
    @pytest.mark.parametrize("case", DATA["cases"], ids=case_id)
    def test_list_cases(self, http_client, auth_headers, expired_token, student_factory, case):
        """学生列表接口：GET /api/students（数据见 data/student_list.yaml）"""
        context = {}
        pre = case.get("pre")
        with allure.step("准备前置数据"):
            if pre == "分页数据":
                for i in range(6):
                    student_factory(name=f"分页学生{i}", math=80, english=70, chinese=60)
            elif pre == "排序数据":
                for math, english, chinese in ((60, 60, 60), (70, 70, 70), (80, 80, 80)):
                    student_factory(name="排序学生", math=math, english=english, chinese=chinese)
            elif pre == "关键字学生":
                context["关键字"] = student_factory(name="关键字学生")["student_no"]

        with allure.step(f"执行用例：{case['title']}"):
            run_case(http_client, DATA["interface"], case, context,
                     auth_headers=auth_headers, expired_token=expired_token)
