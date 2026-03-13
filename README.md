# API 自动化测试框架（企业级示例）

本项目是一个基于 Python + Pytest + Requests + Allure + YAML 的接口自动化测试框架示例，内置分层架构、统一日志、统一异常处理、Token 自动刷新、动态参数解析、Hook 扩展、接口签名与加密等能力。

## 目录结构

```text
API_Autotmatic_CLI
  api
  common
  config
  data
  logs
  service
  testcases
  utils
  conftest.py
  pytest.ini
  requirements.txt
```

## 分层说明

- `api`：接口层，负责拼装参数并调用 HttpClient
- `service`：服务层，负责业务逻辑、数据组装、返回结构
- `testcases`：测试层，负责用例调用、断言、报告输出

## 核心能力说明

### 1. 统一请求封装
文件：`common/http_client.py`
- 统一处理请求、日志、异常
- 支持 Token 自动注入
- 支持 Hook 生命周期

### 2. 统一日志
文件：`common/logger.py`
- 控制台 + 文件双输出
- 自动滚动日志
- 位置：`logs/framework.log`

### 3. 统一异常
文件：`common/exceptions.py`
- 所有异常统一继承 `FrameworkError`

### 4. Token 自动刷新
文件：`common/token_manager.py`
- Token 过期时自动调用登录
- 登录逻辑在 `service/auth_service.py`

### 5. 动态参数解析
文件：`utils/param_resolver.py`
支持以下占位符：
- `${timestamp}`：当前时间戳
- `${uuid}`：随机 UUID
- `${randint(1,100)}`：随机数
- `${env:ENV_NAME}`：读取系统环境变量
- `${config:auth.username}`：读取配置
- `${var:token}`：读取运行期上下文变量

### 6. Hook 机制
文件：`common/hooks.py`
- 请求前 Hook：动态参数、加密、签名
- 响应后 Hook：变量提取
- 用例前/后 Hook：预置或清理操作

### 7. 接口签名
文件：`common/signer.py`
- 支持 HMAC-SHA256 / MD5
- 支持自动注入 timestamp/nonce
- 通过 Hook 注入签名参数

### 8. 加密能力
文件：`common/crypto.py`
- AES / RSA 加解密
- 支持字段级加密

### 9. 断言封装
文件：`common/assertions.py`
- 状态码、JSONPath、Schema、软断言

## 配置说明

配置文件：`config/config.yaml`
- 可切换 `dev/test/prod`
- 支持签名与加密开关

示例：
```yaml
project:
  name: api_test_framework
  env: dev

security:
  sign:
    enabled: false
    algorithm: HMAC-SHA256
    secret: demo-sign-secret
    add_to: header
    key: X-Sign
    timestamp_key: X-Timestamp
    nonce_key: X-Nonce
  crypto:
    enabled: false
    algorithm: AES
    key: 0123456789abcdef
    iv: 0123456789abcdef
    fields:
      - password

environments:
  dev:
    base_url: https://httpbin.org
    timeout: 10
    auth:
      username: demo
      password: secret
      token_expire_seconds: 300
```

## 用例与数据驱动

用例数据在 `data/`：
- `data/login.yaml`
- `data/user.yaml`

示例：
```yaml
cases:
  - name: valid_login
    username: ${config:auth.username}
    password: ${config:auth.password}
    sign:
      enabled: true
      add_to: header
    encrypt:
      enabled: true
      fields:
        - password
```

## 运行方式

安装依赖：
```bash
pip install -r requirements.txt
```

执行测试：
```bash
pytest
```

生成报告：
```bash
allure serve allure-results
```

## 环境切换

方式一：命令行参数
```bash
pytest --env test
```

方式二：系统环境变量
```bash
set ENV=test
pytest
```

## 常见扩展方向

- 增加 JSON Schema 模板库
- 增加用例级前置/后置清理
- 接口 Mock、数据工厂
- CI/CD 集成（Jenkins/GitHub Actions）

---

如果你希望我继续优化（例如：更完整的 Hook 插件化、接口签名模板化、数据驱动参数继承等），告诉我即可。
