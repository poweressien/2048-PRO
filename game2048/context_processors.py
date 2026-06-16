from django.conf import settings


def global_context(request):
    ctx = {
        'SITE_URL': settings.SITE_URL,
        'DEBUG': settings.DEBUG,
    }
    if request.user.is_authenticated:
        profile = getattr(request.user, 'profile', None)
        ctx['user_coins'] = getattr(profile, 'coins', 0) if profile else 0
        ctx['user_profile'] = profile
    return ctx
