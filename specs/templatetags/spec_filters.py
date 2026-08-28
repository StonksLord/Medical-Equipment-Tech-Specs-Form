import os

from django import template
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()

# Cache of static path -> version stamp. Cleared on server restart, which is
# also when a rebuilt asset needs a new stamp in development.
_ASSET_VERSIONS = {}


@register.simple_tag
def static_v(path):
    """
    Like {% static %}, but appends a version stamp taken from the file's
    modification time.

    app.css is a generated file that is rewritten whenever a template or JS
    class name changes, and spec_form.js changes shape often. Without a
    changing URL a browser happily keeps serving the previous copy, which
    leaves new markup styled by an old stylesheet: screen-reader-only text
    renders visibly, new component classes do nothing, and the page looks
    broken in ways that do not reproduce on a fresh machine.
    """
    url = static(path)

    if path not in _ASSET_VERSIONS:
        stamp = ''
        absolute = finders.find(path)
        if absolute:
            try:
                stamp = str(int(os.path.getmtime(absolute)))
            except OSError:
                stamp = ''
        _ASSET_VERSIONS[path] = stamp

    stamp = _ASSET_VERSIONS[path]
    if not stamp:
        return url
    return f"{url}{'&' if '?' in url else '?'}v={stamp}"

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