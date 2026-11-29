import json

import allure
import allure_commons.utils
import pytest
import yaml
from jinja2.nodes import With
from pygments.lexers import data

from asserts import AssertHelper
from config import Config
from logger import setup_logger,get_log_content


setup_logger()   # 在文件顶部调用一次即可


# 读取YAML数据的通用工具函数
def load_yaml(path):
    with open(path, encoding='utf-8') as f:
        import yaml
        return yaml.safe_load(f)

def pretty_json(response):
    try:
        return json.dumps(response.json(), ensure_ascii=False)
    except Exception:
        return response.text

@allure.feature("用户登录")

@pytest.mark.parametrize("case",load_yaml("data/login_cases.yaml"),ids=lambda c:c["case_name"])
def test_login_flow(case,public_session):
    allure.dynamic.title(f"登录测试 - {case['case_name']}")

    url = f"{Config.BASE_URL}/login"
    payload = case["payload"]

    with allure.step(f"步骤1:发起登录请求({url})"):
        response = public_session.post(url, json=payload,timeout=5)

        allure.attach(
            allure_commons.utils.represent(payload),
            name="请求体(JSON)",
            attachment_type=allure.attachment_type.JSON,
        )

        allure.attach(
            response.text,
            name="响应体(JSON)",
            attachment_type=allure.attachment_type.JSON,
        )

    with allure.step("步骤2：校验响应数据"):

        AssertHelper.status_code(response,case["expected_code"],msg = f"[{case['case_name']}]")

    if "expected_msg" in case:
        actual_msg = response.json().get("error","")
        assert case["expected_msg"] in actual_msg,(
            f"用例'{case['case_name']}'错误信息不符:"
            f"预期包含'{case['expected_msg']}',实际'{actual_msg}'"
        )

        allure.attach(get_log_content(),name="运行日志",attachment_type=allure.attachment_type.TEXT)

def test_get_users(api_session):
    url = f"{Config.BASE_URL}/users"


    response = api_session.get(url, timeout=5)

    print(f"\n[实际返回] get_users:"
        f"{response.status_code} | {pretty_json(response)[:200]}")


    data = response.json()
    # 第一层：接口通不通
    AssertHelper.status_code(response, 200)
        # 第二层：结构对不对（先校验再取数据，避免 KeyError）
    AssertHelper.has_key(data,"data")
        # 第三层：数据有没有
    AssertHelper.not_empty(data,"data")
        # 第四层：字段全不全
    AssertHelper.has_key(data["data"][0],"id")
    allure.attach(get_log_content(), name="运行日志", attachment_type=allure.attachment_type.TEXT)

@allure.story("鉴权校验")
@allure.severity(allure.severity_level.BLOCKER)
def test_get_users_without_token(public_session):
    url = f"{Config.BASE_URL}/users"
    response = public_session.get(url, timeout=5)

    print(f"\n[实际返回] get_users_without_token:{response.status_code}")

    AssertHelper.status_code(response, 401,msg="[无Token鉴权]")
    assert "未授权" in response.json().get("error", ""), "错误信息应提示未授权"
    allure.attach(get_log_content(), name="运行日志", attachment_type=allure.attachment_type.TEXT)
