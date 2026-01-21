# Technical Specifications Web Application

## Overview
A Django-based web application for managing medical device technical specifications. 

## Tech Stack
- **Backend**: Django 6.0
- **Database**: PostgreSQL 17
- **Frontend**: Bootstrap, Vanilla JavaScript, HTML, CSS
- **Python**: 3.14.2

## Installation

### Prerequisites
- Python 3.14.2
- PostgreSQL 17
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

## API Endpoints (URL Routing)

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
- Create an Ngrok account and Generate your Ngrok key at: https://ngrok.com
- Configure your auth-token and run this command in the command prompt/terminal:
```bash
ngrok config add-authtoken <YOUR_AUTH_TOKEN>
```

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
2. Create a feature branch (`git checkout -b feature/test_feature`)
3. Make your changes
4. Test thoroughly
5. Commit (`git commit -m 'message'`)
6. Push (`git push origin feature/amazing-feature`)
7. Open a Pull Request

**Django Version**: 5.1.5  
**Python Version**: 3.14
