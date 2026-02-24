"""Seed script: inserts a test blog post into the database."""

import asyncio

from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import Post


TEST_POST = Post(
    title="Hello, World!",
    slug="hello-world",
    content="""# Hello, World!

This is a **test post** to verify that the blog is working correctly.

## Features tested

- Markdown rendering
- Code blocks
- Lists and headings

## Code example

```python
def greet(name: str) -> str:
    return f"Hello, {name}!"

print(greet("World"))
```

## Conclusion

If you can read this post, everything is set up correctly. You can now delete this post
from the admin panel and start writing your own content.
""",
    excerpt="A test post to verify that the blog platform is working correctly.",
    published=True,
)


async def main() -> None:
    async with AsyncSessionLocal() as session:
        existing = await session.scalar(select(Post).where(Post.slug == TEST_POST.slug))
        if existing:
            print("Test post already exists, skipping.")
            return

        session.add(TEST_POST)
        await session.commit()
        print(f"Created test post: '{TEST_POST.title}' (slug: {TEST_POST.slug})")


if __name__ == "__main__":
    asyncio.run(main())
