"""
tests/test_contracts/test_wx_speak_contract.py — 小程序口语对练契约（2026-08-24）
"""
from __future__ import annotations


def test_wx_speak_start_contract(client, auth_headers):
    res = client.post("/api/wx/speak/practice/start", headers=auth_headers)
    if res.status_code == 200:
        body = res.json()
        required = {"session_id", "part", "part_label", "topic_id", "topic", "question", "vocab", "sample_answer", "tips"}
        missing = required - body.keys()
        assert not missing, f"start 响应缺字段: {missing}; 实际: {body.keys()}"


def test_wx_speak_submit_unauthenticated(client):
    res = client.post("/api/wx/speak/practice/submit", json={})
    assert res.status_code in (401, 403, 422)


def test_wx_speak_history_contract(client, auth_headers):
    res = client.get("/api/wx/speak/practice/history", headers=auth_headers)
    if res.status_code == 200:
        body = res.json()
        assert "items" in body


def test_wx_speak_record_detail_route_exists(client, auth_headers):
    """详情路由必须注册。

    路由是 ``GET /api/wx/speak/practice/{record_id}``。请求一个不存在的
    record_id 返回 404（"记录不存在"）是**正确**行为，所以这里不能用
    404 区分"路由没注册"和"记录不存在"——两者都是 404。

    改为直接查 app 的路由表，确认该路径确实被注册了。
    """
    from ielts_buddy.web.routers import wx_speak

    paths = {getattr(r, "path", None) for r in wx_speak.router.routes}
    assert "/api/wx/speak/practice/{record_id}" in paths


def test_wx_speak_endpoints_all_exist(client, auth_headers):
    from ielts_buddy.web.routers import wx_speak

    paths = {getattr(r, "path", None) for r in wx_speak.router.routes}
    expected = {
        "/api/wx/speak/practice/start",
        "/api/wx/speak/practice/submit",
        "/api/wx/speak/practice/history",
        "/api/wx/speak/practice/{record_id}",
    }
    missing = expected - paths
    assert not missing, f"缺少路由: {missing}; 实际: {sorted(p for p in paths if p)}"