import json
from datetime import date
from types import SimpleNamespace

from research_automation.llm.llama_cpp import LlamaCppOutputLimitError
from research_automation.llm.news_priority import HeadlineRatings, NewsEventGroups, NewsPriority, rank_priority_news


class RankingClient:
    def __init__(self):
        self.calls = []
        self.adapter_enabled = True

    def use_base_model(self):
        self.adapter_enabled = False
        return True

    def restore_adapters(self, previous):
        self.adapter_enabled = previous

    def generate_json(self, system, text, schema, operation, version, **kwargs):
        assert not self.adapter_enabled
        payload = json.loads(text)
        if schema is NewsEventGroups:
            return SimpleNamespace(parsed=NewsEventGroups(groups=[]))
        self.calls.append(payload)
        if schema is HeadlineRatings:
            rows = payload['articles']
            return SimpleNamespace(parsed=HeadlineRatings(ratings=[[row[0], 4 if 'vehicle import law' in row[1] else 2, 2] for row in rows]))
        rows = sorted(payload['articles'], key=lambda row: 'vehicle import law' not in row[1])
        return SimpleNamespace(parsed=NewsPriority(ratings=[[row[0], 4 if 'vehicle import law' in row[1] else 2, 2] for row in rows]))


def article(index, title=None, **changes):
    title = title or f'Headline {index}'
    return {'id': str(index), 'title': title, 'text': title, 'url': f'https://example.org/{index}',
            'publisher': 'Publisher', 'source_kind': 'publisher', 'content_level': 'headline_only',
            'published_at': '2026-12-17T15:00:00+00:00', **changes}


def run(client, articles, *, bodies=True):
    audit, rounds = [], []
    news = {'articles': articles, 'window_start': '2026-12-16T22:00:00+00:00',
            'cutoff': '2026-12-17T22:00:00+00:00'}
    picks = rank_priority_news(client, news, 'us', 8, session_date=date(2026, 12, 17),
                               body_candidates=bodies, audit=audit, rounds=rounds)
    return picks, audit, rounds


def test_unclassified_headline_reaches_local_model_before_body_fetch():
    client = RankingClient()
    items = [article(i) for i in range(55)] + [article(55, 'Parliament passes vehicle import law')]
    items += [article(56, url='https://news.google.com/item'),
              article(57)]
    # The date check must exclude a post-cutoff article before model judgment.
    items[-1]['published_at'] = '2026-12-17T22:01:00+00:00'
    picks, audit, rounds = run(client, items)
    first_round = [row for batch in client.calls[:-1] for row in batch['articles']]
    assert len(first_round) == 56
    assert picks[0]['id'] == '55'
    assert all(row['status'] == 'model_ranked' for row in rounds)
    assert next(row['score'] for row in audit if row['id'] == '55') == 4
    assert {row['reason'] for row in audit if row['id'] in {'56', '57'}} == {
        'no_direct_article_url', 'outside_window'}
    assert client.adapter_enabled


def test_body_stage_keeps_unknown_topic_when_model_ranks_it():
    client = RankingClient()
    items = [article(i, article_body='The company announced that its revenue increased by 15 percent.') for i in range(9)]
    for item in items:
        item['content_level'] = 'article_excerpt'
    items[-1]['title'] = 'Parliament passes vehicle import law'
    picks, audit, rounds = run(client, items, bodies=False)
    assert picks[0]['id'] == '8'
    assert len(picks) == 8
    assert all(pick['input_text'] for pick in picks)
    assert rounds[0]['status'] == 'model_ranked'


def test_missing_model_ratings_are_retried_without_replacing_valid_scores():
    class PartialClient(RankingClient):
        def generate_json(self, *args, **kwargs):
            result = super().generate_json(*args, **kwargs)
            if len(self.calls) == 1:
                result.parsed.ratings.pop()
            return result

    client = PartialClient()
    picks, audit, rounds = run(client, [article(i) for i in range(9)])
    assert len(picks) == 8
    assert len(client.calls) == 2
    assert len(client.calls[1]['articles']) == 1
    assert rounds[0]['status'] == 'model_ranked'
    assert len(rounds[0]['ratings']) == 9
    assert all(row['score'] == 2 for row in audit)


def test_model_event_grouping_prioritizes_distinct_high_impact_stories():
    class GroupClient(RankingClient):
        def generate_json(self, system, text, schema, operation, version, **kwargs):
            if schema is NewsEventGroups:
                return SimpleNamespace(parsed=NewsEventGroups(groups=[[1, 2, 3, 4]]))
            rows = json.loads(text)['articles']
            return SimpleNamespace(parsed=NewsPriority(ratings=[
                [row[0], 4 if row[0] <= 4 else 3, 2] for row in rows
            ]))

    picks, _, _ = run(GroupClient(), [article(i) for i in range(10)])
    assert [pick['id'] for pick in picks[:7]] == ['0', '4', '5', '6', '7', '8', '9']


def test_large_collection_uses_one_rating_pass_and_one_final_comparison():
    client = RankingClient()
    items = [article(i) for i in range(279)] + [article(279, 'Parliament passes vehicle import law')]
    picks, audit, rounds = run(client, items)
    first_pass = [row[0] for batch in client.calls[:-1] for row in batch['articles']]
    assert len(client.calls) == 8
    assert sorted(first_pass) == list(range(1, 281))
    assert len(client.calls[-1]['articles']) <= 28
    assert picks[0]['id'] == '279'
    assert len([row for row in rounds if row['stage'] == 'merge']) == 1
    assert all(row['score'] is not None for row in audit)


def test_truncated_rating_batch_is_split_instead_of_repeating_identical_request():
    class LimitedClient(RankingClient):
        def generate_json(self, system, text, schema, operation, version, **kwargs):
            if schema is NewsPriority:
                payload = json.loads(text)
                if len(payload['articles']) > 14:
                    self.calls.append(payload)
                    raise LlamaCppOutputLimitError(operation)
            return super().generate_json(system, text, schema, operation, version, **kwargs)

    client = LimitedClient()
    picks, audit, rounds = run(client, [article(i) for i in range(28)])
    assert [len(call['articles']) for call in client.calls] == [28, 14, 14]
    assert len(picks) == 8
    assert rounds[0]['status'] == 'model_ranked'
    assert all(row['score'] is not None for row in audit)


def test_near_duplicate_is_only_rated_once_and_alternate_remains_available():
    client = RankingClient()
    short = article(1, '[속보] 일본은행, 기준금리 1.5%로 인상…31년 만에 최고')
    full = article(2, '일본은행, 기준금리 1.5%로 인상…31년 만에 최고 수준(종합)')
    full['text'] += '\n금융정책결정회의에서 기준금리 인상을 결정했다.'
    picks, audit, _ = run(client, [short, full])
    assert len(client.calls[0]['articles']) == 1
    assert [item['id'] for item in picks] == ['2', '1']
    assert picks[0]['body_alternate_event'] == picks[1]['body_alternate_event']
    assert next(row['reason'] for row in audit if row['id']=='1') == 'near_duplicate_alternate'


def test_low_rated_numeric_macro_release_is_still_requested_and_promo_is_excluded():
    class LowMacroClient(RankingClient):
        def generate_json(self, system, text, schema, operation, version, **kwargs):
            payload = json.loads(text)
            if schema is NewsEventGroups:
                return SimpleNamespace(parsed=NewsEventGroups(groups=[]))
            self.calls.append(payload)
            return SimpleNamespace(parsed=schema(ratings=[[row[0], 0 if '소비자물가' in row[1] else 4, 4]
                                                           for row in payload['articles']]))
    items = [article(i) for i in range(40)]
    items.append(article(40, '日 11월 근원 소비자물가 2.6% 상승'))
    items.append(article(41, '[MK시그널] 관심주 추천 후 상승률 14.9% 기록'))
    client = LowMacroClient()
    picks, audit, rounds = run(client, items)
    assert '40' in [item['id'] for item in picks]
    assert '41' not in [item['id'] for item in picks]
    assert next(row for row in audit if row['id']=='40')['score'] == 0
    assert next(row for row in audit if row['id']=='40')['reason'] == 'formal_source_review_reserve'
    assert next(row for row in audit if row['id']=='41')['reason'] == 'publisher_stock_promotion_or_mover_digest'
    assert any('일본' in row[1] for call in client.calls for row in call['articles'] if '소비자물가' in row[1])


def test_equally_rated_headlines_keep_newest_across_batches():
    items = [article(i) for i in range(100)]
    items[-1]["published_at"] = "2026-12-17T21:30:00+00:00"
    picks, _, _ = run(RankingClient(), items)
    assert picks[0]["id"] == "99"


def test_low_rated_routine_official_press_releases_do_not_take_reserved_slots():
    class ReleaseClient(RankingClient):
        def generate_json(self, system, text, schema, operation, version, **kwargs):
            if schema is NewsEventGroups:
                return SimpleNamespace(parsed=NewsEventGroups(groups=[]))
            payload = json.loads(text)
            self.calls.append(payload)
            return SimpleNamespace(parsed=schema(ratings=[
                [row[0], 0 if "ADP" in row[1] or "소비자물가" in row[1] else 4, 4]
                for row in payload["articles"]]))
    items = [article(i) for i in range(45)] + [
        article(45, "ADP to Announce Quarterly Results Next Month", source_kind="official"),
        article(46, "ADP expands corporate hiring partnership", source_kind="official"),
        article(47, "11월 소비자물가 2.6% 상승", source_kind="official", macro_release=True),
    ]
    picks, _, rounds = run(ReleaseClient(), items)
    assert {"45", "46"}.isdisjoint(item["id"] for item in picks)
    assert "47" in {item["id"] for item in picks}
    assert next(row for row in rounds if row["stage"] == "source_review_reserve")["protected_ids"] == ["47"]


def test_material_credit_change_and_abnormal_market_driver_reserved():
    from research_automation.llm.news_priority import reserve_source_review
    candidates = {0: article(0, '미국 소비자신뢰지수 92.2포인트 하락'),
                  1: article(1, 'S&P, 엔비디아 신용등급 AA-로 강등'),
                  2: article(2, '국제유가, 중동 무력충돌 격화에 3%대 상승', market_driver_report=True),
                  3: article(3, '일반 기업 기사')}
    assert set(reserve_source_review(candidates, {'0': 4, '1': 4, '2': 4, '3': 4})) == {0, 1, 2}


def test_headline_roundup_is_not_a_body_candidate():
    items = [article(1, '[연합뉴스 이 시각 헤드라인] - 14:30'), article(2, 'Parliament passes vehicle import law')]
    picks, _, _ = run(RankingClient(), items)
    assert [item['id'] for item in picks] == ['2']


def test_trade_truce_and_pce_use_cross_language_event_keys():
    from research_automation.issues import news_event

    assert news_event(article(1, "U.S., China extend trade truce by six months"), "us") == news_event(
        article(2, "미·중 무역휴전 6개월 연장…다우 5만선 탈환"), "us")
    assert news_event(article(1, "U.S., China extend trade truce by six months"), "us") is not None
    assert news_event(article(3, "Canada and Mexico extend trade truce"), "us") is None


def test_large_fund_commitment_with_high_model_score_gets_body_review():
    from research_automation.llm.news_priority import reserve_source_review
    from research_automation.issues import news_event

    source = article(1, "SK하이닉스, 내년 AI·반도체 펀드에 13조4천억 출자 결정")
    follow_up = article(2, "SK하이닉스, 내년 AI·반도체 펀드에 13조4000억원 출자 결정")
    routine = article(3, "제조사, 내년 펀드에 10억원 출자 결정")
    assert news_event(source, "kr") == news_event(follow_up, "kr")
    assert reserve_source_review({1: source, 2: routine}, {"1": 4, "3": 4}) == [1]


def test_measured_pension_allocation_and_hedging_decision_reaches_body_review():
    from research_automation.issues import macro_issue_title
    from research_automation.llm.news_priority import reserve_source_review

    policy = article(1, "국민연금, 내년 국내주식 비중 상한 24.8%…환헤지 1년 연장")
    assert macro_issue_title(policy["title"], "kr")
    assert reserve_source_review({1: policy, 2: article(2, "증권사 본부장 인사")}, {"1": 4, "2": 4}) == [1]
