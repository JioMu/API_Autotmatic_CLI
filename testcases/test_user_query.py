import allure
import pytest
from utils.yaml_loader import load_test_data
from utils.param_resolver import resolve_case
from common.assertions import assert_status, assert_jsonpath


@allure.feature("User")
@allure.story("Query User")
@pytest.mark.parametrize("case", load_test_data("data/user.yaml"))
def test_query_user(case, user_service, runtime_context, hook_manager):
    case = resolve_case(case, runtime_context)
    hook_manager.run_before_case(case, runtime_context)

    with allure.step(f"Query user: {case['name']}"):
        result = user_service.query_user(case["user_id"], meta=case)
        response = result["response"]

        assert_status(response, 200)
        assert_jsonpath(response.json(), "$.args.user_id", str(case["user_id"]))

    hook_manager.run_after_case(case, runtime_context, response)
