from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile, Like, Comment, Follow, Notification


# ── Auto-create Profile when a User is created ────────────────────────────────

@receiver(post_save, sender=User)
def create_or_save_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)
    else:
        # Make sure the profile exists (safety net for existing users)
        Profile.objects.get_or_create(user=instance)
        try:
            instance.profile.save()
        except Profile.DoesNotExist:
            pass


# ── Notification: Like ────────────────────────────────────────────────────────

@receiver(post_save, sender=Like)
def notify_like(sender, instance, created, **kwargs):
    if created and instance.user != instance.post.author:
        Notification.objects.get_or_create(
            recipient=instance.post.author,
            sender=instance.user,
            notification_type=Notification.LIKE,
            post=instance.post,
        )


@receiver(post_delete, sender=Like)
def remove_like_notification(sender, instance, **kwargs):
    Notification.objects.filter(
        recipient=instance.post.author,
        sender=instance.user,
        notification_type=Notification.LIKE,
        post=instance.post,
    ).delete()


# ── Notification: Comment ─────────────────────────────────────────────────────

@receiver(post_save, sender=Comment)
def notify_comment(sender, instance, created, **kwargs):
    if created and instance.author != instance.post.author:
        Notification.objects.create(
            recipient=instance.post.author,
            sender=instance.author,
            notification_type=Notification.COMMENT,
            post=instance.post,
            comment=instance,
        )


# ── Notification: Follow ──────────────────────────────────────────────────────

@receiver(post_save, sender=Follow)
def notify_follow(sender, instance, created, **kwargs):
    if created:
        Notification.objects.get_or_create(
            recipient=instance.following,
            sender=instance.follower,
            notification_type=Notification.FOLLOW,
        )


@receiver(post_delete, sender=Follow)
def remove_follow_notification(sender, instance, **kwargs):
    Notification.objects.filter(
        recipient=instance.following,
        sender=instance.follower,
        notification_type=Notification.FOLLOW,
    ).delete()
