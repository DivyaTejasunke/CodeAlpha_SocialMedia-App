from django.urls import path
from .api_views import (
    RegisterAPIView, login_api, logout_api,
    ProfileAPIView,
    PostListCreateAPIView, PostDetailAPIView,
    CommentListCreateAPIView, CommentDetailAPIView,
    LikeToggleAPIView, FollowToggleAPIView,
    NotificationListAPIView,
)

urlpatterns = [
    # Auth
    path('register/', RegisterAPIView.as_view(), name='api_register'),
    path('login/', login_api, name='api_login'),
    path('logout/', logout_api, name='api_logout'),

    # Profiles
    path('profile/<str:username>/', ProfileAPIView.as_view(), name='api_profile'),

    # Posts
    path('posts/', PostListCreateAPIView.as_view(), name='api_posts'),
    path('posts/<int:pk>/', PostDetailAPIView.as_view(), name='api_post_detail'),

    # Comments
    path('posts/<int:post_pk>/comments/', CommentListCreateAPIView.as_view(), name='api_comments'),
    path('comments/<int:pk>/', CommentDetailAPIView.as_view(), name='api_comment_detail'),

    # Likes
    path('posts/<int:post_pk>/like/', LikeToggleAPIView.as_view(), name='api_like_toggle'),

    # Follow
    path('follow/<str:username>/', FollowToggleAPIView.as_view(), name='api_follow_toggle'),

    # Notifications
    path('notifications/', NotificationListAPIView.as_view(), name='api_notifications'),
]
