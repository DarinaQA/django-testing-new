from operator import attrgetter

from news.forms import CommentForm

NEWS_LIMIT = 10


def test_home_page_limits_news(client, home_url, news_items):
    response = client.get(home_url)

    assert len(response.context['object_list']) == NEWS_LIMIT


def test_home_page_shows_newest_news_first(client, home_url, news_items):
    expected_dates = sorted(
        (item.date for item in news_items), reverse=True,
    )[:NEWS_LIMIT]

    response = client.get(home_url)

    dates = [item.date for item in response.context['object_list']]
    assert dates == expected_dates


def test_news_detail_shows_oldest_comment_first(
    client, news_detail_url, dated_comments,
):
    expected_comments = sorted(dated_comments, key=attrgetter('created'))

    response = client.get(news_detail_url)

    comments = response.context['news'].comment_set.all()
    assert list(comments) == expected_comments


def test_guest_does_not_receive_comment_form(client, news_detail_url):
    response = client.get(news_detail_url)

    assert 'form' not in response.context


def test_reader_receives_comment_form(reader_client, news_detail_url):
    response = reader_client.get(news_detail_url)

    assert isinstance(response.context['form'], CommentForm)
