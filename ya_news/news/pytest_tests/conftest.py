from datetime import timedelta

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from news.models import Comment, News


@pytest.fixture
def author(db, django_user_model):
    return django_user_model.objects.create_user(username='author')


@pytest.fixture
def reader(db, django_user_model):
    return django_user_model.objects.create_user(username='reader')


@pytest.fixture
def author_client(db, author):
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def reader_client(db, reader):
    client = Client()
    client.force_login(reader)
    return client


@pytest.fixture
def news(db):
    return News.objects.create(title='Новость', text='Текст новости')


@pytest.fixture
def comment(db, author, news):
    return Comment.objects.create(news=news, author=author, text='Комментарий')


@pytest.fixture
def news_items(db):
    today = timezone.localdate()
    return News.objects.bulk_create([
        News(
            title=f'Новость {days_ago}',
            text='Текст новости',
            date=today - timedelta(days=days_ago),
        )
        for days_ago in (4, 0, 10, 1, 9, 2, 8, 3, 7, 5, 6)
    ])


@pytest.fixture
def dated_comments(db, news, author):
    now = timezone.now()
    comments = Comment.objects.bulk_create([
        Comment(news=news, author=author, text=f'Комментарий {index}')
        for index in range(3)
    ])
    for comment, hours_ago in zip(comments, (1, 3, 2), strict=True):
        comment.created = now - timedelta(hours=hours_ago)
    Comment.objects.bulk_update(comments, ['created'])
    return comments


@pytest.fixture
def home_url():
    return reverse('news:home')


@pytest.fixture
def news_detail_url(news):
    return reverse('news:detail', args=(news.pk,))


@pytest.fixture
def login_url():
    return reverse('users:login')


@pytest.fixture
def comments_url(news_detail_url):
    return f'{news_detail_url}#comments'
