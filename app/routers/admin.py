from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from app.templates import templates
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import create_access_token, get_admin_user, verify_password
from app.config import settings
from app.database import get_db
from app.models import PageView, Post
from app.utils import auto_excerpt, slugify

router = APIRouter(prefix="/admin")


# ── Auth ────────────────────────────────────────────────────────────────────


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(
        "admin/login.html", {"request": request, "error": None}
    )


@router.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    if username != settings.admin_username or not verify_password(
        password, settings.admin_password_hash
    ):
        return templates.TemplateResponse(
            "admin/login.html",
            {"request": request, "error": "Invalid credentials"},
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    token = create_access_token({"sub": username})
    response = RedirectResponse(url="/admin", status_code=status.HTTP_302_FOUND)
    response.set_cookie(
        "access_token",
        token,
        httponly=True,
        samesite="lax",
        max_age=settings.jwt_expire_hours * 3600,
    )
    return response


@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/admin/login", status_code=status.HTTP_302_FOUND)
    response.delete_cookie("access_token")
    return response


# ── Dashboard ───────────────────────────────────────────────────────────────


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
        select(func.count()).select_from(Post).where(Post.published == True)
    )
    published_posts = published_posts_result.scalar_one()

    top_posts_result = await db.execute(
        select(Post)
        .where(Post.published == True)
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


# ── Posts list ──────────────────────────────────────────────────────────────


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


# ── Create post ─────────────────────────────────────────────────────────────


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


# ── Edit post ────────────────────────────────────────────────────────────────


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
    # Check slug uniqueness (excluding current post)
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


# ── Delete post ──────────────────────────────────────────────────────────────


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


# ── Toggle publish ───────────────────────────────────────────────────────────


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
