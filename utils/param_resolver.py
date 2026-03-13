import os
import re
import time
import uuid
import random
from copy import deepcopy

# Pattern for ${placeholder}.
pattern = re.compile(r"\$\{([^}]+)\}")


def _resolve_expr(expr, ctx):
    if expr == "timestamp":
        return str(int(time.time()))
    if expr == "uuid":
        return uuid.uuid4().hex
    if expr.startswith("randint(") and expr.endswith(")"):
        a, b = map(int, expr[8:-1].split(","))
        return str(random.randint(a, b))
    if expr.startswith("env:"):
        return os.getenv(expr[4:], "")
    if expr.startswith("config:"):
        keys = expr[7:].split(".")
        data = ctx.config
        for k in keys:
            data = data.get(k, "") if isinstance(data, dict) else ""
        return str(data)
    if expr.startswith("var:"):
        return str(ctx.get(expr[4:], ""))
    return "${" + expr + "}"


def resolve_value(value, ctx):
    if not isinstance(value, str):
        return value

    def repl(match):
        return _resolve_expr(match.group(1), ctx)

    return pattern.sub(repl, value)


def resolve_data(data, ctx):
    if isinstance(data, dict):
        return {k: resolve_data(v, ctx) for k, v in data.items()}
    if isinstance(data, list):
        return [resolve_data(i, ctx) for i in data]
    return resolve_value(data, ctx)


# Resolve a full test case and keep the original intact.
def resolve_case(case, ctx):
    return resolve_data(deepcopy(case), ctx)
