from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_admin_user
from app.database import get_db
from app.database.models import PageView, Post
from app.routers.admin import auth, posts
from app.templates import templates

router = APIRouter(prefix="/admin")
router.include_router(auth.router)
router.include_router(posts.router)


@router.get("", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    db: AsyncSession = Depends(get_db),
    admin: str = Depends(get_admin_user),
):
    total_views_result = await db.execute(select(func.count()).select_from(PageView))
    total_views = total_views_result.scalar_one()

    unique_visitors_result = await db.execute(
        select(func.count(func.distinct(PageView.ip_hash))).select_from(PageView)
    )
    unique_visitors = unique_visitors_result.scalar_one()

    total_posts_result = await db.execute(select(func.count()).select_from(Post))
    total_posts = total_posts_result.scalar_one()

    published_posts_result = await db.execute(
        select(func.count()).select_from(Post).where(Post.published == True)  # noqa: E712
    )
    published_posts = published_posts_result.scalar_one()

    top_posts_result = await db.execute(
        select(Post)
        .where(Post.published == True)  # noqa: E712
        .order_by(Post.views_count.desc())
        .limit(5)
    )
    top_posts = top_posts_result.scalars().all()

    return templates.TemplateResponse(
        "admin/dashboard.html",
        {
            "request": request,
            "total_views": total_views,
            "unique_visitors": unique_visitors,
            "total_posts": total_posts,
            "published_posts": published_posts,
            "top_posts": top_posts,
        },
    )
