from django import template

register = template.Library()

THEME_BACKGROUNDS = {
    'dark':      '#0c0c0f',
    'light':     '#f4f4f6',
    'neon':      '#050510',
    'midnight':  '#070714',
    'fire':      '#1a0500',
    'ice':       '#001a2e',
    'cyberpunk': '#0a0a0f',
    'golden':    '#1a1200',
    'retro':     '#0a0500',
}

@register.filter
def theme_bg(value):
    return THEME_BACKGROUNDS.get(str(value), '#0c0c0f')
