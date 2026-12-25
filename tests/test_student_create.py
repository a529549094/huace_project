# -*- coding: utf-8 -*-
"""新增学生接口用例：数据来自 data/student_create.yaml（表格式参数化）

YAML 一行 = 一组请求体参数 + 期望结果；pre/post 列声明前置造数与落库校验。
"""
import json
import uuid

import allure
import pytest

from utils.case_runner import run_case
from utils.data_loader import case_id, load_interface

DATA = load_interface("student_create")


def _cases():
    params = []
    for case in DATA["cases"]:
        marks = [pytest.mark.xfail(strict=True, reason=case["xfail"])] if case.get("xfail") else []
        params.append(pytest.param(case, id=case_id(case), marks=marks))
    return params


@allure.epic("学生成绩管理系统")
@allure.feature("学生管理-新增")
class TestStudentCreate:
    @allure.story("新增学生-正常创建/参数校验/鉴权")
    @allure.title("新增学生接口-{case[title]}")
    @pytest.mark.parametrize("case", _cases())
    def test_create_cases(self, http_client, auth_headers, expired_token, db,
                          student_factory, student_cleanup, case):
        """新增学生接口：POST /api/students（数据见 data/student_create.yaml）"""
        student_no = f"AT{uuid.uuid4().hex[:10].upper()}"
        context = {"唯一学号": student_no}
        with allure.step("准备前置数据"):
            if case.get("pre") == "已存在学生":
                context["已存在学号"] = student_factory(name="已存在学生")["student_no"]
            student_cleanup(student_no)

        with allure.step(f"执行用例：{case['title']}"):
            run_case(http_client, DATA["interface"], case, context,
                     auth_headers=auth_headers, expired_token=expired_token)

        if case.get("post") == "db_student":
            with allure.step("校验数据库落库"):
                row = db.query_one("SELECT * FROM students WHERE student_no = %s", (student_no,))
                assert row is not None
                assert float(row["total_score"]) == case["expect_total_score"]
                allure.attach(json.dumps(row, ensure_ascii=False, default=str),
                              "数据库记录", allure.attachment_type.JSON)
