# Technical Specifications Web Application

## Overview
A Django-based web application for managing medical device technical specifications. 

## Features
- ✅ Multi-page specification forms
- ✅ Dynamic component hierarchy (up to 3 levels)
- ✅ Search functionality by UMDNS number/term
- ✅ PostgreSQL database integration
- ✅ Admin panel for data management
- ✅ Create, Read, Update, Delete (CRUD) operations

## Tech Stack
- **Backend**: Django 5.1.5
- **Database**: PostgreSQL 16
- **Frontend**: Bootstrap 5.3, Vanilla JavaScript, HTML, CSS
- **Python**: 3.14

## Project Status
🚧 In Development - Version 0.1.0

## Screenshots
[Add screenshots of your key pages]

## Installation

### Prerequisites
- Python 3.14
- PostgreSQL 18
- pip

### Setup Instructions

1. **Clone the repository**
```bash
git clone https://github.com/StonksLord/Medical-Equipement-Tech-Specs-Form
cd uitest
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # Mac/Linux
# OR
venv\Scripts\activate  # Windows
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

5. **Setup database**
```bash
# Create PostgreSQL database
createdb uitest_db

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

6. **Run the application**
```bash
python manage.py runserver
```

Visit: `http://127.0.0.1:8000/`

## Project Structure
```
UITest/
├── UITest/              # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── specs/               # Main app
│   ├── models.py       # Database models
│   ├── views.py        # Business logic
│   ├── urls.py         # URL routing
│   ├── admin.py        # Admin configuration
│   └── migrations/     # Database migrations
├── templates/           # HTML templates
│   ├── spec_form_page1.html
│   ├── spec_form_page2.html
│   ├── spec_list.html
│   ├── view_spec.html
│   └── delete_spec.html
├── static/              # CSS, JS, images
├── manage.py
├── requirements.txt
└── .env.example

```

## Usage

### Creating a Specification
1. Navigate to `/` or click "Create New Specification"
2. Fill in Page 1 (General & Device Info)
3. Click "Continue to Page 2"
4. Add components and specifications
5. Click "Complete Specification"

### Searching Specifications
1. Go to `/list/`
2. Use search bar to query by UMDNS number or term
3. Click "View" to see full details

### Editing a Specification
1. From list or view page, click "Edit"
2. Modify fields as needed
3. Navigate between pages using "Continue" or "Save & Back"
4. Click "Complete Specification" to save

## API Endpoints (URLs)

| URL | View | Description |
|-----|------|-------------|
| `/` | spec_form_page1 | Create new spec (Page 1) |
| `/edit/<id>/` | spec_form_page1_edit | Edit existing spec (Page 1) |
| `/page2/<id>/` | spec_form_page2 | Page 2 (Components) |
| `/list/` | spec_list | View all specs with search |
| `/view/<id>/` | view_spec | View single spec details |
| `/delete/<id>/` | delete_spec | Delete confirmation |
| `/admin/` | Django Admin | Admin panel |

## Contributing
1. Create a new branch (`git checkout -b feature/your-feature`)
2. Make changes
3. Commit (`git commit -m 'Add feature'`)
4. Push (`git push origin feature/your-feature`)
5. Open a Pull Request
