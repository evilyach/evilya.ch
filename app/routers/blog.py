from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.database.models import Post
from app.templates import templates
from app.utils import render_markdown

router = APIRouter(prefix="/blog")

PAGE_SIZE = 10


@router.get("", response_class=HTMLResponse)
async def blog_index(
    request: Request,
    db: AsyncSession = Depends(get_db),
    page: int = Query(default=1, ge=1),
):
    total: int = await db.scalar(
        select(func.count()).select_from(Post).where(Post.published == True)
    )
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = min(page, total_pages)

    result = await db.execute(
        select(Post)
        .where(Post.published == True)
        .order_by(Post.created_at.desc())
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
    )
    posts = result.scalars().all()
    return templates.TemplateResponse(
        "blog/index.html",
        {
            "request": request,
            "posts": posts,
            "page": page,
            "total_pages": total_pages,
        },
    )


@router.get("/{slug}", response_class=HTMLResponse)
async def blog_post(slug: str, request: Request, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Post).where(Post.slug == slug, Post.published == True)
    )
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    await db.execute(
        update(Post).where(Post.id == post.id).values(views_count=Post.views_count + 1)
    )
    await db.commit()

    content_html = render_markdown(post.content)
    return templates.TemplateResponse(
        "blog/post.html",
        {"request": request, "post": post, "content_html": content_html},
    )
