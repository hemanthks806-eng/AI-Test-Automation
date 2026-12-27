import re
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from src.html_report import REPORT_DIR, create_html_report
from src.logger import LOG_DIR, logger, setup_logging
from src.system_info import SystemValidator

PAGE_FILE = Path(__file__).resolve().parent / "page.html"


@asynccontextmanager
async def lifespan(app):
    setup_logging(app.state.log_dir)
    yield


app = FastAPI(title="System Validation API", lifespan=lifespan)
app.state.report_dir = REPORT_DIR
app.state.log_dir = LOG_DIR


@app.get("/", include_in_schema=False)
def get_page():
    return FileResponse(PAGE_FILE)


@app.get("/api/system")
def get_system():
    return SystemValidator().get_details()


@app.post("/api/validate")
def validate():
    validator = SystemValidator()
    results = validator.run_all_checks()
    report_file = create_html_report(validator, results, app.state.report_dir)
    logger.info("HTML report saved: %s", report_file)
    return {
        "overall": validator.overall_status,
        "results": results,
        "details": validator.get_details(),
        "report": f"/api/reports/{report_file.name}",
    }


@app.get("/api/reports/{name}")
def get_report(name: str):
    # only names made by create_html_report, so no other file on the PC can be opened
    if not re.fullmatch(r"system_validation_[0-9_-]+\.html", name):
        raise HTTPException(404, "Report not found")
    report_file = app.state.report_dir / name
    if not report_file.is_file():
        raise HTTPException(404, "Report not found")
    return FileResponse(report_file)
