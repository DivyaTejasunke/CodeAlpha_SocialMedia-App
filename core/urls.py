from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # ── Auth ────────────────────────────────────────────────────────────────
    path('register/', views.register_view, name='register'),

    # ── Feed ─────────────────────────────────────────────────────────────────
    path('', views.feed_view, name='feed'),
    path('explore/', views.explore_feed, name='explore'),

    # ── Posts ─────────────────────────────────────────────────────────────────
    path('post/create/', views.create_post, name='create_post'),
    path('post/<int:pk>/', views.post_detail, name='post_detail'),
    path('post/<int:pk>/edit/', views.edit_post, name='edit_post'),
    path('post/<int:pk>/delete/', views.delete_post, name='delete_post'),

    # ── Comments ──────────────────────────────────────────────────────────────
    path('post/<int:pk>/comment/', views.add_comment, name='add_comment'),
    path('comment/<int:pk>/edit/', views.edit_comment, name='edit_comment'),
    path('comment/<int:pk>/delete/', views.delete_comment, name='delete_comment'),

    # ── Likes (AJAX) ──────────────────────────────────────────────────────────
    path('post/<int:pk>/like/', views.toggle_like, name='toggle_like'),

    # ── Save / Bookmark ───────────────────────────────────────────────────────
    path('post/<int:pk>/save/', views.toggle_save, name='toggle_save'),
    path('saved/', views.saved_posts, name='saved_posts'),

    # ── Profiles ──────────────────────────────────────────────────────────────
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('profile/<str:username>/followers/', views.followers_list, name='followers'),
    path('profile/<str:username>/following/', views.following_list, name='following'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),

    # ── Follow (AJAX) ─────────────────────────────────────────────────────────
    path('follow/<str:username>/', views.toggle_follow, name='toggle_follow'),

    # ── Search ────────────────────────────────────────────────────────────────
    path('search/', views.search_view, name='search'),

    # ── Notifications ─────────────────────────────────────────────────────────
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/<int:pk>/read/', views.mark_notification_read, name='mark_notification_read'),

    # ── Dark mode ─────────────────────────────────────────────────────────────
    path('toggle-dark-mode/', views.toggle_dark_mode, name='toggle_dark_mode'),
]
