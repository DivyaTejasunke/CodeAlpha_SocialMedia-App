from .models import Notification


def notifications_processor(request):
    """Inject unread notification count into every template context."""
    unread_count = 0
    if request.user.is_authenticated:
        unread_count = Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count()
    return {'unread_notifications_count': unread_count}


def theme_processor(request):
    """Inject dark-mode preference (stored in session) into every template."""
    dark_mode = request.session.get('dark_mode', False)
    return {'dark_mode': dark_mode}
