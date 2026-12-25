# -*- coding: utf-8 -*-
"""表格式用例执行器：YAML 中一行 = 一组入参 + 期望结果，由本模块统一执行与断言"""
from io import BytesIO
import json

import allure
import openpyxl

from utils.assertions import assert_validation_error
from utils.data_loader import render

# 行内属于"期望结果"的列
EXPECT_KEYS = {
    "status", "code", "msg", "field", "type", "data_empty", "token_type",
    "expect_data_fields", "expect_page", "expect_page_size", "expect_items_empty",
    "expect_sorted_asc", "expect_total_unchanged", "expect_total_ge",
    "expect_total_score", "expect_content_type", "expect_disposition",
    "expect_magic", "expect_sheet_headers",
}

# 行内属于"执行控制"的列，既不是入参也不是期望值
META_KEYS = {"case_id", "title", "priority", "token", "repeat", "pre", "post", "xfail"}


def _pick(data, path):
    current = data
    for part in path.split("."):
        assert isinstance(current, dict) and part in current, f"响应缺少字段 {path}"
        current = current[part]
    return current


def _headers_for(case, auth_headers, expired_token):
    token = case.get("token")
    if token == "none":
        return None
    if token == "invalid":
        return {"Authorization": "Bearer invalid.token.value"}
    if token == "expired":
        return {"Authorization": f"Bearer {expired_token}"}
    return auth_headers


def run_case(http_client, iface, case, context, auth_headers=None, expired_token=None):
    """按 YAML 行执行请求并断言，返回首个响应"""
    request = {key: render(value, context) for key, value in case.items()
               if key not in EXPECT_KEYS and key not in META_KEYS}
    headers = _headers_for(case, auth_headers, expired_token)
    method, path = iface["method"], iface["path"]

    def _send():
        if method == "GET":
            return http_client.send(method, path, headers=headers, params=request or None)
        return http_client.send(method, path, headers=headers, json=request)

    baseline_total = None
    if case.get("expect_total_unchanged"):
        with allure.step("获取未分页查询的 total 作为基线"):
            baseline_total = http_client.send(
                method, path, headers=headers, params={"page": 1, "page_size": 10}
            ).json()["data"]["total"]

    with allure.step(f"发送请求 {method} {path}"):
        allure.attach(json.dumps({
            "method": method,
            "url": http_client.base_url + path,
            "headers": headers,
            "params": request if method == "GET" else None,
            "json": request if method != "GET" else None,
        }, ensure_ascii=False, indent=2, default=str), "请求参数", allure.attachment_type.JSON)
        responses = [_send() for _ in range(case.get("repeat", 1))]

    with allure.step("响应"):
        for index, resp in enumerate(responses, start=1):
            _attach_response(resp, index if len(responses) > 1 else None)

    with allure.step("校验预期结果"):
        _attach_expect(case, responses, baseline_total)
        _assert_all(case, responses, iface, baseline_total)
    return responses[0]


def _attach_response(resp, index=None):
    """把单次响应按"校验预期结果"的文本风格写入 allure 附件"""
    content_type = resp.headers.get("Content-Type", "")
    if "json" in content_type:
        try:
            body = json.dumps(resp.json(), ensure_ascii=False, indent=2)
        except ValueError:
            body = resp.text[:4000]
    elif "text" in content_type:
        body = resp.text[:4000]
    else:
        body = f"<二进制内容 {len(resp.content)} bytes>"
    lines = [
        f"HTTP 状态码：{resp.status_code}",
        f"Content-Type：{content_type}",
        f"Content-Length：{resp.headers.get('Content-Length', '-')}",
        f"Content-Disposition：{resp.headers.get('Content-Disposition', '-')}",
        "",
        "响应体：",
        body,
    ]
    name = "响应结果" if index is None else f"响应结果-第{index}次"
    allure.attach("\n".join(lines), name, allure.attachment_type.TEXT)


def _attach_expect(case, responses, baseline_total=None):
    """把"期望值 vs 实际值"写入 allure 附件，便于在报告中直接查看断言过程"""
    resp = responses[0]
    lines = [f"用例：{case['title']}（{case['case_id']}）", "",
             f"HTTP 状态码：期望 {case['status']} / 实际 {resp.status_code}"]
    if "json" in resp.headers.get("Content-Type", ""):
        body = resp.json()
        lines.append(f"业务 code：期望 {case.get('code', '-')} / 实际 {body.get('code')}")
        if "msg" in case:
            lines.append(f"message：期望包含「{case['msg']}」/ 实际 {body.get('message')}")
        if "field" in case:
            errors = (body.get("data") or {}).get("errors") or []
            lines.append(f"校验字段：期望 {case['field']} / 实际 "
                         f"{[(e.get('loc'), e.get('msg')) for e in errors]}")
        data = body.get("data") or {}
        if case.get("data_empty"):
            lines.append(f"data：期望空对象 / 实际 {data}")
        for expect_key, field in (("expect_page", "page"), ("expect_page_size", "page_size"),
                                  ("expect_total_score", "total_score")):
            if expect_key in case:
                lines.append(f"{field}：期望 {case[expect_key]} / 实际 {data.get(field)}")
        if "expect_total_ge" in case:
            lines.append(f"total：期望 >= {case['expect_total_ge']} / 实际 {data.get('total')}")
        if "expect_items_empty" in case:
            lines.append(f"items：期望空数组 / 实际 {len(data.get('items') or [])} 条")
        if "expect_sorted_asc" in case:
            key = case["expect_sorted_asc"]
            lines.append(f"排序：期望 {key} 升序 / 实际 "
                         f"{[float(item[key]) for item in data.get('items', [])]}")
        if "expect_data_fields" in case:
            lines.append(f"必存在字段：{case['expect_data_fields']}")
        if baseline_total is not None:
            lines.append(f"total 基线：期望 {baseline_total} / 实际 {data.get('total')}")
    else:
        lines.append(f"Content-Type：期望 {case.get('expect_content_type', '-')} / "
                     f"实际 {resp.headers.get('Content-Type')}")
        if "expect_disposition" in case:
            lines.append(f"Content-Disposition：期望包含 {case['expect_disposition']} / "
                         f"实际 {resp.headers.get('Content-Disposition')}")
        if "expect_magic" in case:
            lines.append(f"文件头：期望 {case['expect_magic']} / 实际 {resp.content[:2]!r}")
    if len(responses) > 1:
        lines.append(f"重复请求 {len(responses)} 次工作表数据一致："
                     f"{_same_workbook(responses[0].content, responses[1].content)}")
    allure.attach("\n".join(lines), "断言明细", allure.attachment_type.TEXT)


def _same_workbook(content_a, content_b):
    """比对两个 xlsx 的工作表数据（忽略 docProps 中的生成时间戳）"""
    book_a = openpyxl.load_workbook(BytesIO(content_a))
    book_b = openpyxl.load_workbook(BytesIO(content_b))
    if book_a.sheetnames != book_b.sheetnames:
        return False
    for name in book_a.sheetnames:
        rows_a = [[cell.value for cell in row] for row in book_a[name].iter_rows()]
        rows_b = [[cell.value for cell in row] for row in book_b[name].iter_rows()]
        if rows_a != rows_b:
            return False
    return True


def _assert_all(case, responses, iface, baseline_total=None):
    resp = responses[0]
    assert resp.status_code == case["status"], \
        f"[{case['title']}] 期望 HTTP {case['status']}，实际 {resp.status_code}：{resp.text[:300]}"

    if "field" in case:
        assert_validation_error(resp, case["field"], case.get("msg"), case.get("type"))
        return

    if "expect_content_type" in case or "expect_magic" in case or case.get("expect_sheet_headers"):
        assert resp.headers.get("Content-Type", "").startswith(case.get("expect_content_type", ""))
        if "expect_disposition" in case:
            assert case["expect_disposition"] in resp.headers.get("Content-Disposition", "")
        if "expect_magic" in case:
            assert resp.content[:2] == case["expect_magic"].encode()
        if case.get("expect_sheet_headers"):
            wb = openpyxl.load_workbook(BytesIO(resp.content))
            headers = [cell.value for cell in next(wb[iface["sheet_name"]].iter_rows(min_row=1, max_row=1))]
            assert headers == iface["sheet_headers"], f"模板表头不符：{headers}"
        if len(responses) > 1:
            assert _same_workbook(responses[0].content, responses[1].content), \
                "两次下载的工作表数据不一致"
        return

    body = resp.json()
    if "code" in case:
        assert body.get("code") == case["code"], \
            f"[{case['title']}] code 期望 {case['code']}，实际 {body.get('code')}"
    if "msg" in case:
        assert case["msg"] in body.get("message", ""), \
            f"[{case['title']}] message 未包含「{case['msg']}」：{body.get('message')}"
    if case.get("data_empty"):
        assert body["data"] == {}
    if "token_type" in case:
        assert body["data"]["token_type"] == case["token_type"]
    for path in case.get("expect_data_fields", []):
        assert _pick(body["data"], path), f"[{case['title']}] 字段 {path} 为空"

    data = body.get("data") or {}
    if "expect_total_score" in case:
        assert float(data["total_score"]) == case["expect_total_score"], \
            f"[{case['title']}] total_score 期望 {case['expect_total_score']}，实际 {data['total_score']}"
    if "expect_page" in case:
        assert data["page"] == case["expect_page"]
    if "expect_page_size" in case:
        assert data["page_size"] == case["expect_page_size"]
    if case.get("expect_items_empty"):
        assert data["items"] == []
    if "expect_total_ge" in case:
        assert data["total"] >= case["expect_total_ge"]
    if "expect_sorted_asc" in case:
        scores = [float(item[case["expect_sorted_asc"]]) for item in data["items"]]
        assert scores == sorted(scores), f"排序非升序：{scores}"
    if baseline_total is not None:
        assert data["total"] == baseline_total, \
            f"total 期望 {baseline_total}，实际 {data['total']}"
