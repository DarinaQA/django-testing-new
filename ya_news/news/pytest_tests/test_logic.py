from datetime import timedelta
from http import HTTPStatus

import pytest
from django.urls import reverse
from pytest_django.asserts import assertRedirects

from news.models import Comment, News


def test_guest_cannot_create_comment(client, news_detail_url, comment):
    comment_count = Comment.objects.count()

    client.post(news_detail_url, {'text': 'Новый комментарий'})

    assert Comment.objects.count() == comment_count


def test_reader_can_create_comment(reader_client, reader, news, comment):
    target_news = News.objects.create(
        title='Вторая новость',
        text='Текст второй новости',
        date=news.date - timedelta(days=1),
    )
    url = reverse('news:detail', args=(target_news.pk,))
    text = 'Новый комментарий'
    comment_count = Comment.objects.count()

    response = reader_client.post(url, {'text': text})

    assertRedirects(
        response, f'{url}#comments', fetch_redirect_response=False,
    )
    assert Comment.objects.count() == comment_count + 1
    new_comment = Comment.objects.exclude(pk=comment.pk).get()
    assert new_comment.text == text
    assert new_comment.author_id == reader.pk
    assert new_comment.news_id == target_news.pk


def test_comment_with_bad_word_is_rejected(reader_client, news_detail_url):
    comment_count = Comment.objects.count()

    response = reader_client.post(news_detail_url, {'text': 'Ты редиска!'})

    assert response.context['form'].errors['text'] == ['Не ругайтесь!']
    assert Comment.objects.count() == comment_count


def test_author_can_edit_comment(author_client, comment, comments_url):
    url = reverse('news:edit', args=(comment.pk,))
    new_text = 'Исправленный комментарий'
    original_author_id = comment.author_id
    original_news_id = comment.news_id

    response = author_client.post(url, {'text': new_text})

    assertRedirects(response, comments_url, fetch_redirect_response=False)
    comment.refresh_from_db()
    assert comment.text == new_text
    assert comment.author_id == original_author_id
    assert comment.news_id == original_news_id


def test_author_can_delete_comment(author_client, comment, comments_url):
    url = reverse('news:delete', args=(comment.pk,))

    response = author_client.post(url)

    assertRedirects(response, comments_url, fetch_redirect_response=False)
    assert not Comment.objects.filter(pk=comment.pk).exists()


@pytest.mark.parametrize(('route', 'data'), (
    ('news:edit', {'text': 'Чужое изменение'}),
    ('news:delete', {}),
))
def test_reader_cannot_change_another_users_comment(
    reader_client, comment, route, data,
):
    url = reverse(route, args=(comment.pk,))
    original_text = comment.text
    original_author_id = comment.author_id
    original_news_id = comment.news_id
    comment_count = Comment.objects.count()

    response = reader_client.post(url, data)

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert Comment.objects.count() == comment_count
    comment.refresh_from_db()
    assert comment.text == original_text
    assert comment.author_id == original_author_id
    assert comment.news_id == original_news_id
