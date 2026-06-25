import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

from .models import Post, Comment, Like, Follow, Notification, SavedPost, Profile
from .forms import RegisterForm, ProfileEditForm, UserEditForm, PostForm, CommentForm, SearchForm

POSTS_PER_PAGE = getattr(settings, 'POSTS_PER_PAGE', 10)


# ═══════════════════════════════════════════════════════════════════════════════
# AUTH
# ═══════════════════════════════════════════════════════════════════════════════

def register_view(request):
    if request.user.is_authenticated:
        return redirect('core:feed')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to SocialSpace, {user.username}! 🎉')
            return redirect('core:feed')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})


# ═══════════════════════════════════════════════════════════════════════════════
# FEED
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def feed_view(request):
    """Personalised feed: posts from followed users + own posts."""
    following_ids = Follow.objects.filter(
        follower=request.user
    ).values_list('following_id', flat=True)

    posts_qs = Post.objects.filter(
        Q(author_id__in=following_ids) | Q(author=request.user)
    ).select_related('author', 'author__profile').prefetch_related(
        'likes', 'comments'
    )

    paginator = Paginator(posts_qs, POSTS_PER_PAGE)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    # Suggestions: users not yet followed (exclude self)
    suggestions = User.objects.exclude(
        id__in=list(following_ids) + [request.user.id]
    ).order_by('?')[:5]

    post_form = PostForm()

    # Trending posts (most liked in last 7 days)
    from django.utils import timezone
    import datetime
    week_ago = timezone.now() - datetime.timedelta(days=7)
    trending = Post.objects.filter(
        created_at__gte=week_ago
    ).annotate(like_count=Count('likes')).order_by('-like_count')[:5]

    return render(request, 'core/feed.html', {
        'page_obj': page_obj,
        'post_form': post_form,
        'comment_form': CommentForm(),
        'suggestions': suggestions,
        'trending': trending,
    })


def explore_feed(request):
    """Public feed — all posts sorted by newest."""
    posts_qs = Post.objects.select_related(
        'author', 'author__profile'
    ).prefetch_related('likes', 'comments')

    paginator = Paginator(posts_qs, POSTS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'core/explore.html', {
        'page_obj': page_obj,
        'comment_form': CommentForm(),
    })


# ═══════════════════════════════════════════════════════════════════════════════
# POSTS
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
@require_POST
def create_post(request):
    form = PostForm(request.POST, request.FILES)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, 'Post created! ✨')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, f'{error}')
    return redirect(request.META.get('HTTP_REFERER', 'core:feed'))


def post_detail(request, pk):
    post = get_object_or_404(
        Post.objects.select_related('author', 'author__profile')
                    .prefetch_related('comments__author__profile', 'likes'),
        pk=pk
    )
    comments = post.comments.select_related('author', 'author__profile')
    comment_form = CommentForm()

    return render(request, 'core/post_detail.html', {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
    })


@login_required
def edit_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            post = form.save(commit=False)
            post.is_edited = True
            post.save()
            messages.success(request, 'Post updated successfully.')
            return redirect('core:post_detail', pk=post.pk)
    else:
        form = PostForm(instance=post)
    return render(request, 'core/edit_post.html', {'form': form, 'post': post})


@login_required
@require_POST
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    messages.success(request, 'Post deleted.')
    return redirect(request.META.get('HTTP_REFERER', 'core:feed'))


# ═══════════════════════════════════════════════════════════════════════════════
# COMMENTS
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
@require_POST
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'comment_id': comment.id,
                'author': comment.author.username,
                'avatar': comment.author.profile.avatar_url(),
                'content': comment.content,
                'created_at': comment.created_at.strftime('%b %d, %Y %H:%M'),
                'comments_count': post.comments_count,
            })
    return redirect('core:post_detail', pk=pk)


@login_required
def edit_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk, author=request.user)
    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.is_edited = True
            comment.save()
            messages.success(request, 'Comment updated.')
            return redirect('core:post_detail', pk=comment.post.pk)
    else:
        form = CommentForm(instance=comment)
    return render(request, 'core/edit_comment.html', {'form': form, 'comment': comment})


@login_required
@require_POST
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk, author=request.user)
    post_pk = comment.post.pk
    comment.delete()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True})
    messages.success(request, 'Comment deleted.')
    return redirect('core:post_detail', pk=post_pk)


# ═══════════════════════════════════════════════════════════════════════════════
# LIKES (AJAX)
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
@require_POST
def toggle_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
    return JsonResponse({'liked': liked, 'likes_count': post.likes.count()})


# ═══════════════════════════════════════════════════════════════════════════════
# FOLLOW (AJAX)
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
@require_POST
def toggle_follow(request, username):
    target = get_object_or_404(User, username=username)
    if target == request.user:
        return JsonResponse({'error': 'You cannot follow yourself.'}, status=400)

    follow, created = Follow.objects.get_or_create(
        follower=request.user, following=target
    )
    if not created:
        follow.delete()
        following = False
    else:
        following = True

    return JsonResponse({
        'following': following,
        'followers_count': Follow.objects.filter(following=target).count(),
    })


# ═══════════════════════════════════════════════════════════════════════════════
# PROFILES
# ═══════════════════════════════════════════════════════════════════════════════

def profile_view(request, username):
    user = get_object_or_404(
        User.objects.select_related('profile'),
        username=username
    )
    posts = user.posts.select_related('author', 'author__profile').prefetch_related('likes', 'comments')

    paginator = Paginator(posts, POSTS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    is_following_user = False
    if request.user.is_authenticated and request.user != user:
        is_following_user = Follow.objects.filter(
            follower=request.user, following=user
        ).exists()

    followers = Follow.objects.filter(following=user).select_related('follower__profile')
    following = Follow.objects.filter(follower=user).select_related('following__profile')

    return render(request, 'core/profile.html', {
        'profile_user': user,
        'page_obj': page_obj,
        'is_following': is_following_user,
        'followers': followers,
        'following': following,
        'comment_form': CommentForm(),
    })


@login_required
def edit_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        user_form = UserEditForm(request.POST, instance=request.user)
        profile_form = ProfileEditForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated successfully! ✅')
            return redirect('core:profile', username=request.user.username)
    else:
        user_form = UserEditForm(instance=request.user)
        profile_form = ProfileEditForm(instance=profile)
    return render(request, 'core/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


# ═══════════════════════════════════════════════════════════════════════════════
# FOLLOW LISTS
# ═══════════════════════════════════════════════════════════════════════════════

def followers_list(request, username):
    user = get_object_or_404(User, username=username)
    followers = Follow.objects.filter(following=user).select_related('follower__profile')
    return render(request, 'core/follow_list.html', {
        'profile_user': user,
        'users': [f.follower for f in followers],
        'list_type': 'Followers',
    })


def following_list(request, username):
    user = get_object_or_404(User, username=username)
    following = Follow.objects.filter(follower=user).select_related('following__profile')
    return render(request, 'core/follow_list.html', {
        'profile_user': user,
        'users': [f.following for f in following],
        'list_type': 'Following',
    })


# ═══════════════════════════════════════════════════════════════════════════════
# SEARCH
# ═══════════════════════════════════════════════════════════════════════════════

def search_view(request):
    form = SearchForm(request.GET)
    posts = []
    users = []
    query = ''

    if form.is_valid():
        query = form.cleaned_data.get('q', '').strip()
        if query:
            posts = Post.objects.filter(
                Q(content__icontains=query) | Q(author__username__icontains=query)
            ).select_related('author', 'author__profile').prefetch_related('likes', 'comments')[:30]

            users = User.objects.filter(
                Q(username__icontains=query) |
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query)
            ).select_related('profile')[:20]

    return render(request, 'core/search.html', {
        'form': form,
        'posts': posts,
        'users': users,
        'query': query,
        'comment_form': CommentForm(),
    })


# ═══════════════════════════════════════════════════════════════════════════════
# NOTIFICATIONS
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
def notifications_view(request):
    notifs = Notification.objects.filter(
        recipient=request.user
    ).select_related('sender__profile', 'post').order_by('-created_at')

    # Mark all as read
    notifs.filter(is_read=False).update(is_read=True)

    paginator = Paginator(notifs, 20)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'core/notifications.html', {'page_obj': page_obj})


@login_required
def mark_notification_read(request, pk):
    notif = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notif.is_read = True
    notif.save()
    if notif.post:
        return redirect('core:post_detail', pk=notif.post.pk)
    elif notif.notification_type == Notification.FOLLOW:
        return redirect('core:profile', username=notif.sender.username)
    return redirect('core:notifications')


# ═══════════════════════════════════════════════════════════════════════════════
# SAVED / BOOKMARKS
# ═══════════════════════════════════════════════════════════════════════════════

@login_required
@require_POST
def toggle_save(request, pk):
    post = get_object_or_404(Post, pk=pk)
    saved, created = SavedPost.objects.get_or_create(user=request.user, post=post)
    if not created:
        saved.delete()
        is_saved = False
    else:
        is_saved = True
    return JsonResponse({'saved': is_saved})


@login_required
def saved_posts(request):
    saved = SavedPost.objects.filter(
        user=request.user
    ).select_related('post__author__profile').prefetch_related('post__likes', 'post__comments')

    posts = [sp.post for sp in saved]
    paginator = Paginator(posts, POSTS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'core/saved_posts.html', {
        'page_obj': page_obj,
        'comment_form': CommentForm(),
    })


# ═══════════════════════════════════════════════════════════════════════════════
# DARK MODE TOGGLE
# ═══════════════════════════════════════════════════════════════════════════════

@require_POST
def toggle_dark_mode(request):
    current = request.session.get('dark_mode', False)
    request.session['dark_mode'] = not current
    return JsonResponse({'dark_mode': not current})
