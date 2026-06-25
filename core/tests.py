from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework.authtoken.models import Token

from .models import Post, Comment, Like, Follow, Notification, Profile, SavedPost


# ═══════════════════════════════════════════════════════════════════════════════
# MODEL TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class ProfileModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='alice', password='pass1234')

    def test_profile_auto_created(self):
        self.assertTrue(Profile.objects.filter(user=self.user).exists())

    def test_str(self):
        self.assertIn('alice', str(self.user.profile))

    def test_followers_count_zero(self):
        self.assertEqual(self.user.profile.followers_count, 0)

    def test_posts_count(self):
        Post.objects.create(author=self.user, content='Hello world')
        self.assertEqual(self.user.profile.posts_count, 1)


class PostModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='bob', password='pass1234')
        self.post = Post.objects.create(author=self.user, content='Test post content')

    def test_post_str(self):
        self.assertIn('bob', str(self.post))

    def test_likes_count_default(self):
        self.assertEqual(self.post.likes_count, 0)

    def test_is_liked_by_unauthenticated(self):
        from django.contrib.auth.models import AnonymousUser
        anon = AnonymousUser()
        self.assertFalse(self.post.is_liked_by(anon))

    def test_like_and_unlike(self):
        Like.objects.create(user=self.user, post=self.post)
        self.assertEqual(self.post.likes_count, 1)
        self.assertTrue(self.post.is_liked_by(self.user))
        Like.objects.filter(user=self.user, post=self.post).delete()
        self.assertEqual(self.post.likes_count, 0)

    def test_unique_like_constraint(self):
        Like.objects.create(user=self.user, post=self.post)
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Like.objects.create(user=self.user, post=self.post)


class CommentModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='carol', password='pass1234')
        self.post = Post.objects.create(author=self.user, content='A post')

    def test_add_comment(self):
        c = Comment.objects.create(post=self.post, author=self.user, content='Nice post!')
        self.assertEqual(self.post.comments_count, 1)
        self.assertIn('carol', str(c))

    def test_comment_deleted_with_post(self):
        Comment.objects.create(post=self.post, author=self.user, content='To be deleted')
        self.post.delete()
        self.assertEqual(Comment.objects.count(), 0)


class FollowModelTest(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user(username='dave', password='pass1234')
        self.u2 = User.objects.create_user(username='eve', password='pass1234')

    def test_follow(self):
        Follow.objects.create(follower=self.u1, following=self.u2)
        self.assertEqual(self.u2.profile.followers_count, 1)
        self.assertEqual(self.u1.profile.following_count, 1)

    def test_unique_follow_constraint(self):
        Follow.objects.create(follower=self.u1, following=self.u2)
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Follow.objects.create(follower=self.u1, following=self.u2)


class NotificationSignalTest(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user(username='frank', password='pass1234')
        self.u2 = User.objects.create_user(username='grace', password='pass1234')
        self.post = Post.objects.create(author=self.u1, content='Signal test post')

    def test_like_creates_notification(self):
        Like.objects.create(user=self.u2, post=self.post)
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.u1,
                sender=self.u2,
                notification_type=Notification.LIKE,
            ).exists()
        )

    def test_no_self_notification_on_like(self):
        Like.objects.create(user=self.u1, post=self.post)
        self.assertFalse(
            Notification.objects.filter(recipient=self.u1, sender=self.u1).exists()
        )

    def test_follow_creates_notification(self):
        Follow.objects.create(follower=self.u2, following=self.u1)
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.u1,
                sender=self.u2,
                notification_type=Notification.FOLLOW,
            ).exists()
        )


# ═══════════════════════════════════════════════════════════════════════════════
# VIEW TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class FeedViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='hank', password='pass1234')

    def test_feed_redirects_when_not_logged_in(self):
        resp = self.client.get(reverse('core:feed'))
        self.assertRedirects(resp, '/login/?next=/')

    def test_feed_loads_when_logged_in(self):
        self.client.login(username='hank', password='pass1234')
        resp = self.client.get(reverse('core:feed'))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, 'core/feed.html')


class PostViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='iris', password='pass1234')
        self.client.login(username='iris', password='pass1234')
        self.post = Post.objects.create(author=self.user, content='Hello view test')

    def test_create_post(self):
        resp = self.client.post(reverse('core:create_post'), {
            'content': 'New test post via form',
        })
        self.assertEqual(Post.objects.filter(content='New test post via form').count(), 1)

    def test_post_detail(self):
        resp = self.client.get(reverse('core:post_detail', args=[self.post.pk]))
        self.assertEqual(resp.status_code, 200)

    def test_delete_post(self):
        resp = self.client.post(reverse('core:delete_post', args=[self.post.pk]))
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())

    def test_cannot_delete_others_post(self):
        other = User.objects.create_user(username='jake', password='pass1234')
        other_post = Post.objects.create(author=other, content='Others post')
        resp = self.client.post(reverse('core:delete_post', args=[other_post.pk]))
        self.assertEqual(resp.status_code, 404)


class LikeViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='ken', password='pass1234')
        self.client.login(username='ken', password='pass1234')
        self.post = Post.objects.create(author=self.user, content='Like test')

    def test_toggle_like(self):
        resp = self.client.post(
            reverse('core:toggle_like', args=[self.post.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        import json
        data = json.loads(resp.content)
        self.assertTrue(data['liked'])
        self.assertEqual(data['likes_count'], 1)

        resp2 = self.client.post(
            reverse('core:toggle_like', args=[self.post.pk]),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        data2 = json.loads(resp2.content)
        self.assertFalse(data2['liked'])
        self.assertEqual(data2['likes_count'], 0)


class SearchViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='lily', password='pass1234')
        Post.objects.create(author=self.user, content='Django is awesome')

    def test_search_posts(self):
        resp = self.client.get(reverse('core:search') + '?q=Django')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Django is awesome')

    def test_search_users(self):
        resp = self.client.get(reverse('core:search') + '?q=lily')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'lily')


# ═══════════════════════════════════════════════════════════════════════════════
# API TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class RegisterAPITest(APITestCase):
    def test_register(self):
        resp = self.client.post('/api/register/', {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'StrongPass123',
            'password2': 'StrongPass123',
        })
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertIn('token', resp.data)

    def test_register_password_mismatch(self):
        resp = self.client.post('/api/register/', {
            'username': 'baduser',
            'email': 'bad@example.com',
            'password': 'Pass1234',
            'password2': 'Wrong567',
        })
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)


class PostAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='mia', password='pass1234')
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

    def test_create_post(self):
        resp = self.client.post('/api/posts/', {'content': 'API test post'})
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp.data['author'], 'mia')

    def test_list_posts(self):
        Post.objects.create(author=self.user, content='Listed post')
        resp = self.client.get('/api/posts/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(resp.data['count'], 1)

    def test_delete_own_post(self):
        post = Post.objects.create(author=self.user, content='To delete')
        resp = self.client.delete(f'/api/posts/{post.pk}/')
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)

    def test_cannot_delete_others_post(self):
        other = User.objects.create_user(username='noah', password='pass1234')
        post = Post.objects.create(author=other, content='Not mine')
        resp = self.client.delete(f'/api/posts/{post.pk}/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)


class LikeAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='olivia', password='pass1234')
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        self.post = Post.objects.create(author=self.user, content='Like API test')

    def test_like_and_unlike(self):
        resp = self.client.post(f'/api/posts/{self.post.pk}/like/')
        self.assertTrue(resp.data['liked'])
        resp2 = self.client.post(f'/api/posts/{self.post.pk}/like/')
        self.assertFalse(resp2.data['liked'])


class FollowAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='paul', password='pass1234')
        self.target = User.objects.create_user(username='quinn', password='pass1234')
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

    def test_follow_and_unfollow(self):
        resp = self.client.post(f'/api/follow/quinn/')
        self.assertTrue(resp.data['following'])
        resp2 = self.client.post(f'/api/follow/quinn/')
        self.assertFalse(resp2.data['following'])

    def test_cannot_follow_self(self):
        resp = self.client.post(f'/api/follow/paul/')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
