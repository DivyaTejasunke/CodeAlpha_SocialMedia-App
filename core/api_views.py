from django.contrib.auth.models import User
from django.db.models import Q
from rest_framework import generics, status, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView

from .models import Post, Comment, Like, Follow, Notification, Profile
from .serializers import (
    UserSerializer, RegisterSerializer, PostSerializer,
    CommentSerializer, LikeSerializer, FollowSerializer,
    NotificationSerializer, ProfileSerializer,
)


# ── Auth ──────────────────────────────────────────────────────────────────────

class RegisterAPIView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': UserSerializer(user, context={'request': request}).data,
        }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_api(request):
    from django.contrib.auth import authenticate
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(username=username, password=password)
    if user:
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': UserSerializer(user, context={'request': request}).data,
        })
    return Response({'error': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
def logout_api(request):
    try:
        request.user.auth_token.delete()
    except Exception:
        pass
    return Response({'message': 'Logged out successfully.'})


# ── Profile ───────────────────────────────────────────────────────────────────

class ProfileAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        username = self.kwargs.get('username')
        return User.objects.select_related('profile').get(username=username)

    def update(self, request, *args, **kwargs):
        user = self.get_object()
        if user != request.user:
            return Response({'error': 'Permission denied.'}, status=403)
        return super().update(request, *args, **kwargs)


# ── Posts ─────────────────────────────────────────────────────────────────────

class PostListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['content', 'author__username']
    ordering_fields = ['created_at', 'likes_count']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = Post.objects.select_related('author__profile').prefetch_related('likes', 'comments')
        feed = self.request.query_params.get('feed')
        if feed and self.request.user.is_authenticated:
            following_ids = Follow.objects.filter(
                follower=self.request.user
            ).values_list('following_id', flat=True)
            qs = qs.filter(
                Q(author_id__in=following_ids) | Q(author=self.request.user)
            )
        return qs

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    queryset = Post.objects.select_related('author__profile').prefetch_related('likes', 'comments__author__profile')

    def update(self, request, *args, **kwargs):
        post = self.get_object()
        if post.author != request.user:
            return Response({'error': 'Permission denied.'}, status=403)
        post.is_edited = True
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        post = self.get_object()
        if post.author != request.user:
            return Response({'error': 'Permission denied.'}, status=403)
        return super().destroy(request, *args, **kwargs)


# ── Comments ──────────────────────────────────────────────────────────────────

class CommentListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Comment.objects.filter(
            post_id=self.kwargs['post_pk']
        ).select_related('author__profile')

    def perform_create(self, serializer):
        from .models import Post
        post = Post.objects.get(pk=self.kwargs['post_pk'])
        serializer.save(author=self.request.user, post=post)


class CommentDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    queryset = Comment.objects.all()

    def _check_owner(self, request):
        obj = self.get_object()
        if obj.author != request.user:
            return Response({'error': 'Permission denied.'}, status=403)
        return None

    def update(self, request, *args, **kwargs):
        err = self._check_owner(request)
        if err:
            return err
        comment = self.get_object()
        comment.is_edited = True
        comment.save(update_fields=['is_edited'])
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        err = self._check_owner(request)
        if err:
            return err
        return super().destroy(request, *args, **kwargs)


# ── Likes ─────────────────────────────────────────────────────────────────────

class LikeToggleAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, post_pk):
        from .models import Post
        post = Post.objects.get(pk=post_pk)
        like, created = Like.objects.get_or_create(user=request.user, post=post)
        if not created:
            like.delete()
            return Response({'liked': False, 'likes_count': post.likes.count()})
        return Response({'liked': True, 'likes_count': post.likes.count()})


# ── Follow ────────────────────────────────────────────────────────────────────

class FollowToggleAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, username):
        target = User.objects.get(username=username)
        if target == request.user:
            return Response({'error': 'Cannot follow yourself.'}, status=400)
        follow, created = Follow.objects.get_or_create(
            follower=request.user, following=target
        )
        if not created:
            follow.delete()
            return Response({'following': False,
                             'followers_count': Follow.objects.filter(following=target).count()})
        return Response({'following': True,
                         'followers_count': Follow.objects.filter(following=target).count()})


# ── Notifications ─────────────────────────────────────────────────────────────

class NotificationListAPIView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(
            recipient=self.request.user
        ).select_related('sender__profile', 'post').order_by('-created_at')
