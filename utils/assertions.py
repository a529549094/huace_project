# -*- coding: utf-8 -*-
"""通用业务断言：统一校验业务码、错误提示与参数校验明细"""


def assert_biz_error(resp, status_code, code=None, msg_keyword=None):
    """校验业务异常响应：HTTP 状态码 + 业务 code + message 关键字"""
    assert resp.status_code == status_code, f"期望 HTTP {status_code}，实际 {resp.status_code}：{resp.text}"
    body = resp.json()
    if code is not None:
        assert body.get("code") == code, f"期望 code={code}，实际 {body.get('code')}：{resp.text}"
    if msg_keyword:
        assert msg_keyword in body.get("message", ""), \
            f"message 未包含「{msg_keyword}」，实际：{body.get('message')}"
    return body


def assert_validation_error(resp, field, msg_keyword=None, error_type=None):
    """校验 422 参数校验失败响应，field 为 loc 中出现的字段名（如 username / page / body）"""
    body = resp.json()
    assert resp.status_code == 422, f"期望 HTTP 422，实际 {resp.status_code}：{resp.text}"
    assert body.get("code") == 422, f"期望业务 code=422，实际 {body.get('code')}：{resp.text}"
    assert "校验失败" in body.get("message", ""), f"message 未包含「校验失败」：{body.get('message')}"
    errors = (body.get("data") or {}).get("errors") or []
    matched = [e for e in errors if field in (e.get("loc") or [])]
    assert matched, f"errors 中未找到字段「{field}」的校验失败项，实际：{errors}"
    if error_type:
        assert any(e.get("type") == error_type for e in matched), \
            f"字段「{field}」未出现 type={error_type}，实际：{matched}"
    if msg_keyword:
        assert any(msg_keyword in e.get("msg", "") for e in matched), \
            f"字段「{field}」的 msg 未包含「{msg_keyword}」，实际：{matched}"
    return matched
