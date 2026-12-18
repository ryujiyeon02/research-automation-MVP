from research_automation.news_duplicates import group_near_duplicates


def article(index, title, excerpt='', source='publisher'):
    return {'id': str(index), 'title': title, 'text': title + '\n' + excerpt,
            'url': f'https://example.org/{index}', 'source_kind': source, 'publisher': 'Test',
            'published_at': f'2026-12-18T06:0{index}:00+00:00'}


def test_selects_informative_duplicate_and_preserves_alternate():
    shorter = article(1, '[속보] 일본은행, 기준금리 1.5%로 인상…31년 만에 최고')
    fuller = article(2, '일본은행, 기준금리 1.5%로 인상…31년 만에 최고 수준(종합)',
                     '금융정책결정회의에서 0.25%포인트 인상을 결정했다.')
    independent = article(3, '국내 기업 신규 고용이 감소했다')
    representatives, groups = group_near_duplicates([shorter, fuller, independent])
    assert [x['id'] for x in representatives] == ['2', '3']
    assert groups['2'] == [shorter]


def test_no_merging_different_numbers_or_policy_directions():
    items = [article(1, '일본은행, 기준금리 1.5%로 인상…31년 만에 최고 수준'),
             article(2, '일본은행, 기준금리 1.5%로 동결…31년 만에 최고 수준'),
             article(3, '일본은행, 기준금리 1.75%로 인상…31년 만에 최고 수준')]
    representatives, groups = group_near_duplicates(items)
    assert len(representatives) == 3 and not groups
