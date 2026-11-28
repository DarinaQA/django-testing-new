from http import HTTPStatus

import pytest
from django.contrib.auth import SESSION_KEY
from django.urls import reverse
from pytest_django.asserts import assertRedirects


@pytest.mark.parametrize('route', ('news:home', 'users:login', 'users:signup'))
def test_public_pages_are_available(client, db, route):
    url = reverse(route)

    response = client.get(url)

    assert response.status_code == HTTPStatus.OK


def test_news_detail_is_available(client, news_detail_url):
    response = client.get(news_detail_url)

    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize('route', ('news:edit', 'news:delete'))
def test_comment_pages_are_available_to_author(author_client, comment, route):
    url = reverse(route, args=(comment.pk,))

    response = author_client.get(url)

    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize('route', ('news:edit', 'news:delete'))
def test_comment_pages_are_hidden_from_reader(reader_client, comment, route):
    url = reverse(route, args=(comment.pk,))

    response = reader_client.get(url)

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.parametrize('route', ('news:edit', 'news:delete'))
def test_comment_pages_redirect_guests_to_login(
    client, comment, login_url, route,
):
    url = reverse(route, args=(comment.pk,))

    response = client.get(url)

    assertRedirects(
        response, f'{login_url}?next={url}', fetch_redirect_response=False,
    )


def test_logout_clears_session(author_client):
    url = reverse('users:logout')
    assert SESSION_KEY in author_client.session

    author_client.post(url)

    assert SESSION_KEY not in author_client.session
