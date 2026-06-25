"""
ER Diagram (textual):
──────────────────────────────────────────────────────────────────
User (Django built-in)
  │──1:1──► Profile (bio, avatar, website, location)
  │──1:N──► Post (content, image, timestamps)
  │──1:N──► Comment (content, timestamps)
  │──1:N──► Like (unique per user+post)
  │──1:N──► Follow (follower ──► following)
  │──1:N──► Notification (type, sender, recipient, post?)
  │──1:N──► SavedPost (unique per user+post)

Post ──1:N──► Comment
Post ──1:N──► Like
Post ──1:N──► SavedPost
Post ──1:N──► Notification (optional)
──────────────────────────────────────────────────────────────────
"""

from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


# ── Profile ───────────────────────────────────────────────────────────────────

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, max_length=500)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    def avatar_url(self):
        """Return avatar URL or empty string (template handles the default SVG)."""
        if self.avatar:
            return self.avatar.url
        return ''

    @property
    def followers_count(self):
        return Follow.objects.filter(following=self.user).count()

    @property
    def following_count(self):
        return Follow.objects.filter(follower=self.user).count()

    @property
    def posts_count(self):
        return Post.objects.filter(author=self.user).count()

    @property
    def total_likes_received(self):
        return Like.objects.filter(post__author=self.user).count()


# ── Post ──────────────────────────────────────────────────────────────────────

class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    content = models.TextField(max_length=2000)
    image = models.ImageField(upload_to='posts/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_edited = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author.username}: {self.content[:60]}"

    def get_absolute_url(self):
        return reverse('core:post_detail', kwargs={'pk': self.pk})

    @property
    def likes_count(self):
        return self.likes.count()

    @property
    def comments_count(self):
        return self.comments.count()

    def is_liked_by(self, user):
        if user.is_authenticated:
            return self.likes.filter(user=user).exists()
        return False

    def is_saved_by(self, user):
        if user.is_authenticated:
            return self.saved_by.filter(user=user).exists()
        return False


# ── Comment ───────────────────────────────────────────────────────────────────

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_edited = models.BooleanField(default=False)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author.username} → Post#{self.post.id}: {self.content[:40]}"


# ── Like ──────────────────────────────────────────────────────────────────────

class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')
        indexes = [models.Index(fields=['user', 'post'])]

    def __str__(self):
        return f"{self.user.username} ♥ Post#{self.post.id}"


# ── Follow ────────────────────────────────────────────────────────────────────

class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following_set')
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers_set')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'following')
        indexes = [models.Index(fields=['follower', 'following'])]

    def __str__(self):
        return f"{self.follower.username} → {self.following.username}"


# ── Notification ──────────────────────────────────────────────────────────────

class Notification(models.Model):
    LIKE = 'like'
    COMMENT = 'comment'
    FOLLOW = 'follow'
    TYPE_CHOICES = [
        (LIKE, 'liked your post'),
        (COMMENT, 'commented on your post'),
        (FOLLOW, 'started following you'),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications')
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, null=True, blank=True)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['recipient', 'is_read'])]

    def __str__(self):
        return f"[{self.notification_type}] {self.sender} → {self.recipient}"

    def get_icon(self):
        icons = {self.LIKE: '❤️', self.COMMENT: '💬', self.FOLLOW: '👤'}
        return icons.get(self.notification_type, '🔔')

    def get_message(self):
        return dict(self.TYPE_CHOICES).get(self.notification_type, '')


# ── SavedPost ─────────────────────────────────────────────────────────────────

class SavedPost(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_posts')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='saved_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')

    def __str__(self):
        return f"{self.user.username} saved Post#{self.post.id}"
