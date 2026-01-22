from django import template

register = template.Library()

@register.filter
def priority_display(value):
    """Convert priority value to display format"""
    if not value:
        return ''
    if value == 'not_specified':
        return 'NOT SPECIFIED'
    elif value == 'preferred':
        return 'PREFERRED'
    elif value == 'required':
        return 'REQUIRED'
    return value.upper()