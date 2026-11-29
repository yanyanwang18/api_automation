import pytest
import requests

from config import Config
from logging_session import LoggingSession


@pytest.fixture(scope="session")
def api_session():
    session = requests.Session()
    session.headers.update({"Content-Type": "Application/json"})

    yield session
    session.close()


@pytest.fixture(scope="session")
def api_session():
    """带 Token 的会话：初始化 -> 登录 -> 绑定 Token -> 供用例使用"""
    session = LoggingSession()
    session.headers.update({"Content-Type": "application/json"})

    # 1. 执行登录
    login_url = f"{Config.BASE_URL}/login"
    payload = {
        "email": "eve.holt@reqres.in",
        "password": "cityslicka",
    }
    resp = session.post(login_url, json=payload, timeout=5)

    # 登录失败直接终止，打印出实际返回
    assert resp.status_code == 200, f"登录失败: {resp.status_code} | {resp.text}"

    # 2. 提取并校验 Token
    token = resp.json().get("token")
    assert token, f"登录成功但没有返回 token，实际响应: {resp.text}"

    # 3. 绑定 Token 到 Session
    session.headers.update({"Authorization": f"Bearer {token}"})
    print(f"\n[鉴权] 登录成功，Token 已绑定: {token}")

    yield session
    session.close()


@pytest.fixture(scope="session")
def public_session():
    """无 Token 的会话：用于鉴权失败场景测试"""
    session = LoggingSession()
    session.headers.update({"Content-Type": "application/json"})
    yield session
    session.close()

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        # 失败时自动附加当前 session 的最后一次请求信息
        # （简化版，实际可从 response 对象取）
        pass