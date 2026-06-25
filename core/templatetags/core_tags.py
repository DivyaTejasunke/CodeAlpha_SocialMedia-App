from django import template
from core.models import Follow, Like, SavedPost

register = template.Library()


@register.filter
def is_following(user, target_user):
    """Usage: {{ request.user|is_following:profile.user }}"""
    if not user.is_authenticated:
        return False
    return Follow.objects.filter(follower=user, following=target_user).exists()


@register.filter
def liked_by(post, user):
    """Usage: {{ post|liked_by:request.user }}"""
    return post.is_liked_by(user)


@register.filter
def saved_by_user(post, user):
    """Usage: {{ post|saved_by_user:request.user }}"""
    return post.is_saved_by(user)


@register.filter
def pluralise_count(value, label):
    """Usage: {{ count|pluralise_count:'post' }}"""
    try:
        n = int(value)
    except (ValueError, TypeError):
        return f"0 {label}s"
    return f"{n} {label}" if n == 1 else f"{n} {label}s"


@register.simple_tag
def get_avatar_url(profile):
    """Return avatar URL or empty string."""
    return profile.avatar_url() if profile else ''
