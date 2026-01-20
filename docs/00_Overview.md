# Medical Equipment Specs - Project Overview

## 🎯 What is this?

A web application that helps manage technical specifications for medical equipment. Think of it as a digital form system where you can:

- Fill out detailed specs for medical devices
- Save drafts as you work
- Compare different models side-by-side
- Search and organize all your specifications

## How is it built?

### Simple Tech Stack
- **Backend**: Django (Python web framework)
- **Database**: PostgreSQL (stores all the data)
- **Frontend**: Bootstrap (makes it look good) + JavaScript (makes it interactive)

### Folder Structure (The Important Bits)
```
UITest/
├── specs/                  # The main app
│   ├── models.py          # Database structure
│   ├── views.py           # What happens when you click buttons
│   └── urls.py            # Where each page lives
│
├── templates/             # HTML pages
│   ├── spec_form_page1.html    # The big form
│   ├── spec_list.html          # List of all specs
│   └── view_spec.html          # View a single spec
│
├── static/                # CSS & JavaScript
│   ├── css/
│   │   ├── spec_form.css       # Form styling
│   │   └── comparison_panel.css # Comparison table styling
│   └── js/
│       ├── spec_form.js        # Form behavior
│       └── comparison_panel.js # Comparison table behavior
│
└── UITest/                # Settings
    └── settings.py        # Configure everything
```

## Key Features

### 1. **Form**
- One long form with collapsible sections
- Add custom fields on-the-fly
- Saves drafts automatically

### 2. **Draft System**
- Click "Save as Draft" anytime
- Come back and finish later
- Shows when you last saved

### 3. **Comparison Table**
- Side panel that slides out
- Compare specs between different models
- Resizable panel

### 4. **Search & List**
- Find specs by manufacturer, model, or UMDNS
- Sort by date or name
- Card-based layout

### 5. **Component Hierarchy**
- Build nested component lists
- Example: "Scanner → Gantry → X-ray Tube"
- Up to 3 levels deep

## How Data is Stored

Everything goes into PostgreSQL database. Special fields use JSON format:

- **Custom Fields**: `[{name: "Warranty", value: "5 years"}]`
- **Components**: Nested structure with parent-child relationships
- **Comparison Table**: `{headers: [...], rows: [[...]]}`

## Getting Started

```bash
# 1. Get the code
git clone [repo-url]
cd "UI testing/UITest"

# 2. Setup Python environment
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
# or: venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup database
python manage.py migrate
python manage.py createsuperuser

# 5. Run it!
python manage.py runserver

# Open: http://127.0.0.1:8000/list/
```

## Flow

```
User fills form → JavaScript validates → Django saves to database
                                            ↓
                                    PostgreSQL stores it
                                            ↓
                                    Shows in list view
```

## Pages

| URL | What it does | File |
|-----|-------------|------|
| `/` | Create new spec | `spec_form_page1.html` |
| `/edit/<id>/` | Edit existing spec | Same template, different data |
| `/list/` | Show all specs | `spec_list.html` |
| `/view/<id>/` | Read-only view | `view_spec.html` |
| `/delete/<id>/` | Delete confirmation | `delete_spec.html` |

## 🐛 Known Issues

- No user authentication yet (anyone can edit)
- No file uploads (just text URLs)
- Search only works on currently loaded data
- No undo/redo functionality
- No export feature to export data

---
