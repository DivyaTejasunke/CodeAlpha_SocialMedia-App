from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import Profile, Post, Comment, Like, Follow, Notification, SavedPost


# ── Profile Inline ────────────────────────────────────────────────────────────

class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'
    fields = ['bio', 'avatar', 'website', 'location']
    readonly_fields = ['created_at'] if hasattr(Profile, 'created_at') else []


# ── Custom User Admin ─────────────────────────────────────────────────────────

class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff',
                    'is_active', 'date_joined', 'post_count']
    list_filter = ['is_staff', 'is_active', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['-date_joined']

    def post_count(self, obj):
        return obj.posts.count()
    post_count.short_description = 'Posts'


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


# ── Profile Admin ─────────────────────────────────────────────────────────────

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'bio_preview', 'location', 'followers_count',
                    'following_count', 'created_at']
    search_fields = ['user__username', 'bio', 'location']
    readonly_fields = ['created_at', 'updated_at']

    def bio_preview(self, obj):
        return (obj.bio[:60] + '…') if len(obj.bio) > 60 else obj.bio
    bio_preview.short_description = 'Bio'

    def followers_count(self, obj):
        return obj.followers_count
    followers_count.short_description = 'Followers'

    def following_count(self, obj):
        return obj.following_count
    following_count.short_description = 'Following'


# ── Post Admin ────────────────────────────────────────────────────────────────

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'content_preview', 'likes_count',
                    'comments_count', 'has_image', 'is_edited', 'created_at']
    list_filter = ['created_at', 'is_edited']
    search_fields = ['content', 'author__username']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at', 'updated_at']
    actions = ['mark_as_not_edited']

    def content_preview(self, obj):
        return (obj.content[:80] + '…') if len(obj.content) > 80 else obj.content
    content_preview.short_description = 'Content'

    def likes_count(self, obj):
        return obj.likes.count()
    likes_count.short_description = '❤️ Likes'

    def comments_count(self, obj):
        return obj.comments.count()
    comments_count.short_description = '💬 Comments'

    def has_image(self, obj):
        return format_html('<span style="color:green">✔</span>') if obj.image else '—'
    has_image.short_description = 'Image'

    @admin.action(description='Mark selected posts as not edited')
    def mark_as_not_edited(self, request, queryset):
        queryset.update(is_edited=False)


# ── Comment Admin ─────────────────────────────────────────────────────────────

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'post_link', 'content_preview',
                    'is_edited', 'created_at']
    list_filter = ['created_at', 'is_edited']
    search_fields = ['content', 'author__username']
    readonly_fields = ['created_at', 'updated_at']

    def content_preview(self, obj):
        return (obj.content[:60] + '…') if len(obj.content) > 60 else obj.content
    content_preview.short_description = 'Content'

    def post_link(self, obj):
        return format_html('<a href="/post/{}/">Post #{}</a>', obj.post.id, obj.post.id)
    post_link.short_description = 'Post'


# ── Like Admin ────────────────────────────────────────────────────────────────

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'post', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username']


# ── Follow Admin ──────────────────────────────────────────────────────────────

@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ['id', 'follower', 'following', 'created_at']
    list_filter = ['created_at']
    search_fields = ['follower__username', 'following__username']


# ── Notification Admin ────────────────────────────────────────────────────────

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['id', 'recipient', 'sender', 'notification_type',
                    'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['recipient__username', 'sender__username']
    actions = ['mark_all_read']

    @admin.action(description='Mark selected notifications as read')
    def mark_all_read(self, request, queryset):
        queryset.update(is_read=True)


# ── SavedPost Admin ───────────────────────────────────────────────────────────

@admin.register(SavedPost)
class SavedPostAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'post', 'created_at']
    search_fields = ['user__username']


# ── Admin Site Customisation ──────────────────────────────────────────────────
admin.site.site_header = 'SocialSpace Admin'
admin.site.site_title = 'SocialSpace'
admin.site.index_title = 'Platform Management'
