"""The student page."""

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()
_PAGE = (Path(__file__).resolve().parent.parent / "static" / "page.html").read_text("utf-8")


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
async def page() -> str:
    return _PAGE
