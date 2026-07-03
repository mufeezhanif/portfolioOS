# Public site (plain HTML)

Unstyled semantic HTML rendered by FastAPI + Jinja2.

## Templates

- `templates/base.html` — layout shell (no CSS)
- `templates/index.html` — homepage
- `templates/blog.html` — blog index
- `templates/blog_post.html` — single post
- `templates/project.html` — project detail

## Edit content

Content comes from the database (seeded from `backend/app/content/portfolio_data.py`).

After editing seed data:

```bash
cd backend && uv run python -m app.sync_content
```

To change page structure, edit the templates in this folder.
