"""由 FastAPI 路由生成接口清单和字段字典，不需要运行服务和数据库。"""

import json
from collections import defaultdict
from pathlib import Path

from app.main import app

ROOT = Path(__file__).resolve().parents[1] / "docs"
AREAS = {
    "aviation": "航班运营",
    "identity": "账号及旅客",
    "sales": "交易票务",
    "aftersales": "售后运营",
    "system": "公共框架",
}


def schema_type(s):
    if "$ref" in s:
        return s["$ref"].split("/")[-1]
    if "enum" in s:
        return " / ".join(map(str, s["enum"]))
    if "anyOf" in s:
        return " 或 ".join(map(schema_type, s["anyOf"]))
    if s.get("type") == "array":
        return schema_type(s["items"]) + "[]"
    if s.get("type") == "object" and isinstance(s.get("additionalProperties"), dict):
        return "map[string, " + schema_type(s["additionalProperties"]) + "]"
    return s.get("format", s.get("type", "object"))


def field(s):
    result = schema_type(s)
    for key, label in (
        ("minimum", "≥"),
        ("maximum", "≤"),
        ("exclusiveMinimum", ">"),
        ("minLength", "最短"),
        ("maxLength", "最长"),
        ("default", "默认"),
    ):
        if key in s and s[key] is not None:
            result += f" {label}{s[key]}"
    return result.replace("|", "&#124;")


def body(item):
    schema = item.get("content", {}).get("application/json", {}).get("schema")
    return schema_type(schema) if schema else "—"


def render(spec):
    sections = defaultdict(list)
    for path, ops in spec["paths"].items():
        for method, op in ops.items():
            tag = op["tags"][0]
            area = {"演示登录": "identity", "系统": "system"}.get(
                tag, tag.split(" · ")[0]
            )
            params = [
                p["name"] + ("＊" if p["required"] else "") + " " + field(p["schema"])
                for p in op.get("parameters", [])
            ]
            data = op.get("requestBody", {})
            if data:
                params.append(
                    "JSON" + ("＊" if data.get("required") else "") + " " + body(data)
                )
            status = next(k for k in op["responses"] if k.startswith("2"))
            result = body(op["responses"][status])
            sections[area].append(
                f"| `{method.upper()} {path}` | {op['summary']} | {op['x-access']} | {op['x-stage']} | {'<br>'.join(params) or '—'} | {status} {result} |"
            )
    lines = [
        "# 机票预订系统接口手册",
        "",
        "按路由目录分组。人员分工见 [团队任务书](../AGENTS.md)。由 `python -m tools.export_api` 生成。使用示例见 [联调指南](联调指南.md)，完整约束见 [OpenAPI](openapi.json)。",
        "",
        "＊ 表示必填。花括号内是路径参数，其余散列参数使用查询串，JSON 表示请求体。响应列描述最终成功契约。待实现接口在鉴权和校验通过后返回 501。预览仅返回演示数据或空列表。模拟订单仅在当前进程内有效，不实际扣款或占座。",
        "",
    ]
    for area, title in AREAS.items():
        rows = sections[area]
        lines.extend([f"## {title}（{len(rows)}）", ""])
        if area != "system":
            lines.extend(
                [
                    f"路由目录 `app/api/v1/{area}/`，业务用例目录 `app/application/{area}/`。",
                    "",
                ]
            )
        lines.extend(
            [
                "| 方法及路径 | 功能 | 入口权限 | 状态 | 入参 | 成功响应 |",
                "|---|---|---|---|---|---|",
                *sorted(rows),
                "",
            ]
        )
    lines += [
        "## 请求和响应字段字典",
        "",
        "字段可空和允许省略是两种不同的约束。金额单位为人民币元。",
        "",
    ]
    for name, model in sorted(spec["components"]["schemas"].items()):
        lines.extend(
            [
                f"### {name}",
                "",
                "| 字段 | 必填 | 类型与范围 | 说明 |",
                "|---|---|---|---|",
            ]
        )
        for key, v in model.get("properties", {}).items():
            required = "是" if key in model.get("required", []) else "否"
            description = v.get("description", "").replace("|", "&#124;")
            lines.append(f"| `{key}` | {required} | {field(v)} | {description} |")
        lines.append("")
    return "\n".join(lines)


def export():
    ROOT.mkdir(exist_ok=True)
    spec = app.openapi()
    (ROOT / "openapi.json").write_text(
        json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    (ROOT / "接口文档.md").write_text(render(spec), encoding="utf8")


if __name__ == "__main__":
    export()
