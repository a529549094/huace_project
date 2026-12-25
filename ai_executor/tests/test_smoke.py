# 基线冒烟用例：断言口径均来自 8090 环境的实测响应，不基于源码推断。
import uuid

import pytest

from config import ADMIN


def unique_no(prefix: str = "AIT") -> str:
    return f"{prefix}{uuid.uuid4().hex[:6].upper()}"


def student_payload(student_no: str, name: str = "自动化测试") -> dict:
    return {"student_no": student_no, "name": name, "math": 90, "english": 85.5, "chinese": 88}


@pytest.fixture
def created_student(admin_api):
    """造数后自动清理，保证用例可重复执行。"""
    resp = admin_api.post("/students", json=student_payload(unique_no()))
    assert resp.status_code == 200, resp.text
    student = resp.json()["data"]
    yield student
    admin_api.delete(f"/students/{student['id']}")


def test_login_success(api):
    resp = api.login(**ADMIN)
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["username"] == ADMIN["username"]


@pytest.mark.parametrize(
    "username,password",
    [(ADMIN["username"], "wrong-pass"), ("no_such_user_ait", "x")],
    ids=["密码错误", "用户不存在"],
)
def test_login_failed_returns_401(api, username, password):
    resp = api.login(username, password)
    assert resp.status_code == 401
    assert resp.json()["message"] == "用户名或密码错误"


def test_create_student_missing_fields_returns_422(api):
    resp = api.post("/students", json={})
    assert resp.status_code == 422
    body = resp.json()
    assert body["code"] == 422
    missing = {err["loc"][-1] for err in body["data"]["errors"]}
    assert {"student_no", "name", "math", "english", "chinese"} <= missing


def test_create_student_computes_total_score(admin_api, created_student):
    assert created_student["total_score"] == 263.5

    resp = admin_api.get(f"/students/{created_student['id']}")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["student_no"] == created_student["student_no"]
    assert data["name"] == created_student["name"]


def test_duplicate_student_no_returns_409(admin_api, created_student):
    payload = student_payload(created_student["student_no"], name="重复学号")
    resp = admin_api.post("/students", json=payload)
    assert resp.status_code == 409
    assert resp.json()["message"] == "学号已存在"


def test_delete_student_then_query_404(admin_api):
    resp = admin_api.post("/students", json=student_payload(unique_no("AITD"), name="待删除"))
    assert resp.status_code == 200, resp.text
    student_id = resp.json()["data"]["id"]

    assert admin_api.delete(f"/students/{student_id}").status_code == 200
    assert admin_api.get(f"/students/{student_id}").status_code == 404


def test_list_students_without_credentials_returns_200(api):
    resp = api.get("/students")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert {"items", "total", "page", "page_size"} <= body["data"].keys()
