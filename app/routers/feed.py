from datetime import timezone

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from feedgen.feed import FeedGenerator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.database.models import Post
from app.utils import auto_excerpt

router = APIRouter()


@router.get("/feed.xml")
async def rss_feed(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Post)
        .where(Post.published == True)
        .order_by(Post.created_at.desc())
        .limit(20)
    )
    posts = result.scalars().all()

    fg = FeedGenerator()

    fg.id(settings.site_url)
    fg.title(settings.site_title)
    fg.description(settings.site_description)
    fg.link(href=settings.site_url, rel="alternate")
    fg.link(href=f"{settings.site_url}/feed.xml", rel="self")
    fg.language("en")

    for post in posts:
        fe = fg.add_entry()
        fe.id(f"{settings.site_url}/blog/{post.slug}")
        fe.title(post.title)
        fe.link(href=f"{settings.site_url}/blog/{post.slug}")
        summary = post.excerpt or auto_excerpt(post.content)
        fe.summary(summary)
        pub_date = post.created_at.astimezone(timezone.utc)
        fe.published(pub_date)
        fe.updated(post.updated_at.astimezone(timezone.utc))

    rss_str = fg.rss_str(pretty=True)
    return Response(content=rss_str, media_type="application/rss+xml")
