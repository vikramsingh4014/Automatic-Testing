import asyncio
import os
import subprocess

import uvicorn
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, StreamingResponse


app = FastAPI(title="Test Automation Dashboard Server")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DASHBOARD_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(DASHBOARD_DIR)

@app.get("/", response_class=HTMLResponse)
def get_dashboard():
    index_path = os.path.join(DASHBOARD_DIR, "index.html")
    if not os.path.exists(index_path):
        return HTMLResponse("Dashboard index.html not found.", status_code=404)
    with open(index_path, encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)

@app.get("/report", response_class=HTMLResponse)
def get_report():
    report_path = os.path.join(DASHBOARD_DIR, "report.html")
    if not os.path.exists(report_path):
        return HTMLResponse(
            "<h3>No HTML report generated yet.</h3><p>Please run the test suite to generate a report.</p>",
            status_code=404
        )
    with open(report_path, encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)

async def test_runner_generator(category: str):
    """
    Spawns pytest in a subprocess and streams output logs in real-time
    using Server-Sent Events (SSE).
    """
    # Execute pytest from the project root
    # Note: On Windows, python -m pytest is more reliable than calling pytest executable directly.
    cmd = ["python", "-m", "pytest"]

    # Map friendly names to pytest markers
    marker_map = {
        "unit": "unit",
        "integration": "integration",
        "api": "api",
        "ui": "ui",
        "kafka": "kafka",
        "pikpart": "pikpart"
    }

    if category in marker_map:
        cmd.extend(["-m", marker_map[category]])

    yield "data: ⚡ Starting test run...\n"
    yield f"data: ⚡ Running command: {' '.join(cmd)}\n\n"

    try:
        # Run subprocess and redirect stderr to stdout to stream both
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            cwd=PROJECT_DIR
        )

        while True:
            line = await process.stdout.readline()
            if not line:
                break
            decoded_line = line.decode("utf-8")
            # Format output for SSE stream
            yield f"data: {decoded_line}"
            # Yielding slowly to ensure frontend receives updates sequentially
            await asyncio.sleep(0.01)

        await process.wait()
        exit_code = process.returncode
        yield f"\ndata: [STATUS] finished with exit code {exit_code}\n\n"
    except Exception as e:
        yield f"data: ❌ Error running tests: {str(e)}\n\n"
        yield "\ndata: [STATUS] finished with exit code -1\n\n"

@app.get("/api/run-tests")
def run_tests(category: str = Query("all")):
    return StreamingResponse(
        test_runner_generator(category),
        media_type="text/event-stream"
    )

if __name__ == "__main__":
    print("Starting Test Automation Dashboard at http://localhost:8080")
    uvicorn.run(app, host="127.0.0.1", port=8080)
