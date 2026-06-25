#!/usr/bin/env python
"""
SocialSpace — Sample Data Generator
Run: python manage.py shell -c "exec(open('scripts/seed_data.py').read())"
  or: python scripts/seed_data.py  (if DJANGO_SETTINGS_MODULE is set)
"""
import os, sys, django

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'socialmedia.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Post, Comment, Like, Follow, Profile

print('\n🌱  Seeding SocialSpace database...\n')

# ── Admin ─────────────────────────────────────────────────────────────────────
if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser('admin', 'admin@socialspace.io', 'admin123')
    print('✅  Superuser  →  admin / admin123')
else:
    print('ℹ️   Admin already exists')

# ── Users ─────────────────────────────────────────────────────────────────────
USERS = [
    dict(username='alice',  email='alice@example.com',  first='Alice',   last='Kim',     bio='Designer & creator ✨', location='San Francisco', website='https://alice.dev'),
    dict(username='bob',    email='bob@example.com',    first='Bob',     last='Torres',  bio='Full-stack engineer 🛠️', location='New York',       website=''),
    dict(username='carol',  email='carol@example.com',  first='Carol',   last='Nguyen',  bio='Photographer 📸 Travel enthusiast', location='Berlin', website=''),
    dict(username='dave',   email='dave@example.com',   first='Dave',    last='Singh',   bio='ML researcher 🤖',       location='London',        website=''),
    dict(username='emma',   email='emma@example.com',   first='Emma',    last='Patel',   bio='Startup founder | Writer', location='Austin',      website='https://emma.io'),
    dict(username='frank',  email='frank@example.com',  first='Frank',   last='Liu',     bio='Open-source dev ⌨️',    location='Tokyo',         website=''),
]

users = []
for u in USERS:
    obj, created = User.objects.get_or_create(username=u['username'], defaults={'email': u['email']})
    if created:
        obj.set_password('password123')
        obj.first_name = u['first']
        obj.last_name  = u['last']
        obj.save()
        prof, _ = Profile.objects.get_or_create(user=obj)
        prof.bio      = u['bio']
        prof.location = u['location']
        prof.website  = u['website']
        prof.save()
        print(f'✅  User  →  {u["username"]} / password123')
    else:
        print(f'ℹ️   User already exists: {u["username"]}')
    users.append(obj)

# ── Posts ─────────────────────────────────────────────────────────────────────
POSTS = [
    (users[0], "Just shipped my new design system! 🎨 Six months of iteration, a thousand decisions, and now it's live. The hardest part wasn't the design — it was convincing everyone to actually use it. Lessons learned: document everything, demo constantly. #design #ux"),
    (users[1], "Hot take: TypeScript has made me a significantly better JavaScript developer. The type errors I catch at compile time used to become production bugs at 3 AM. 🛠️ If you're on the fence, just try it for one project."),
    (users[2], "Spent the weekend in the mountains with nothing but a camera and some trail mix. Sometimes the best photography happens when you stop planning and just walk. 🏔️📸"),
    (users[3], "LLMs are fundamentally changing how we think about software. The question isn't whether to integrate AI — it's how to do it responsibly. Paper I've been chewing on this week: 'Attention Is All You Need' is still the gift that keeps giving. 🤖"),
    (users[4], "Year 2 of the startup: revenue up 3x, team grew from 4 to 14, almost ran out of runway twice, cried in a Notion doc at least once. Wouldn't change a thing. 💪 What's your biggest lesson from building something?"),
    (users[5], "PRs welcome! Just open-sourced a Django middleware for automatic API rate limiting with Redis. Star the repo if it's useful to you ⭐ #opensource #django #python"),
    (users[0], "Design tip: whitespace is not wasted space. It's breathing room for your user's eyes. The best UIs I've ever used were the ones that knew what to leave out."),
    (users[1], "Debugging rule #1: the bug is always where you least want to look. Today it was a single missing await 🙃"),
    (users[2], "Golden hour light is genuinely magic. Shot this with a borrowed 50mm and natural light. Some of the best photos are accidents. ✨"),
    (users[3], "Friendly reminder that 'move fast and break things' was never meant to apply to user privacy or data integrity. We owe our users better than that."),
    (users[4], "Hiring tip: the best engineers I've brought on board weren't the ones with the most impressive CVs. They were the ones who asked the best questions during the interview."),
    (users[5], "Config over code, but code over magic. The best frameworks are the ones you can understand end-to-end. Complexity is the enemy of reliability."),
]

posts = []
for author, content in POSTS:
    p, created = Post.objects.get_or_create(author=author, content=content)
    if created:
        posts.append(p)
        print(f'✅  Post by {author.username}: "{content[:45]}…"')

# ── Follows ───────────────────────────────────────────────────────────────────
FOLLOW_PAIRS = [
    (0,1),(0,2),(0,3),
    (1,0),(1,2),(1,4),
    (2,0),(2,1),(2,5),
    (3,0),(3,1),(3,4),
    (4,0),(4,2),(4,5),
    (5,0),(5,3),(5,4),
]
for fi, ti in FOLLOW_PAIRS:
    follow, created = Follow.objects.get_or_create(follower=users[fi], following=users[ti])
    if created:
        print(f'✅  {users[fi].username} → {users[ti].username}')

# ── Likes ─────────────────────────────────────────────────────────────────────
for i, post in enumerate(posts):
    likers = [u for u in users if u != post.author][:4]
    for liker in likers:
        Like.objects.get_or_create(user=liker, post=post)
print(f'✅  Likes distributed')

# ── Comments ─────────────────────────────────────────────────────────────────
COMMENTS = [
    "This is so well said! 🙌",
    "Couldn't agree more — saved this to read again.",
    "Thanks for sharing! Learned something new today.",
    "Love this perspective. Following for more! 👏",
    "This is exactly what I needed to hear this week.",
    "Great point — the nuance here really matters.",
    "Bookmarked. Pure gold 🔥",
]
for i, post in enumerate(posts[:8]):
    commenter = users[(i + 1) % len(users)]
    Comment.objects.get_or_create(
        post=post, author=commenter,
        defaults={'content': COMMENTS[i % len(COMMENTS)]}
    )
print('✅  Comments added')

print('\n🎉  Seeding complete!\n')
print('━' * 40)
print('  🔐  Admin:    admin / admin123')
for u in USERS:
    print(f'  👤  {u["username"]:8s} / password123')
print('━' * 40)
print('  🚀  Run:  python manage.py runserver')
print('  🌐  Open: http://127.0.0.1:8000\n')
