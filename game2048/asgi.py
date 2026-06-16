import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import leaderboard.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'game2048.settings')

application = ProtocolTypeRouter({
    'http': get_asgi_application(),
    'websocket': AuthMiddlewareStack(
        URLRouter(leaderboard.routing.websocket_urlpatterns)
    ),
})
