# Technical Specification Form

A Django-based multi-page form for creating technical specifications of medical equipment.

## Features so far
- Two-page form with data persistence
- Hierarchical component system (Component → Subcomponent → Sub-subcomponent)
- Custom fields support

## Setup

1. Clone the repository
2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Mac/Linux
   venv\scripts\activate # On Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run migrations:
   ```bash
   python manage.py migrate
   ```
5. Start server:
   ```bash
   python manage.py runserver
   ```

## Usage
Navigate to `http://127.0.0.1:8000/` to start creating specifications.