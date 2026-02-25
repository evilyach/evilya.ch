from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_admin_user
from app.database import get_db
from app.database.models import Post
from app.templates import templates
from app.utils import auto_excerpt, slugify

router = APIRouter()


@router.get("/posts", response_class=HTMLResponse)
async def posts_list(
    request: Request,
    db: AsyncSession = Depends(get_db),
    admin: str = Depends(get_admin_user),
):
    result = await db.execute(select(Post).order_by(Post.created_at.desc()))
    posts = result.scalars().all()
    return templates.TemplateResponse(
        "admin/posts.html", {"request": request, "posts": posts}
    )


@router.get("/posts/new", response_class=HTMLResponse)
async def new_post_form(request: Request, admin: str = Depends(get_admin_user)):
    return templates.TemplateResponse(
        "admin/post_form.html", {"request": request, "post": None, "error": None}
    )


@router.post("/posts")
async def create_post(
    request: Request,
    db: AsyncSession = Depends(get_db),
    admin: str = Depends(get_admin_user),
    title: str = Form(...),
    slug: str = Form(""),
    content: str = Form(...),
    excerpt: str = Form(""),
    published: str = Form("off"),
):
    final_slug = slug.strip() or slugify(title)
    existing = await db.execute(select(Post).where(Post.slug == final_slug))
    if existing.scalar_one_or_none():
        return templates.TemplateResponse(
            "admin/post_form.html",
            {
                "request": request,
                "post": None,
                "error": f"Slug '{final_slug}' already exists. Choose a different one.",
            },
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )

    post = Post(
        title=title,
        slug=final_slug,
        content=content,
        excerpt=excerpt.strip() or auto_excerpt(content),
        published=published == "on",
    )
    db.add(post)
    await db.commit()
    return RedirectResponse(url="/admin/posts", status_code=status.HTTP_302_FOUND)


@router.get("/posts/{post_id}/edit", response_class=HTMLResponse)
async def edit_post_form(
    post_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    admin: str = Depends(get_admin_user),
):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return templates.TemplateResponse(
        "admin/post_form.html", {"request": request, "post": post, "error": None}
    )


@router.post("/posts/{post_id}")
async def update_post(
    post_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    admin: str = Depends(get_admin_user),
    title: str = Form(...),
    slug: str = Form(""),
    content: str = Form(...),
    excerpt: str = Form(""),
    published: str = Form("off"),
):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    final_slug = slug.strip() or slugify(title)
    existing = await db.execute(
        select(Post).where(Post.slug == final_slug, Post.id != post_id)
    )
    if existing.scalar_one_or_none():
        return templates.TemplateResponse(
            "admin/post_form.html",
            {
                "request": request,
                "post": post,
                "error": f"Slug '{final_slug}' is already used by another post.",
            },
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )

    post.title = title
    post.slug = final_slug
    post.content = content
    post.excerpt = excerpt.strip() or auto_excerpt(content)
    post.published = published == "on"
    await db.commit()
    return RedirectResponse(url="/admin/posts", status_code=status.HTTP_302_FOUND)


@router.post("/posts/{post_id}/delete")
async def delete_post(
    post_id: int,
    db: AsyncSession = Depends(get_db),
    admin: str = Depends(get_admin_user),
):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    await db.delete(post)
    await db.commit()
    return RedirectResponse(url="/admin/posts", status_code=status.HTTP_302_FOUND)


@router.post("/posts/{post_id}/toggle")
async def toggle_publish(
    post_id: int,
    db: AsyncSession = Depends(get_db),
    admin: str = Depends(get_admin_user),
):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.published = not post.published
    await db.commit()
    return RedirectResponse(url="/admin/posts", status_code=status.HTTP_302_FOUND)
