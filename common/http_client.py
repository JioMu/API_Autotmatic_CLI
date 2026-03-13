"""HTTP 客户端：统一请求封装、日志与 hook 调用。"""
import requests
from common.logger import get_logger
from common.exceptions import APIError
from common.hooks import RequestContext


# 封装 Requests，支持 token、超时、hook、统一异常。
class HttpClient:
    def __init__(self, base_url, timeout=10, token_manager=None, hook_manager=None, runtime=None):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.token_manager = token_manager
        self.hook_manager = hook_manager
        self.runtime = runtime
        self.logger = get_logger(self.__class__.__name__)

    def _build_headers(self, headers=None, add_auth=True):
        final_headers = {"Content-Type": "application/json"}
        if headers:
            final_headers.update(headers)
        if add_auth and self.token_manager and "Authorization" not in final_headers:
            token = self.token_manager.get_token()
            final_headers["Authorization"] = f"Bearer {token}"
        return final_headers

    def request(self, method, path, params=None, json=None, headers=None, add_auth=True, meta=None):
        url = f"{self.base_url}{path}"

        ctx = RequestContext(
            method=method,
            url=url,
            path=path,
            params=params or {},
            json=json,
            headers=headers or {},
            add_auth=add_auth,
            meta=meta or {},
            runtime=self.runtime,
        )

        if self.hook_manager:
            self.hook_manager.run_before_request(ctx)

        final_headers = self._build_headers(headers=ctx.headers, add_auth=ctx.add_auth)

        self.logger.info(
            f"Request: {ctx.method} {ctx.url} params={ctx.params} json={ctx.json}"
        )
        try:
            response = self.session.request(
                method=ctx.method,
                url=ctx.url,
                params=ctx.params,
                json=ctx.json,
                headers=final_headers,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise APIError(f"Request failed: {exc}") from exc

        self.logger.info(f"Response: {response.status_code} {response.text}")

        if self.hook_manager:
            self.hook_manager.run_after_response(ctx, response)

        if not response.ok:
            raise APIError(f"HTTP {response.status_code}: {response.text}")
        return response

    def get(self, path, params=None, headers=None, add_auth=True, meta=None):
        return self.request(
            "GET", path, params=params, headers=headers, add_auth=add_auth, meta=meta
        )

    def post(self, path, json=None, headers=None, add_auth=True, meta=None):
        return self.request(
            "POST", path, json=json, headers=headers, add_auth=add_auth, meta=meta
        )
