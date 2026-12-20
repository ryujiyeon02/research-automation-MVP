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


def test_same_publication_can_include_an_extra_figure_and_shorter_syndicated_lead():
    lead = '지난해 일반정부 부채가 두 차례 추가경정예산 편성에 따른 국고채 발행 증가 등의 영향으로 1년 새 156조원 넘게 늘었다.'
    a = article(1, '작년 일반정부 부채 1400조 넘어…GDP 대비 부채 비율도 역대 최고', lead)
    b = article(2, '작년 일반정부 부채 1천400조원 돌파…GDP 대비 53.3% 역대 최고', '(세종=연합뉴스) 김 기자 = ' + lead)
    reps, groups = group_near_duplicates([a,b])
    assert len(reps) == 1
    assert reps[0]['id'] == '2'
    assert groups['2'] == [a]
