import allure
import pytest
from utils.yaml_loader import load_test_data
from utils.param_resolver import resolve_case
from common.assertions import assert_status, assert_jsonpath, assert_not_null


@allure.feature("Auth")
@allure.story("Login")
@pytest.mark.parametrize("case", load_test_data("data/login.yaml"))
def test_login(case, auth_service, runtime_context, hook_manager):
    case = resolve_case(case, runtime_context)
    hook_manager.run_before_case(case, runtime_context)

    with allure.step(f"Login case: {case['name']}"):
        result = auth_service.login(
            case["username"],
            case["password"],
            meta=case,
            runtime_context=runtime_context,
        )
        response = result["response"]

        assert_status(response, 200)
        assert_not_null(result.get("token"))
        assert_jsonpath(response.json(), "$.json.username", case["username"])

    hook_manager.run_after_case(case, runtime_context, response)
