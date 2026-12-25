# 共享 fixture：api 为无登录态会话，admin_api 为登录成功后的会话。
import pytest

from api_client import ApiClient
from config import ADMIN


@pytest.fixture(scope="session")
def api() -> ApiClient:
    return ApiClient()


@pytest.fixture(scope="session")
def admin_api(api: ApiClient) -> ApiClient:
    resp = api.login(**ADMIN)
    assert resp.status_code == 200, f"登录失败：{resp.status_code} {resp.text}"
    return api
