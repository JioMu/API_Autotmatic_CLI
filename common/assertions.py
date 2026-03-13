import allure
from jsonpath_ng import parse
from jsonschema import validate


# Soft assertion helper to collect multiple failures before raising.
class SoftAssert:
    def __init__(self):
        self._errors = []

    def check(self, condition, message):
        if not condition:
            self._errors.append(message)

    def assert_all(self):
        if self._errors:
            joined = "\n".join(self._errors)
            raise AssertionError(f"Soft assertions failed:\n{joined}")


# Status code assertion with readable error message.
def assert_status(response, expected):
    with allure.step(f"Assert status == {expected}"):
        assert response.status_code == expected, (
            f"status={response.status_code}, body={response.text}"
        )


def assert_equal(actual, expected, message=None):
    with allure.step("Assert equal"):
        msg = message or f"actual={actual}, expected={expected}"
        assert actual == expected, msg


def assert_contains(container, item, message=None):
    with allure.step("Assert contains"):
        msg = message or f"item={item} not in container"
        assert item in container, msg


def assert_not_null(value, message=None):
    with allure.step("Assert not null"):
        msg = message or "value is null"
        assert value is not None, msg


# JSONPath assertion for nested response checks.
def assert_jsonpath(resp_json, expr, expected):
    with allure.step(f"Assert jsonpath {expr} == {expected}"):
        value = parse(expr).find(resp_json)
        actual = value[0].value if value else None
        assert actual == expected, f"jsonpath {expr} actual={actual}"


# JSON Schema validation for response payloads.
def assert_schema(resp_json, schema):
    with allure.step("Assert schema"):
        validate(instance=resp_json, schema=schema)
