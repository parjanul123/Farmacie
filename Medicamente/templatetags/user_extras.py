from django import template

register = template.Library()

@register.filter
def has_farmacist(user):
    """Return True if user has a linked Farmacist profile and it's active."""
    if not hasattr(user, 'farmacist'):
        return False
    try:
        return bool(getattr(user.farmacist, 'activ', False))
    except Exception:
        return False
