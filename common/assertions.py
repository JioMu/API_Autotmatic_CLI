"""统一断言封装，提供可读、可追踪的断言入口。"""
import allure
from jsonpath_ng import parse
from jsonschema import validate


# 软断言：收集多个失败后统一抛出，便于一次性看到所有问题。
class SoftAssert:
    def __init__(self):
        self._errors = []

    def check(self, condition, message):
        if not condition:
            self._errors.append(message)

    def assert_all(self):
        if self._errors:
            joined = "\n".join(self._errors)
            raise AssertionError(f"软断言失败:\n{joined}")


# 状态码断言，失败时输出响应体便于定位。
def assert_status(response, expected):
    with allure.step(f"断言状态码 == {expected}"):
        assert response.status_code == expected, (
            f"status={response.status_code}, body={response.text}"
        )


# 通用相等断言。
def assert_equal(actual, expected, message=None):
    with allure.step("断言相等"):
        msg = message or f"actual={actual}, expected={expected}"
        assert actual == expected, msg


# 容器包含断言。
def assert_contains(container, item, message=None):
    with allure.step("断言包含"):
        msg = message or f"item={item} 不在容器中"
        assert item in container, msg


# 非空断言。
def assert_not_null(value, message=None):
    with allure.step("断言非空"):
        msg = message or "value 为空"
        assert value is not None, msg


# JSONPath 断言，适合校验深层字段。
def assert_jsonpath(resp_json, expr, expected):
    with allure.step(f"断言 JSONPath {expr} == {expected}"):
        value = parse(expr).find(resp_json)
        actual = value[0].value if value else None
        assert actual == expected, f"jsonpath {expr} actual={actual}"


# JSON Schema 断言，适合结构化校验。
def assert_schema(resp_json, schema):
    with allure.step("断言 JSON Schema"):
        validate(instance=resp_json, schema=schema)
