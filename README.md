# Technical Specifications Web Application

A Django app for recording medical equipment technical specifications used in
tenders. One long form per specification, a read-only detail view, an Excel
export, version history and drafts.

Internal tool: no public marketing surface, no anonymous users.

## Tech stack

- **Backend**: Django 6.0
- **Database**: SQLite (bundled, no setup required)
- **Frontend**: Tailwind CSS v4 compiled to a static file, vanilla JavaScript,
  server-rendered templates. No frontend framework, no bundler.
- **Python**: 3.13
- **Excel export**: openpyxl
- **Version history**: django-simple-history

UI conventions and design guardrails are documented in [CLAUDE.md](CLAUDE.md).

## Installation

### Prerequisites

- Python 3.13 or newer
- pip
- Node.js 20+ (only needed to rebuild the stylesheet)

### Setup

1. **Clone the repository**

```bash
git clone https://github.com/StonksLord/Medical-Equipement-Tech-Specs-Form
cd Medical-Equipement-Tech-Specs-Form
```

2. **Create a virtual environment**

```bash
python -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

```bash
cp .env.example .env
```

`SECRET_KEY` is the only required value. Generate one with:

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

5. **Set up the database**

SQLite needs no server. Create the tables, and optionally an admin account:

```bash
python manage.py migrate
python manage.py createsuperuser
```

6. **Run the application**

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/`.

### Stylesheet

`static/css/app.css` is generated from `static/css/src/app.css` and is
committed, so the app runs without Node installed. Rebuild it after changing
any template or JS class name:

```bash
npm install        # first time only
npm run build:css  # one-off build
npm run watch:css  # rebuild on change
```

Tailwind scans `templates/` and `static/js/` for class names. A class that
exists only in a Python string or a database value will not be generated.

### Tests

```bash
python manage.py test specs
```

The suite checks that the rendered form still exposes every field, priority
selector and element id the views and JavaScript depend on, and round-trips a
create / edit / draft / export / history / delete cycle.

## Configuration

Settings read from the environment through `python-decouple`. Defaults suit
local development.

| Variable | Default | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | none, required | Django secret key |
| `DEBUG` | `True` | Set `False` for anything reachable from outside your machine |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` | Comma separated. Only consulted when `DEBUG=False` |
| `CSRF_TRUSTED_ORIGINS` | empty | Comma separated, scheme included. Needed behind a tunnel or a real domain |

With `DEBUG=False` the app also sets `SECURE_PROXY_SSL_HEADER` and marks the
session and CSRF cookies secure, which is what you want behind a TLS
terminating proxy.

## URL routing

| URL Pattern | View Function | Description | Methods |
|------------|---------------|-------------|---------|
| `/` | redirect | Redirects to `/list/` | GET |
| `/create/` | `spec_form_page1` | Create new specification | GET, POST |
| `/edit/<int:spec_id>/` | `spec_form_page1_edit` | Edit existing specification | GET, POST |
| `/list/` | `spec_list` | Register, with search, draft filter, sorting and paging | GET |
| `/view/<int:pk>/` | `view_spec` | View single specification details | GET |
| `/delete/<int:pk>/` | `delete_spec` | Delete confirmation and execution | GET, POST |
| `/export/<int:pk>/` | `export_spec_to_excel` | Download the specification as .xlsx | GET |
| `/spec/<int:pk>/history/` | `spec_history` | Version history | GET |
| `/spec/<int:pk>/history/<int:history_id>/` | `view_version` | View a historical version | GET |
| `/spec/<int:pk>/restore/<int:history_id>/` | `restore_version` | Restore a historical version | POST |
| `/admin/` | Django Admin | Admin panel for data management | GET, POST |

## Project layout

```
specs/                  models, views, URLs, Excel export, tests
templates/              server-rendered pages
  partials/             priority field, toggle field, detail row, sort header
static/css/src/app.css  Tailwind source, design tokens and components
static/css/app.css      generated, committed, never edited by hand
static/js/ui.js         notices, modals, confirm dialog, toast
static/js/spec_form.js  dynamic rows, component hierarchy, serialisation
static/js/vendor/       pinned third-party scripts
```

## Database schema

The `Specification` model holds roughly 250 columns across 13 sections. The
shape is:

- **Scalar fields** for fixed questions (`umdns_number`, `manufacturer_name`,
  `room_temperature`, and so on).
- **`has_*` booleans** paired with an optional field, driving the toggles in
  the form.
- **`field_priorities`**, a JSON map of field name to `required` / `preferred`
  / `not_specified`, populated from the `priority_<field_name>` selects.
- **JSON fields** for the repeatable sections: `custom_fields`,
  `clinical_applications`, `accessories_required`, `startup_consumables`,
  `medical_gases`, `components` (a three-level hierarchy) and
  `comparison_table_data`.
- **Draft state**: `is_draft`, `draft_saved_at`.
- **Timestamps**: `created_at`, `updated_at`, plus full version history via
  django-simple-history.

See `specs/models.py` for the authoritative definition.

## Sharing a local instance for testing

Ngrok exposes a local server over HTTPS. After creating an account and running
`ngrok config add-authtoken <YOUR_AUTH_TOKEN>`:

1. Add the tunnel host to your `.env` (no code changes needed):

```
DEBUG=False
ALLOWED_HOSTS=.ngrok-free.app,.ngrok.io
CSRF_TRUSTED_ORIGINS=https://*.ngrok-free.app,https://*.ngrok.io
```

2. Collect static files, since `DEBUG=False` stops Django serving them:

```bash
python manage.py collectstatic
```

3. Start Django and, in another terminal, the tunnel:

```bash
python manage.py runserver 8000
ngrok http 8000
```

4. Share the HTTPS URL.

## Contributing

1. Create a feature branch (`git checkout -b feature/your-feature`)
2. Make your changes
3. Run `python manage.py test specs`
4. Rebuild the stylesheet if you touched template or JS class names
5. Commit and push, then open a pull request
