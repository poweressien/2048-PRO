from django import template

register = template.Library()

THEME_COLORS = {
    'dark': '#1a1a2e', 'light': '#faf8ef', 'neon': '#001a00',
    'galaxy': '#0a001a', 'fire': '#1a0500', 'ice': '#001a2e',
    'cyberpunk': '#0a0a0f', 'golden': '#1a1200', 'retro': '#1a0a00',
}

@register.filter
def theme_bg(value):
    return THEME_COLORS.get(value, '#1a1a2e')
