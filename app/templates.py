from datetime import datetime

from fastapi.templating import Jinja2Templates

from app.config import settings

templates = Jinja2Templates(directory="app/templates")

# Inject globals available in every template
templates.env.globals["site_title"] = settings.site_title
templates.env.globals["site_description"] = settings.site_description
templates.env.globals["site_url"] = settings.site_url


def _now():
    return datetime.utcnow()


templates.env.globals["now"] = _now
