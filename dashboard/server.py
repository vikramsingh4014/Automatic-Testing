import asyncio
import json
import os
import subprocess

import uvicorn
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse


app = FastAPI(title="Test Automation Dashboard Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DASHBOARD_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(DASHBOARD_DIR)
CATALOG_PATH = os.path.join(DASHBOARD_DIR, "pikpart_catalog.json")


def decode_output_line(raw_line: bytes) -> str:
    """Decode subprocess output safely on Windows (handles box-drawing chars)."""
    for encoding in ("utf-8", "cp1252", "latin-1"):
        try:
            return raw_line.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw_line.decode("utf-8", errors="replace")


def build_pytest_command(category: str) -> list[str]:
    cmd = ["python", "-m", "pytest", "-s", "-v"]

    suite_map = {
        "pikpart_login": ["tests/pikpart/test_login.py"],
        "pikpart_cart": ["tests/pikpart/test_cart.py", "tests/pikpart/test_ecom_retail.py::test_ret_add_available_product_to_cart"],
        "pikpart_checkout": [
            "tests/pikpart/test_checkout.py",
            "tests/pikpart/test_e2e.py",
            "tests/pikpart/test_address.py",
            "tests/pikpart/test_final_flow.py",
        ],
        "pikpart_payment": [
            "tests/pikpart/test_payment_status.py",
            "tests/pikpart/test_pay.py",
        ],
        "pikpart_e2e": [
            "tests/pikpart/test_e2e.py",
            "tests/pikpart/test_checkout.py",
            "tests/pikpart/test_payment_status.py::test_payment_status_flow[SUCCESS]",
        ],
        "pikpart_retail": ["tests/pikpart/test_ecom_retail.py"],
        "pikpart_debug": [
            "tests/pikpart/test_debug_homepage.py",
            "tests/pikpart/test_debug_search.py",
            "tests/pikpart/test_debug_cart.py",
        ],
    }

    marker_map = {
        "unit": "unit",
        "integration": "integration",
        "api": "api",
        "ui": "ui",
        "kafka": "kafka",
        "pikpart": "pikpart",
    }

    if category == "all":
        return cmd

    if category in suite_map:
        return cmd + suite_map[category]

    if category in marker_map:
        return cmd + ["-m", marker_map[category]]

    return cmd


@app.get("/", response_class=HTMLResponse)
def get_dashboard():
    index_path = os.path.join(DASHBOARD_DIR, "index.html")
    if not os.path.exists(index_path):
        return HTMLResponse("Dashboard index.html not found.", status_code=404)
    with open(index_path, encoding="utf-8") as f:
        return HTMLResponse(content=f.read(), status_code=200)


@app.get("/report", response_class=HTMLResponse)
def get_report():
    report_path = os.path.join(DASHBOARD_DIR, "report.html")
    if not os.path.exists(report_path):
        return HTMLResponse(
            "<h3>No HTML report generated yet.</h3><p>Please run the test suite to generate a report.</p>",
            status_code=404,
        )
    with open(report_path, encoding="utf-8") as f:
        return HTMLResponse(content=f.read(), status_code=200)


@app.get("/api/pikpart-catalog")
def get_pikpart_catalog():
    if not os.path.exists(CATALOG_PATH):
        return JSONResponse({"suites": [], "test_cases": []})
    with open(CATALOG_PATH, encoding="utf-8") as f:
        return JSONResponse(json.load(f))


async def test_runner_generator(category: str):
    cmd = build_pytest_command(category)

    yield "data: ⚡ Starting test run...\n"
    yield f"data: ⚡ Running command: {' '.join(cmd)}\n\n"

    try:
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            cwd=PROJECT_DIR,
        )

        while True:
            line = await process.stdout.readline()
            if not line:
                break
            decoded_line = decode_output_line(line)
            yield f"data: {decoded_line}"
            await asyncio.sleep(0.01)

        await process.wait()
        exit_code = process.returncode
        yield f"\ndata: [STATUS] finished with exit code {exit_code}\n\n"
    except Exception as exc:
        yield f"data: ❌ Error running tests: {str(exc)}\n\n"
        yield "\ndata: [STATUS] finished with exit code -1\n\n"


@app.get("/api/run-tests")
def run_tests(category: str = Query("all")):
    return StreamingResponse(
        test_runner_generator(category),
        media_type="text/event-stream",
    )


if __name__ == "__main__":
    print("Starting Test Automation Dashboard at http://localhost:8080")
    uvicorn.run(app, host="127.0.0.1", port=8080)
