import argparse
import json
import os
from datetime import date, datetime
from typing import Any

from fastmcp import FastMCP
from tcms_api import TCMS

mcp = FastMCP("kiwi-tcms")


def clean_response(data: Any) -> Any:
    return json.loads(json.dumps(data, default=str))


_tcms_config: dict[str, str | None] | None = None
_tcms_instance = None


def get_rpc() -> Any:
    global _tcms_instance, _tcms_config

    if _tcms_instance is None:
        if _tcms_config is None:
            url = os.environ.get("KIWI_TCMS_URL")
            username = os.environ.get("KIWI_TCMS_USERNAME")
            password = os.environ.get("KIWI_TCMS_PASSWORD")

            if url:
                _tcms_config = {
                    "url": url,
                    "username": username,
                    "password": password,
                }

        if _tcms_config is None or not _tcms_config.get("url"):
            raise RuntimeError(
                "TCMS not configured. "
                "Call configure() with url, username, and password, "
                "or set KIWI_TCMS_URL environment variable."
            )

        url = _tcms_config["url"]
        if not url.endswith("/json-rpc/"):
            url = url.rstrip("/") + "/json-rpc/"

        _tcms_instance = TCMS(
            url, _tcms_config.get("username"), _tcms_config.get("password")
        )

    return _tcms_instance.exec


@mcp.tool()
def configure(
    url: str | None = None, username: str | None = None, password: str | None = None
) -> str:
    global _tcms_config, _tcms_instance

    base_config = {
        "url": os.environ.get("KIWI_TCMS_URL"),
        "username": os.environ.get("KIWI_TCMS_USERNAME"),
        "password": os.environ.get("KIWI_TCMS_PASSWORD"),
    }

    merged_config = {
        "url": url if url is not None else base_config["url"],
        "username": username if username is not None else base_config["username"],
        "password": password if password is not None else base_config["password"],
    }

    if not merged_config["url"]:
        raise RuntimeError(
            "KIWI_TCMS_URL is required. "
            "Either set it as environment variable on the server "
            "or provide it via configure(url=...)"
        )

    _tcms_config = merged_config
    _tcms_instance = None

    try:
        rpc = get_rpc()
        version_info = rpc.Version.filter({})
        return f"Successfully connected to Kiwi TCMS. Found {len(version_info)} versions."
    except Exception as e:
        _tcms_config = None
        _tcms_instance = None
        raise RuntimeError(f"Failed to connect: {e}") from e


@mcp.tool()
def testcase_filter(
    pk: int | None = None, summary: str | None = None, category: int | None = None
) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if summary is not None:
        query["summary"] = summary
    if category is not None:
        query["category"] = category
    result = rpc.TestCase.filter(query)
    return clean_response(result)


@mcp.tool()
def testcase_get(case_id: int) -> dict | None:
    rpc = get_rpc()
    results = rpc.TestCase.filter({"pk": case_id})
    result = results[0] if results else None
    return clean_response(result)


@mcp.tool()
def testcase_create(
    summary: str,
    category: int,
    priority: int,
    case_status: int,
    text: str | None = None,
    notes: str | None = None,
    is_automated: bool = True,
) -> dict:
    rpc = get_rpc()
    data: dict[str, Any] = {
        "summary": summary,
        "category": category,
        "priority": priority,
        "case_status": case_status,
        "is_automated": is_automated,
    }
    if text is not None:
        data["text"] = text
    if notes is not None:
        data["notes"] = notes
    result = rpc.TestCase.create(data)
    return clean_response(result)


@mcp.tool()
def testcase_update(
    case_id: int,
    summary: str | None = None,
    text: str | None = None,
    notes: str | None = None,
    is_automated: bool | None = None,
) -> dict:
    rpc = get_rpc()
    data: dict[str, Any] = {}
    if summary is not None:
        data["summary"] = summary
    if text is not None:
        data["text"] = text
    if notes is not None:
        data["notes"] = notes
    if is_automated is not None:
        data["is_automated"] = is_automated
    result = rpc.TestCase.update(case_id, data)
    return clean_response(result)


@mcp.tool()
def testplan_filter(
    pk: int | None = None, name: str | None = None, product: int | None = None
) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if name is not None:
        query["name"] = name
    if product is not None:
        query["product"] = product
    result = rpc.TestPlan.filter(query)
    return clean_response(result)


@mcp.tool()
def testplan_get(plan_id: int) -> dict | None:
    rpc = get_rpc()
    results = rpc.TestPlan.filter({"pk": plan_id})
    result = results[0] if results else None
    return clean_response(result)


@mcp.tool()
def testplan_create(
    name: str,
    product: int,
    product_version: int,
    type: int,
    text: str | None = None,
    is_active: bool = True,
) -> dict:
    rpc = get_rpc()
    data: dict[str, Any] = {
        "name": name,
        "product": product,
        "product_version": product_version,
        "type": type,
        "is_active": is_active,
    }
    if text is not None:
        data["text"] = text
    result = rpc.TestPlan.create(data)
    return clean_response(result)


@mcp.tool()
def testplan_add_case(plan_id: int, case_id: int) -> None:
    rpc = get_rpc()
    rpc.TestPlan.add_case(plan_id, case_id)


@mcp.tool()
def testrun_filter(
    pk: int | None = None, summary: str | None = None, plan: int | None = None
) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if summary is not None:
        query["summary"] = summary
    if plan is not None:
        query["plan"] = plan
    result = rpc.TestRun.filter(query)
    return clean_response(result)


@mcp.tool()
def testrun_get(run_id: int) -> dict | None:
    rpc = get_rpc()
    results = rpc.TestRun.filter({"pk": run_id})
    result = results[0] if results else None
    return clean_response(result)


@mcp.tool()
def testrun_create(
    summary: str,
    plan: int,
    build: int,
    manager: int,
    default_tester: int | None = None,
) -> dict:
    rpc = get_rpc()
    data: dict[str, Any] = {
        "summary": summary,
        "plan": plan,
        "build": build,
        "manager": manager,
    }
    if default_tester is not None:
        data["default_tester"] = default_tester
    result = rpc.TestRun.create(data)
    return clean_response(result)


@mcp.tool()
def testrun_add_case(run_id: int, case_id: int) -> list[dict]:
    rpc = get_rpc()
    result = rpc.TestRun.add_case(run_id, case_id)
    result_list = result if isinstance(result, list) else [result]
    return clean_response(result_list)


@mcp.tool()
def testrun_update(
    run_id: int,
    summary: str | None = None,
    stop_date: str | None = None,
) -> dict:
    rpc = get_rpc()
    data: dict[str, Any] = {}
    if summary is not None:
        data["summary"] = summary
    if stop_date is not None:
        data["stop_date"] = stop_date
    result = rpc.TestRun.update(run_id, data)
    return clean_response(result)


@mcp.tool()
def testexecution_filter(
    pk: int | None = None, run: int | None = None, case: int | None = None
) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if run is not None:
        query["run"] = run
    if case is not None:
        query["case"] = case
    result = rpc.TestExecution.filter(query)
    return clean_response(result)


@mcp.tool()
def testexecution_get(execution_id: int) -> dict | None:
    rpc = get_rpc()
    results = rpc.TestExecution.filter({"pk": execution_id})
    result = results[0] if results else None
    return clean_response(result)


@mcp.tool()
def testexecution_update(
    execution_id: int,
    status: int | None = None,
    comment: str | None = None,
    start_date: str | None = None,
    stop_date: str | None = None,
) -> dict:
    rpc = get_rpc()
    data: dict[str, Any] = {}
    if status is not None:
        data["status"] = status
    if start_date is not None:
        data["start_date"] = start_date
    if stop_date is not None:
        data["stop_date"] = stop_date
    result = rpc.TestExecution.update(execution_id, data)
    if comment:
        rpc.TestExecution.add_comment(execution_id, comment)
    return clean_response(result)


@mcp.tool()
def testexecution_add_comment(execution_id: int, comment: str) -> None:
    rpc = get_rpc()
    rpc.TestExecution.add_comment(execution_id, comment)


@mcp.tool()
def product_filter(pk: int | None = None, name: str | None = None) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if name is not None:
        query["name"] = name
    result = rpc.Product.filter(query)
    return clean_response(result)


@mcp.tool()
def product_get(product_id: int) -> dict | None:
    rpc = get_rpc()
    results = rpc.Product.filter({"pk": product_id})
    result = results[0] if results else None
    return clean_response(result)


@mcp.tool()
def product_create(
    name: str, classification: int, description: str | None = None
) -> dict:
    rpc = get_rpc()
    data: dict[str, Any] = {"name": name, "classification": classification}
    if description is not None:
        data["description"] = description
    result = rpc.Product.create(data)
    return clean_response(result)


@mcp.tool()
def version_filter(
    pk: int | None = None, product: int | None = None, value: str | None = None
) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if product is not None:
        query["product"] = product
    if value is not None:
        query["value"] = value
    result = rpc.Version.filter(query)
    return clean_response(result)


@mcp.tool()
def version_get(version_id: int) -> dict | None:
    rpc = get_rpc()
    results = rpc.Version.filter({"pk": version_id})
    result = results[0] if results else None
    return clean_response(result)


@mcp.tool()
def version_create(product: int, value: str) -> dict:
    rpc = get_rpc()
    result = rpc.Version.create({"product": product, "value": value})
    return clean_response(result)


@mcp.tool()
def build_filter(
    pk: int | None = None, version: int | None = None, name: str | None = None
) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if version is not None:
        query["version"] = version
    if name is not None:
        query["name"] = name
    result = rpc.Build.filter(query)
    return clean_response(result)


@mcp.tool()
def build_get(build_id: int) -> dict | None:
    rpc = get_rpc()
    results = rpc.Build.filter({"pk": build_id})
    result = results[0] if results else None
    return clean_response(result)


@mcp.tool()
def build_create(
    name: str, version: int, is_active: bool = True
) -> dict:
    rpc = get_rpc()
    result = rpc.Build.create({"name": name, "version": version, "is_active": is_active})
    return clean_response(result)


@mcp.tool()
def category_filter(
    pk: int | None = None, product: int | None = None, name: str | None = None
) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if product is not None:
        query["product"] = product
    if name is not None:
        query["name"] = name
    result = rpc.Category.filter(query)
    return clean_response(result)


@mcp.tool()
def priority_filter(pk: int | None = None, value: str | None = None) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if value is not None:
        query["value"] = value
    result = rpc.Priority.filter(query)
    return clean_response(result)


@mcp.tool()
def testcasestatus_filter(pk: int | None = None, name: str | None = None) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if name is not None:
        query["name"] = name
    result = rpc.TestCaseStatus.filter(query)
    return clean_response(result)


@mcp.tool()
def testexecutionstatus_filter(
    pk: int | None = None, name: str | None = None
) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if name is not None:
        query["name"] = name
    result = rpc.TestExecutionStatus.filter(query)
    return clean_response(result)


@mcp.tool()
def plantype_filter(pk: int | None = None, name: str | None = None) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if name is not None:
        query["name"] = name
    result = rpc.PlanType.filter(query)
    return clean_response(result)


@mcp.tool()
def classification_filter(
    pk: int | None = None, name: str | None = None
) -> list[dict]:
    rpc = get_rpc()
    query: dict[str, Any] = {}
    if pk is not None:
        query["pk"] = pk
    if name is not None:
        query["name"] = name
    result = rpc.Classification.filter(query)
    return clean_response(result)


def main():
    parser = argparse.ArgumentParser(description="Kiwi TCMS MCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "http", "sse"],
        default="http",
        help="Transport mode (default: http)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=3000,
        help="Port for HTTP/SSE mode (default: 3000)",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host for HTTP/SSE mode (default: 127.0.0.1)",
    )
    args = parser.parse_args()

    if args.transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
