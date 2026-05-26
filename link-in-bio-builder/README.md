# Link-in-Bio Builder

A small full-stack school final project built with **Flask**, **SQLite**, and **SQLAlchemy**. Users create public mini profile pages with a bio, optional profile image, and multiple outbound links — similar to Linktree.

## What the app does

- **Create** a link-in-bio page with title, bio, and optional image URL
- **List** all created pages
- **View** a public detail page with links grouped by category
- **Add links** to any page (title, URL, category, display order)
- **AI tagline** — generate or improve a short bio using `ai_service.py` (works offline with mock text)

No login is required. Data is stored in a local SQLite database (`linkbio.db`).

## Install requirements

```bash
cd link-in-bio-builder
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

## Run the app

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

On first run, the app creates the database and adds **3 sample pages** if it is empty.

## Main features

| Feature | Route |
|--------|--------|
| Home | `GET /` |
| List all pages | `GET /items` |
| Create page form | `GET /items/new` |
| Save new page | `POST /items/new` |
| Public detail page | `GET /items/<id>` |
| Add link to page | `POST /items/<id>/links/new` |
| AI bio/tagline | `POST /ai/action` |

### Validation

- Page **title** and **bio** are required
- Link **title** and **URL** are required
- URL must start with `http://` or `https://`
- Errors are shown next to the form fields

### Database models

- **BioPage** — `id`, `title`, `bio`, `profile_image_url`, `ai_bio`, `created_at`
- **BioLink** — `id`, `page_id`, `title`, `url`, `category`, `display_order`

## AI feature

File: `ai_service.py`

Function: `generate_bio(title, bio, style)`

- **style**: `short`, `professional`, or `fun`
- Returns a **primary** tagline (saved to `BioPage.ai_bio`) and up to **3 variants** (shown once on the detail page after generation)

**Without an API key:** the app uses safe mock responses so demos always work.

**With OpenAI (optional):** set an environment variable:

```bash
# Windows PowerShell
$env:OPENAI_API_KEY = "your-key-here"

# macOS / Linux
export OPENAI_API_KEY="your-key-here"
```

Then run the app and click **Generate / Improve Bio** on any detail page.

## Demo steps (2–3 minutes)

1. Open **Home** (`/`) — explain the project and click **Create Page**.
2. Fill in title and bio (leave image empty or paste an image URL) → **Save Page**.
3. On the **detail page**, add a link (e.g. GitHub, `https://github.com/yourname`, category Work).
4. Click **Generate / Improve Bio** — pick a style → see the AI tagline appear on the profile card.
5. Go to **All Pages** (`/items`) — show sample records and open an existing profile.
6. Mention validation: try submitting an empty title or a URL without `https://`.

## Project structure

```
link-in-bio-builder/
├── app.py
├── models.py
├── ai_service.py
├── requirements.txt
├── README.md
├── linkbio.db          # created on first run
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── items.html
│   ├── new_item.html
│   └── detail.html
└── static/
    └── css/
        └── style.css
```

## Author note

Built as a beginner-friendly school project — clean routes, clear templates, and comments where helpful for presentation.
