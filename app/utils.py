import hashlib
import re

import markdown as md

from app.config import settings


def render_markdown(text: str) -> str:
    return md.markdown(
        text,
        extensions=["fenced_code", "tables", "toc", "nl2br"],
    )


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-")


def hash_ip(ip: str) -> str:
    return hashlib.sha256(f"{ip}{settings.ip_salt}".encode()).hexdigest()


def auto_excerpt(content: str, max_chars: int = 200) -> str:
    """Generate a plain-text excerpt from Markdown content."""

    # Strip Markdown syntax crudely for excerpt
    plain = re.sub(r"[#*_`>\[\]!]", "", content)
    plain = re.sub(r"\(https?://\S+\)", "", plain)
    plain = plain.strip()
    if len(plain) <= max_chars:
        return plain
    return plain[:max_chars].rsplit(" ", 1)[0] + "…"
