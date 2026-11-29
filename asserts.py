import json


class AssertHelper:
    """接口断言助手：把重复的 assert 收口到一个地方"""

    @staticmethod
    def status_code(response, expected, msg=""):
        """校验状态码"""
        assert response.status_code == expected, (
            f"{msg}状态码不符：预期 {expected}，实际 {response.status_code}"
        )

    @staticmethod
    def has_key(data, key, msg=""):
        """校验响应里必须有某个字段"""
        assert key in data, (
            f"{msg}响应缺少字段 '{key}'，实际返回：{data}"
        )

    @staticmethod
    def no_key(data, key, msg=""):
        """校验响应里不能有某个字段"""
        assert key not in data, (
            f"{msg}响应不应包含字段 '{key}'，实际返回：{data}"
        )

    @staticmethod
    def equal(actual, expected, msg=""):
        """校验两个值相等"""
        assert actual == expected, (
            f"{msg}值不符：预期 {expected}，实际 {actual}"
        )

    @staticmethod
    def not_empty(data, key, msg=""):
        """校验某个列表/字段不为空"""
        AssertHelper.has_key(data, key, msg)
        assert len(data[key]) > 0, (
            f"{msg}字段 '{key}' 不能为空，实际：{data[key]}"
        )