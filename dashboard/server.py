import asyncio
import json
import os
import queue
import subprocess
import sys
import threading
import uuid

import uvicorn
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles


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
SCREENSHOT_DIR = os.path.join(DASHBOARD_DIR, "failure_screenshots")
OTP_DIR = os.path.join(DASHBOARD_DIR, "runtime_otps")
PIKPART_APP_URL = "https://www.pikpart.com/"

os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(OTP_DIR, exist_ok=True)
app.mount("/screenshots", StaticFiles(directory=SCREENSHOT_DIR), name="screenshots")


def decode_output_line(raw_line: bytes) -> str:
    """Decode subprocess output safely on Windows (handles box-drawing chars)."""
    for encoding in ("utf-8", "cp1252", "latin-1"):
        try:
            return raw_line.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw_line.decode("utf-8", errors="replace")


def build_pytest_command(category: str) -> list[str]:
    cmd = [sys.executable, "-m", "pytest", "-s", "-v"]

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


def list_failure_screenshots() -> list[dict[str, str]]:
    if not os.path.exists(SCREENSHOT_DIR):
        return []

    screenshots = []
    for filename in os.listdir(SCREENSHOT_DIR):
        if not filename.lower().endswith(".png"):
            continue

        file_path = os.path.join(SCREENSHOT_DIR, filename)
        screenshots.append(
            {
                "name": filename,
                "url": f"/screenshots/{filename}",
                "created": str(os.path.getmtime(file_path)),
            }
        )

    return sorted(screenshots, key=lambda item: item["created"], reverse=True)


def stream_process_lines(cmd: list[str], env: dict[str, str], output_queue: queue.Queue):
    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            cwd=PROJECT_DIR,
            env=env,
            shell=False,
        )

        if process.stdout is not None:
            for line in iter(process.stdout.readline, b""):
                if not line:
                    break
                output_queue.put(("line", decode_output_line(line)))

        process.wait()
        output_queue.put(("status", process.returncode))
    except Exception as exc:
        output_queue.put(("error", str(exc)))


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


@app.get("/api/live-app")
def get_live_app():
    return JSONResponse(
        {
            "name": "Pikpart Production",
            "url": PIKPART_APP_URL,
            "screenshots": list_failure_screenshots(),
        }
    )


@app.get("/api/submit-otp")
def submit_otp(run_id: str = Query(...), otp: str = Query(...)):
    clean_otp = "".join(ch for ch in otp if ch.isdigit())[:6]
    if len(clean_otp) != 6:
        return JSONResponse({"ok": False, "error": "OTP must be 6 digits."}, status_code=400)

    otp_path = os.path.join(OTP_DIR, f"{run_id}.txt")
    with open(otp_path, "w", encoding="utf-8") as f:
        f.write(clean_otp)

    return JSONResponse({"ok": True})


async def test_runner_generator(category: str):
    cmd = build_pytest_command(category)
    run_id = uuid.uuid4().hex
    otp_file = os.path.join(OTP_DIR, f"{run_id}.txt")

    if os.path.exists(otp_file):
        os.remove(otp_file)

    yield "data: ⚡ Starting test run...\n"
    yield f"data: ⚡ Running command: {' '.join(cmd)}\n\n"
    yield f"data: [RUN_ID] {run_id}\n\n"
    yield f"data: [LIVE_APP] {PIKPART_APP_URL}\n\n"

    try:
        env = os.environ.copy()
        env.setdefault("PIKPART_HEADLESS", "false")
        env.setdefault("PIKPART_SLOW_MO", "250")
        env.setdefault("PIKPART_SCREENSHOT_DIR", SCREENSHOT_DIR)
        env["PIKPART_OTP_FILE"] = otp_file
        env["PYTHONUNBUFFERED"] = "1"

        output_queue = queue.Queue()
        runner_thread = threading.Thread(
            target=stream_process_lines,
            args=(cmd, env, output_queue),
            daemon=True,
        )
        runner_thread.start()

        exit_code = None
        while exit_code is None:
            try:
                item_type, payload = output_queue.get(timeout=0.1)
            except queue.Empty:
                await asyncio.sleep(0.05)
                continue

            if item_type == "line":
                yield f"data: {payload}"
            elif item_type == "status":
                exit_code = payload
            elif item_type == "error":
                raise RuntimeError(payload)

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
