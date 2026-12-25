# -*- coding: utf-8 -*-
"""下载学生导入模板接口用例：数据来自 data/student_import_template.yaml（表格式参数化）"""
import allure
import pytest

from utils.case_runner import run_case
from utils.data_loader import case_id, load_interface

DATA = load_interface("student_import_template")


@allure.epic("学生成绩管理系统")
@allure.feature("学生管理-导入模板")
class TestStudentImportTemplate:
    @allure.story("导入模板-下载/鉴权/内容校验")
    @allure.title("下载学生导入模板接口-{case[title]}")
    @pytest.mark.parametrize("case", DATA["cases"], ids=case_id)
    def test_template_cases(self, http_client, auth_headers, expired_token, case):
        """下载学生导入模板接口：GET /api/students/import/template"""
        with allure.step(f"执行用例：{case['title']}"):
            run_case(http_client, DATA["interface"], case, {},
                     auth_headers=auth_headers, expired_token=expired_token)
