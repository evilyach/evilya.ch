import logging

from app.database import AsyncSessionLocal
from app.database.models import PageView
from app.utils import hash_ip

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request

logger = logging.getLogger(__name__)


SKIP_PREFIXES = ("/static", "/admin", "/feed.xml", "/favicon.ico")


class AnalyticsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint):
        response = await call_next(request)

        path = request.url.path
        if (
            not any(path.startswith(p) for p in SKIP_PREFIXES)
            and request.method == "GET"
        ):
            ip = request.client.host if request.client else "unknown"
            ua = request.headers.get("user-agent", "")[:512]
            try:
                async with AsyncSessionLocal() as session:
                    session.add(PageView(path=path, ip_hash=hash_ip(ip), user_agent=ua))
                    await session.commit()
            except Exception:
                logger.warning("Analytics write failed", exc_info=True)

        return response
