# Technical Specifications Web Application

## Overview
A Django-based web application for managing medical device technical specifications. 

## Tech Stack
- **Backend**: Django 5.1.5
- **Database**: PostgreSQL 17
- **Frontend**: Bootstrap 5.3, Vanilla JavaScript, HTML, CSS
- **Python**: 3.14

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

## 📁 Project Structure

```
UITest/
├── UITest/                      # Project settings
│   ├── settings.py             # Main configuration
│   ├── urls.py                 # Root URL routing
│   └── wsgi.py                 # WSGI application
│
├── specs/                       # Main application
│   ├── models.py               # Specification model with JSON fields
│   ├── views.py                # Business logic & view handlers
│   ├── urls.py                 # App-specific URL routing
│   ├── admin.py                # Admin panel configuration
│   └── migrations/             # Database migrations
│
├── templates/                   # HTML templates
│   ├── spec_form_page1.html    # Main specification form
│   ├── spec_list.html          # List view with search/filter
│   ├── view_spec.html          # Read-only specification view
│   ├── delete_spec.html        # Delete confirmation
│   └── partials/
│       └── comparison_panel.html  # Comparison table component
│
├── static/                      # Static files
│   ├── css/
│   │   ├── styles.css          # Main stylesheet
│   │   ├── spec_form.css       # Form-specific styles
│   │   ├── spec_list.css       # List view styles
│   │   └── comparison_panel.css # Comparison panel styles
│   └── js/
│       ├── spec_form.js        # Form logic & validation
│       ├── spec_list.js        # Search, filter, sort logic
│       └── comparison_panel.js # Comparison table functionality
│
├── .env                         # Environment variables (create this)
├── requirements.txt             # Python dependencies
├── manage.py                    # Django management script
└── README.md                    # This file
```

## 📖 Usage Guide

### Creating a New Specification

1. **Navigate** to `/list/` or click "➕ Create New Specification"
2. **Fill in required fields**:
   - UMDNS Number & Term
   - Total Quantity & Location
   - Device Description
   - Manufacturer & Model Information
3. **Add optional sections**:
   - Toggle compliance certificates (MDA, FDA, NEA, MOH)
   - Add custom device fields
   - Define clinical applications
   - Specify required accessories
   - List start-up consumables
4. **Build component hierarchy**:
   - Click "Add Main Component"
   - Add subcomponents and sub-subcomponents as needed
5. **Use comparison table** (optional):
   - Click "📊 COMPARISON TABLE" button
   - Add rows/columns to compare models
   - Resize panel as needed
6. **Save your work**:
   - **Save as Draft**: Saves progress, redirects to view page
   - **Complete Specification**: Finalizes and marks as complete

### Searching & Filtering

1. **Go to** `/list/`
2. **Search** using the search bar:
   - UMDNS Number
   - UMDNS Term
   - Manufacturer Name
   - Brand
3. **Sort** specifications:
   - By Name (A-Z)
   - By Date Created (Newest/Oldest)
   - By UMDNS Number
4. **View** results in card layout with key details

### Editing a Specification

1. **From list or view page**, click "✏️ Edit"
2. **Modify any field** - changes tracked automatically
3. **Navigate away safely**:
   - Unsaved changes trigger warning modal
   - Choose: Leave without saving / Save draft & leave
4. **Save changes**:
   - **Save as Draft**: Updates and returns to view
   - **Complete Specification**: Finalizes changes

### Using the Comparison Table

1. **Open panel**: Click "📊 COMPARISON TABLE" (vertical button on right)
2. **Edit mode**:
   - Add/remove columns for different models
   - Add/remove rows for specifications
   - Fill in comparison data
   - Resize panel by dragging left edge
3. **View mode**: Read-only display of saved comparisons
4. **Auto-save**: Data saves when you submit the main form

### Viewing a Specification

1. **Click "View"** from list or after saving
2. **See all details** organized in sections
3. **Actions available**:
   - ✏️ Edit (returns to form)
   - 🗑️ Delete (with confirmation)
   - ← Back to List

## 🌐 API Endpoints (URL Routing)

| URL Pattern | View Function | Description | Methods |
|------------|---------------|-------------|---------|
| `/` | `spec_form_page1` | Create new specification | GET, POST |
| `/edit/<int:pk>/` | `spec_form_page1_edit` | Edit existing specification | GET, POST |
| `/list/` | `spec_list` | List all specifications with search | GET |
| `/view/<int:pk>/` | `view_spec` | View single specification details | GET |
| `/delete/<int:pk>/` | `delete_spec` | Delete confirmation & execution | GET, POST |
| `/admin/` | Django Admin | Admin panel for data management | GET, POST |

## Contributing
1. Create a new branch (`git checkout -b feature/your-feature`)
2. Make changes
3. Commit (`git commit -m 'Add feature'`)
4. Push (`git push origin feature/your-feature`)
5. Open a Pull Request

## 🗄️ Database Schema

### Specification Model

```python
class Specification(models.Model):
    # Basic Information
    umdns_number = IntegerField
    umdns_term = CharField(255)
    total_quantity = IntegerField
    location_quantity = CharField(255)
    description = TextField
    general_remarks = TextField
    
    # Device Information
    manufacturer_name = CharField(255)
    brand = CharField(255)
    model_name = CharField(255)
    year_first_production = CharField(100)
    expected_eol = CharField(100)
    brochure = CharField(255)
    instruction_for_use = CharField(255)
    model_picture = CharField(500)
    
    # Optional Compliance (with toggles)
    has_mda/fda/nea/moh/auth_letter = BooleanField
    mda_license/fda_clearance/etc = CharField(255)
    
    # Dynamic JSON Fields
    custom_fields = JSONField  # [{name, value}, ...]
    clinical_applications = JSONField  # [{name, value}, ...]
    accessories_required = JSONField  # [{name, value}, ...]
    startup_consumables = JSONField  # [{name, value}, ...]
    components = JSONField  # Hierarchical structure
    comparison_table_data = JSONField  # {headers: [], rows: [[]]}
    
    # Additional Fields
    device_remarks = TextField
    clinical_remarks = TextField
    cleaning_instruction = TextField
    product_demo_available = TextField
    accessories_remarks = TextField
    startup_consumables_remarks = TextField
    device_dimension = CharField(255)
    device_weight = CharField(255)
    
    # Draft System
    is_draft = BooleanField(default=True)
    draft_saved_at = DateTimeField
    
    # Timestamps
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

## 🧪 Testing with Ngrok

To share your app for testing:

1. **Update settings.py**:
```python
ALLOWED_HOSTS = [
    'localhost',
    '127.0.0.1',
    '.ngrok-free.app',
    '.ngrok.io',
]

CSRF_TRUSTED_ORIGINS = [
    'https://*.ngrok-free.app',
    'https://*.ngrok.io',
]
```

2. **Start Django**:
```bash
python manage.py runserver 8000
```

3. **Start Ngrok** (in new terminal):
```bash
ngrok http 8000
```

4. **Share the HTTPS URL** with testers

## 📝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Test thoroughly
5. Commit (`git commit -m 'Add amazing feature'`)
6. Push (`git push origin feature/amazing-feature`)
7. Open a Pull Request

**Django Version**: 5.1.5  
**Python Version**: 3.14
