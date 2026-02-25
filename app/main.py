from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.logging_config import configure_logging
from app.middleware import AnalyticsMiddleware
from app.routers import admin, blog, feed, public
from app.templates import templates

configure_logging()

app = FastAPI(title=settings.site_title, docs_url=None, redoc_url=None)

app.add_middleware(AnalyticsMiddleware)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(public.router)
app.include_router(blog.router)
app.include_router(admin.router)
app.include_router(feed.router)


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: type[Exception]):
    return templates.TemplateResponse("404.html", {"request": request}, status_code=404)
