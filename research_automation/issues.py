"""Topic discovery over headlines, not a claim of causal analysis or completeness."""
import re
from datetime import datetime, timedelta

HOUSE_HEARING = re.compile(r"하원|\bhouse (?:foreign affairs|select committee|committee|hearing|interview|panel)\b", re.I)
SENATE_HEARING = re.compile(r"상원|\bsenate\b", re.I)
HEARING = re.compile(r"청문회|증언|hearing|testif|testimony", re.I)
CHIP_DIVERSION = re.compile(r"우회\s*(?:반출|유출|수출)|밀반출|chip (?:diversion|smuggling)", re.I)
HEARING_RESULT = re.compile(
    r"증언했|증언에서|공개 질의에서|청문회에서|출석했|질문에 답했|testified|told (?:senators|the committee)|"
    r"told lawmakers|at (?:the|a) (?:senate )?hearing", re.I,
)
HEARING_PREVIEW = re.compile(r"예정|앞두|전망|\b(?:will|set to|due to|faces?|preview)\b", re.I)

# Families used for coverage and for keeping multiple rewrites out of the lead news list.
US_TRADE_TRUCE_TOPIC = "미중 무역휴전 연장"
US_PCE_TOPIC = "미국 PCE 물가"
US_GDP_TOPIC = "미국 GDP 발표"
CAPITAL_COMMITMENT_TOPIC = "대규모 펀드 출자"
PENSION_MARKET_POLICY_TOPIC = "연기금 자산배분·외환정책"
LARGE_FUND_COMMITMENT = re.compile(
    r"(?:펀드|\bfund\b).{0,30}(?:[1-9]\d*(?:[.,]\d+)?\s*조|[1-9]\d{1,}억\s*달러|\$[1-9]\d*(?:\.\d+)?\s*billion).{0,22}"
    r"(?:출자|투자|commit|invest)|(?:펀드|\bfund\b).{0,25}(?:출자|commit).{0,14}"
    r"(?:[1-9]\d*(?:[.,]\d+)?\s*조|[1-9]\d{1,}억\s*달러|\$[1-9]\d*(?:\.\d+)?\s*billion)",
    re.I,
)


LEAD_TOPICS = tuple((label, re.compile(pattern, re.I)) for label, pattern in (
    (US_TRADE_TRUCE_TOPIC, r"^(?=.*(?:미[·ㆍ\s-]?중|중국|\bchina\b|베선트|bessent)).*?(?:(?:무역|관세)\s*휴전.{0,26}연장|연장.{0,26}(?:무역|관세)\s*휴전|"
     r"(?:extends?|extended|extension).{0,36}(?:trade|tariff) truce|(?:trade|tariff) truce.{0,28}(?:extend|extension))"),
    (PENSION_MARKET_POLICY_TOPIC,
     r"(?:연기금|국민연금).{0,55}(?:환\s*헤지|외환\s*스(?:와프|왑)|"
     r"국내주식.{0,15}(?:상한|한도|허용범위|비중))"),
    (CAPITAL_COMMITMENT_TOPIC, LARGE_FUND_COMMITMENT.pattern),
    (US_PCE_TOPIC, r"\bpersonal income and outlays\b|\bpersonal consumption expenditures (?:price|inflation)|"
     r"\bpce\b.{0,16}(?:물가|price index|inflation)|물가.{0,12}\bpce\b"),
    (US_GDP_TOPIC, r"\b(?:real )?gdp\b.{0,40}(?:third estimate|second estimate|advance estimate|성장률|확정치|잠정치)|"
     r"(?:미국|美).{0,24}gdp.{0,16}(?:성장|발표)"),
    ("수출입 지표", r"\d{1,2}월\s*수출입\s*동향|(?:^|\]\s*)\d{1,2}월\s*수출\s*(?:\d|[0-9천조억]|사상|역대)"),
    ("생산자물가 지표", r"생산자\s*물가|producer price index|\bppi\b"),
    ("물가 지표", r"(?:소비자\s*물가|근원물가|(?:올해|연간)\s*물가).{0,32}(?:\d\s*%|상승률|둔화)|consumer price index|\bcpi\b"),
    ("은행 건전성", r"(?:bank|은행).{0,50}(?:failur|closed|seized|receivership|폐쇄|파산)|fdic.{0,35}receiver|bank failure"),
    ("기업 소송", r"countersu|counterclaim|맞소송|영업비밀.{0,18}소송|trade secrets.{0,30}lawsuit"),
    ("기업 인수·합병", r"경영권.{0,12}인수|인수[·\s]*(?:합병|결정)|타법인주식.{0,12}취득결정|"
     r"\b(?:acquires?|acquisition|merger)\b"),
    ("한국 산업활동 지표", r"산업활동동향|\d{1,2}월.{0,12}(?:전산업\s*생산|산업\s*생산|생산).{0,30}(?:증가|감소|\d)|\d{1,2}월.{0,15}(?:생산|소매판매).{0,38}설비투자"),
    ("소비·유통", r"black friday|cyber monday|블랙프라이데이|사이버먼데이|retail sales|소매판매"),
    ("시장 안정 발언", r"대통령.{0,30}(?:증시|증안펀드|시장 안정)|(?:증시|시장) 변동성이 비정상"),
    ("증시 안정 정책", r"증안펀드|증권시장안정펀드|시장안정.{0,5}점검회의"),
    ("채권·자금시장 안정", r"시장\s*안정\s*프로그램|채권.{0,10}자금시장.{0,12}안정"),
    ("정책금융", r"국민성장펀드|새만금.{0,15}(?:ai|인공지능|gpu)"),
    ("데이터센터 공급 계약", r"데이터센터.{0,60}(?:수주|공급|본계약)|(?:수주|공급|본계약).{0,46}데이터센터"),
    ("거래소·상장제도", r"(?:시총|시가총액|동전주|관리종목).{0,35}(?:상폐|상장폐지|퇴출)|상장규정.{0,6}개정|상장폐지.{0,10}(?:기준|요건)|delisting"),
    ("기업 지배구조 제도", r"의무\s*공개\s*매수"),
    ("휴머노이드", r"휴머노이드|humanoid"),
    ("통신 인프라", r"광통신|통신장비|위성통신망|optical network|(?:spacex|스페이스x).{0,25}5g"),
    ("경제 성장률 전망", r"(?:경제성장률|경제\s*성장률|GDP\s*성장률|정부.{0,25}성장률).{0,40}(?:전망|상향|하향)|경제정책방향"),
    ("소비자신뢰 지표", r"소비자\s*(?:신뢰지수|심리지수|동향조사)|consumer confidence (?:index|drops?|falls?|retreats?|slumps?|rises?)|consumer confidence$"),
    ("국제유가", r"^(?:\[[^\]]+\]\s*)?(?:국제유가|유가[, ]|원유 가격|(?:global )?oil prices|brent crude|wti crude)"),
    ("기업 신용등급", r"신용등급.{0,18}(?:강등|하향|상향|격상)|credit rating.{0,24}(?:downgrad|upgrad|cut|lower|rais)|(?:downgrad|upgrad|cut|lower|rais).{0,35}credit rating"),
    ("미국 주간 실업수당", r"\b(?:initial )?jobless claims\b|\bunemployment (?:insurance )?(?:weekly |initial )?claims\b|실업\s*수당.{0,6}(?:청구|신청)"),
    ("고용·경기 지표", r"job openings|\bjolts\b|\bism\b.{0,18}(?:pmi|manufacturing)|제조업.{0,8}pmi|구인 건수"),
    ("기업 실적", r"(?:reports?|posts?|beats?|misses?).{0,50}(?:earnings|financial results)|earnings.{0,16}(?:beat|miss|forecast)|"
     r"(?:upbeat|record|weak|strong) earnings|\bQ[1-4]\b.{0,28}(?:revenue|earnings)|"
     r"(?:quarter|fiscal \d{4}).{0,24}\bresults\b|revenue.{0,12}(?:beat|miss)|"
     r"(?:실적 발표|실적 공개|실적 상회)"),
    ("미국 국채금리", r"미국 국채|미 국채|美국채|미국채|treasury yields?"),
    ("미 의회·규제", r"(?:의회|청문회|congress).{0,24}(?:증언|출석|testify|hearing)|"
     r"(?:젠슨\s*황|엔비디아).{0,40}(?:의회|청문회|우회\s*(?:반출|유출|수출)|밀반출)"),
    ("미 민간고용", r"\badp\b.{0,32}(?:national employment report|private-sector employment|민간고용)"),
    ("지수 마감", r"(?:뉴욕증시|코스피|코스닥).{0,55}(?:마감|반등|하락|상승|급등|급락)|(?:마감|반등|하락|상승|급등|급락).{0,55}(?:뉴욕증시|코스피|코스닥)|close out|ends? (?:higher|lower)|stocks? (?:jump|rise|fall)"),
))

KOREAN_POLICY_TOPICS = {"시장 안정 발언", "증시 안정 정책", "채권·자금시장 안정", "정책금융", "거래소·상장제도", "기업 지배구조 제도"}
RAIL_NETWORK_PLAN = re.compile(r"제?\s*(\d+)\s*차\s*(?:국가\s*)?철도망(?:\s*구축\s*계획)?")
RETIREMENT_AGE = re.compile(r"정년\s*(?:연장|65세)|65세\s*정년")
SNAPSHOT_TOPICS = {"수출입 지표", "물가 지표", "고용·경기 지표", "지수 마감", "미국 국채금리"}
MARKET_INTERRUPTION = re.compile(r"사이드\s*카|서킷\s*브레이커|프로그램\s*(?:매수|매도)\s*호가\s*일시\s*효력\s*정지")
INTERRUPTION_PREVIEW = re.compile(
    r"미발동|(?:경우|때)\s*발동|발동\s*(?:가능성|우려|요건|기준|조건|임박|검토|대비|예정|예고|안\s|되지\s*않|하지\s*않)"
)
CONTRACT_HEADLINE = re.compile(
    r"(?<!공장)수주|본\s*계약|공급\s*(?:계약|하기로)|단일판매[·\s]*공급계약|"
    r"(?:인수|매각).{0,22}계약|계약.{0,14}(?:체결|수주)"
)
CONTRACT_SPECULATION = re.compile(r"수주\s*(?:확대|증가|회복|개선)?\s*(?:기대|전망)")
US_CONTRACT_HEADLINE = re.compile(
    r"\b(?:supply|purchase|procurement)\s+(?:contracts?|orders?|agreements?)\b|"
    r"\b(?:wins?|awarded|signs?).{0,32}\b(?:contracts?|supply deals?)\b", re.I
)
US_PAYROLLS = re.compile(
    r"\b(?:non[- ]?farm (?:payrolls?|employment)|employment situation|U\.?S\.? (?:economy )?.{0,20}(?:added|shed|lost) .{0,20}jobs)\b|"
    r"(?:미국|美|미\s).{0,13}(?:\d{1,2}월\s*)?(?:비농업|고용|일자리)|\b(?:november|october|september|august|july|june|may|april|march|february|january|december) jobs report\b", re.I
)
US_PAYROLL_PREVIEW = re.compile(r"what to expect|ahead of|before (?:the )?release|preview|발표\s*(?:예정|앞두|전망)|대기\s*중|발표\s*전", re.I)
FILING_DELAY = re.compile(
    r"\bNT\s+10-[QK]\b|\b(?:delay\w*|miss\w*).{0,35}\b(?:10-[QK]|filing|quarterly report)\b|"
    r"\bmaterial weaknesses?\b.{0,30}\b(?:financial reporting|internal control)\b|"
    r"(?:분기|연차)\s*보고서.{0,23}제출.{0,8}(?:연기|지연|늦|넘)|(?:재무|내부)\s*통제.{0,12}(?:중대|결함|취약)", re.I
)
AI_REVENUE_TARGETS = re.compile(
    r"(?:open\s*ai|anthropic|오픈\s*ai|앤트로픽).{0,80}"
    r"(?:internal (?:revenue )?(?:target|forecast)|annualized revenue|revenue|매출.{0,18}(?:목표|미달|둔화|정체)|성장.{0,6}(?:정체|둔화))", re.I
)
KR_GROWTH_FORECAST = re.compile(
    r"(?:OECD|IMF|한국은행|KDI).{0,28}(?:한국|韓|국내|우리나라).{0,16}성장률|"
    r"(?:한국|韓|국내).{0,16}성장률.{0,28}(?:OECD|IMF|한국은행|KDI)", re.I
)
KR_TRADE_DEVELOPMENT = re.compile(r"(?:무역협정|자유무역협정|\bFTA\b).{0,22}(?:재개|타결|발효|협상\s*개시)", re.I)
KR_FINANCIAL_EXEMPTION = re.compile(
    r"(?:금융위|금융당국|신산업|정책성?\s*펀드|모태펀드).{0,64}면책(?:\s*(?:특례|대상|확대|적용|의결)|…)"
)
KR_QUERY_REPLY = re.compile(r"(?:인수|합병|매각|투자|공급계약|거래정지|상장폐지).{0,42}조회공시.{0,12}답변")
KR_MERGER_MILESTONE = re.compile(r"합병.{0,25}(?:신고서.{0,8}효력|금감원\s*승인|주총.{0,8}(?:승인|가결))")
KR_GOVERNANCE_UPDATE = re.compile(r"(?:자본시장대전환위|금융위|금융당국).{0,64}(?:일반주주|의무\s*공개\s*매수)")
KR_OVERNIGHT_CHIPS = re.compile(r"뉴욕\s*증시|나스닥|필라델피아\s*반도체|AI\s*인프라주", re.I)
BROKER_INDUSTRY_RESULTS = re.compile(r"(?:증권사|증권회사|증권[·\s]*선물회사).{0,24}(?:순이익|순익|영업실적)")
CLINICAL_APPROVAL = re.compile(r"(?:임상|\d[bB]?(?:[/·]\d)?상).{0,22}승인")
DRUG_CODE = re.compile(r"(?<![A-Za-z0-9])([A-Z]{2,6})-?(\d{2,6})(?![A-Za-z0-9])")
ISSUE_ACTION = re.compile(
    r"체결|본계약|수주|승인|집행|연장|결성|선임|공급(?:한다|하기로| 계약)|"
    r"approved|signed|awarded|agreed|acqui[rs]|orders?\b|contracts?\b", re.I)

DETAIL_SIGNALS = re.compile(
    r"소비.{0,16}(?:억|최대)|(?:online sales|online spend)[^.!?]{0,55}\d|spend[s]? \$|"
    r"캐피탈콜|납입.{0,8}(?:결정|개시)|지원.{0,6}승인|\d조.{0,12}지원|"
    r"현장 투입|처음 공개|첫 공개|첫 휴머노이드|관리종목.{0,8}(?:면제|제외)|"
    r"counterclaim|countersu|은행.{0,30}(?:폐쇄|파산)|(?:bank|regulators).{0,35}(?:seized|shut|failure|receiver)|appoints receiver|"
    r"job openings.{0,22}(?:rose|fell|reach|stood|little changed|\d)|"
    r"(?:upbeat|record) earnings|earnings.{0,16}(?:beat|miss)|(?:beats?|misses?).{0,20}earnings", re.I,
)


def news_topic(title: str) -> str | None:
    for label, pattern in LEAD_TOPICS:
        if pattern.search(title):
            return label
    return None


def macro_issue_title(title: str, region: str) -> bool:
    """Classify economic releases and standalone macro-market reports for presentation."""
    if region == "us" and re.search(r"Texas Manufacturing Outlook Survey|(?:댈러스 연은|댈러스 연준).{0,14}제조업", title, re.I):
        return True
    if news_topic(title) in {US_PCE_TOPIC, US_GDP_TOPIC, PENSION_MARKET_POLICY_TOPIC, "수출입 지표", "물가 지표", "생산자물가 지표", "고용·경기 지표", "미국 주간 실업수당", "미 민간고용",
                             "소비자신뢰 지표", "경제 성장률 전망", "국제유가", "미국 국채금리", "채권·자금시장 안정"}:
        return True
    if region == "us":
        return bool(FOMC_MINUTES_TITLE.search(title)) or us_priority_topic(title) in {US_PPI_TOPIC, US_RETAIL_TOPIC, "미국 월간 고용"}
    if news_topic(title) == "한국 산업활동 지표":
        return True
    return bool(re.search(r"경제정책방향|경제성장전략|정부.{0,25}성장률|한국은행.{0,35}생산자물가|\d{1,2}월\s*생산자물가", title))


def news_detail(title: str) -> bool:
    return DETAIL_SIGNALS.search(title) is not None


KR_EMPLOYMENT_TOPIC = "한국 월간 고용"
KR_EMPLOYMENT = re.compile(r"고용\s*동향|취업자.{0,28}(?:증가\s*폭|청년\s*고용률)|"
                           r"\d{1,2}월\s*취업자.{0,22}(?:\d|늘어|줄어|증가|감소)")
US_TRADE_RESTRICTION_TOPIC = "미국 통상 규제"
US_TRADE_RESTRICTION = re.compile(
    r"(?=.*(?:미국|美|미\s|\b(?:U\.?S\.?|Congress|Senate|House|Trump)\b))"
    r"(?=.*(?:중국|中|\b(?:China|Chinese)\b))"
    r"(?=.*(?:금지|수출\s*통제|수입\s*제한|관세|\b(?:ban\w*|restrictions?|export controls?|tariffs?)\b))"
    r"(?=.*(?:가결|통과|서명|\b(?:pass\w*|vot\w*|sends?|signed)\b))", re.I,
)

US_CHIP_PARTNERSHIP_TOPIC = "미국 반도체 공급망 협력"
US_CHIP_PARTNERSHIP = re.compile(
    r"(?=.*(?:반도체|메모리|\b(?:semiconductor|chips?|memory)\b))"
    r"(?=.*(?:협력\s*(?:계약|확대)|동맹|공급\s*계약|개발\s*계약|"
    r"\b(?:expand\w*|sign\w*|ink\w*)\b.{0,45}\b(?:partnership|agreement|deal)\b))",
    re.I,
)
KR_GREENBOOK_TOPIC = "한국 경기 판단"
KR_GREENBOOK = re.compile(
    r"그린북|최근\s*경제동향|(?:정부|재경부|재정경제부).{0,65}"
    r"(?:소비.{0,24}(?:주춤|둔화|개선)|(?:성장세|경기).{0,24}(?:견조|회복|둔화))"
)
US_RETAIL_TOPIC = "미국 소매판매"
US_RETAIL = re.compile(
    r"(?=.*(?:\b(?:U\.?S\.?|United States|Americans?)\b|미국|美))"
    r"(?=.*(?:\bretail sales\b|소매\s*판매))"
    r"(?=.*(?:\d[\d.]*\s*%|\b(?:flat(?:ten\w*)?|rose|rises?|fell|falls?|stall\w*|steady|unchanged)\b|보합|제자리|증가|감소|상승|하락))",
    re.I,
)
US_PPI_TOPIC = "미국 생산자물가"
US_PPI = re.compile(
    r"(?=.*(?:(?:producer prices?|producer price index|PPI)|생산자\s*물가))"
    r"(?=.*(?:\d[\d.]*\s*%|(?:rose|rises?|fell|falls?|declined?|increased?)|상승|하락|내려|올라))",
    re.I,
)

US_DATA_CENTER_DEBT_TOPIC = "미국 AI 데이터센터 금융"
US_DATA_CENTER_DEBT = re.compile(
    r"(?=.*(?:data[ -]?cent(?:er|re)|data[ -]campus|데이터\s*센터))"
    r"(?=.*(?:\b(?:bonds?|debt|loans?|financ(?:e|es|ing)|senior secured notes|interest.cost|credit support)\b|채권|차입|금융|조달))"
    r"(?=.*(?:\b(?:offers?|offerings?|announces?|agrees?|subsid(?:y|iz\w+)|backstop|guarantee)\b|발행|조달|지원|보증))",
    re.I,
)
KR_IMPORT_EXPORT_PRICES_TOPIC = "한국 수출입물가"
KR_IMPORT_EXPORT_PRICES = re.compile(
    r"수출입\s*물가\s*지수|"
    r"\d{1,2}월\s*(?:수출입|수입|수출)\s*물가.{0,43}(?:\d[\d.]*\s*%|상승|하락|[↑↓])"
)

US_FUNDING_TOPIC = "미국 연방정부 예산"
US_FUNDING_ACTION = re.compile(
    r"(?=.*(?:셧다운|\bshutdown\b))"
    r"(?=.*(?:예산안|\bfunding\b|\bspending bill\b|\bstopgap\b))"
    r"(?=.*(?:통과|가결|서명했|서명해|\b(?:signs?|signed|passes|passed|averted)\b))",
    re.I,
)


def us_priority_topic(title: str) -> str | None:
    if US_TRADE_RESTRICTION.search(title):
        return US_TRADE_RESTRICTION_TOPIC
    if US_CHIP_PARTNERSHIP.search(title):
        return US_CHIP_PARTNERSHIP_TOPIC
    if US_RETAIL.search(title) and not US_PAYROLL_PREVIEW.search(title):
        return US_RETAIL_TOPIC
    if US_PPI.search(title) and not US_PAYROLL_PREVIEW.search(title):
        return US_PPI_TOPIC
    if US_DATA_CENTER_DEBT.search(title):
        return US_DATA_CENTER_DEBT_TOPIC
    if US_FUNDING_ACTION.search(title):
        return US_FUNDING_TOPIC
    if FILING_DELAY.search(title):
        return "미국 공시·내부통제"
    if US_PAYROLLS.search(title) and not US_PAYROLL_PREVIEW.search(title):
        return "미국 월간 고용"
    if AI_REVENUE_TARGETS.search(title):
        return "AI 기업 매출·전망"
    return None


KR_FISCAL_POLICY = re.compile(r"예산.{0,32}조기\s*집행|조기\s*집행.{0,24}(?:정부|재정|예산)")


KR_MERGER_BLOCK = re.compile(r"공정위|공정거래위원회")
FOMC_MINUTES_TITLE = re.compile(r"^Minutes of the Federal Open Market Committee\b", re.I)


def kr_priority_topic(title: str) -> str | None:
    if KR_MERGER_BLOCK.search(title) and re.search(r"기업결합|합병", title) and re.search(r"불허|금지", title):
        return "기업결합 금지 결정"
    if KR_GREENBOOK.search(title):
        return KR_GREENBOOK_TOPIC
    if KR_EMPLOYMENT.search(title) and not re.search(r"전망|예상|예정", title):
        return KR_EMPLOYMENT_TOPIC
    if KR_IMPORT_EXPORT_PRICES.search(title) and not re.search(r"전망|예상|예정", title):
        return KR_IMPORT_EXPORT_PRICES_TOPIC
    if KR_FISCAL_POLICY.search(title):
        return "한국 재정 집행"
    if KR_FINANCIAL_EXEMPTION.search(title):
        return "금융 제재 면책"
    if KR_QUERY_REPLY.search(title):
        return "기업 주요 조회공시 답변"
    if KR_MERGER_MILESTONE.search(title):
        return "기업 합병 절차"
    if KR_GOVERNANCE_UPDATE.search(title):
        return "기업 지배구조 제도"
    if KR_GROWTH_FORECAST.search(title):
        return "한국 성장률 전망"
    if KR_TRADE_DEVELOPMENT.search(title) and re.search(r"한국|\b한[·\s-]|한미|한중|한일|한EU|한-", title, re.I):
        return "한국 통상 정책"
    if (KR_OVERNIGHT_CHIPS.search(title) and re.search(r"엔비디아|오픈\s*AI|\bNVIDIA\b", title, re.I)
            and not re.search(r"개장|출발|장중", title)):
        return "미국 반도체 후속 동향"
    if (topic := us_priority_topic(title)) == "미국 월간 고용":
        return topic
    if topic == "미국 공시·내부통제" and re.search(r"엔비디아|\bNVIDIA\b|반도체", title, re.I):
        return "미국 반도체 후속 동향"
    return None


def korean_policy_background(article: dict) -> bool:
    title = article["title"]
    text = title + "\n" + (article.get("article_body") or article.get("text", ""))[:600]
    return bool(
        (RAIL_NETWORK_PLAN.search(text) and re.search(r"공청회|계획안|계획\s*수립안", text))
        or (RETIREMENT_AGE.search(title) and re.search(r"공식\s*입장|청년\s*달래기", title))
        or (re.search(r"특별\s*연장근로|노동특례", title) and re.search(r"개선\s*검토|사회적\s*대화", title))
    )


def korean_contract(title: str) -> bool:
    topic = news_topic(title)
    return topic not in KOREAN_POLICY_TOPICS | {"기업 실적"} and (
        topic == "기업 인수·합병" or bool(CONTRACT_HEADLINE.search(title))
    )


def korean_market_interruption(text: str) -> bool:
    return any(
        MARKET_INTERRUPTION.search(line)
        and re.search(r"코스피|코스닥|유가증권시장|한국거래소", line)
        and not INTERRUPTION_PREVIEW.search(line)
        and re.search(r"발동|(?:사이드\s*카|서킷\s*브레이커)(?:가|이)\s*(?:작동|걸렸)|효력.{0,12}(?:정지됐|멈췄)", line)
        for line in re.split(r"(?<=[.!?。])\s+|\n", text)
    )


ROUTINE_DIVIDEND = re.compile(r"결산\s*(?:현금\s*)?배당|현금[·\s]*현물배당|\b(?:cash|quarterly|regular) dividend\b", re.I)
DIVIDEND_PCT = re.compile(
    r"(?:배당금|주당|배당).{0,50}(?:전년|전기|예상|컨센서스).{0,45}?(\d+(?:\.\d+)?)\s*%\s*(?:증가|증액|감소|증감|상회|하회)|"
    r"(?:raises?|increases?|cuts?).{0,20}dividend.{0,25}by\s+(\d+(?:\.\d+)?)\s*%", re.I)
DIVIDEND_POLICY = re.compile(r"(?:신규|새로운|새)\s*주주환원\s*정책|첫\s*배당", re.I)


def material_dividend(article: dict) -> bool:
    if not ROUTINE_DIVIDEND.search(article["title"]):
        return False
    evidence = article.get("article_body") or article.get("text", "")
    return bool(DIVIDEND_POLICY.search(evidence) or any(
        float(match[1] or match[2]) >= 20 for match in DIVIDEND_PCT.finditer(evidence)
    ))


def lead_exclusion(article: dict) -> str | None:
    title = article["title"]
    if (re.search(r"\bpassport (?:data|details)\b", title, re.I)
            and re.search(r"\bborder\b", title, re.I)
            and re.search(r"\b(?:expos\w+|leak\w*|hack\w*|breach\w*)\b", title, re.I)):
        return "passport_breach_without_market_development"
    if article.get("hearing_status") == "preview":
        return "scheduled_event_preview"
    if re.search(r"^\[(?:포토|마켓뷰)\]|장\s*전\s*(?:시황|전망)", title):
        return "photo_or_market_preview"
    if re.search(r"\[머니닥터 시장진단\]|\[증권사.{0,10}(?:전망|추천)\]|\bmarket outlook\b", title, re.I):
        return "market_opinion"
    if (re.search(r"^\s*(?:\[[^\]]+\]\s*)?[^\s,:\"“]{1,15}증권\s*[\"“:]", title)
            and news_topic(title) != "기업 인수·합병"):
        return "broker_attributed_opinion"
    if ROUTINE_DIVIDEND.search(title) and not material_dividend(article):
        return "routine_dividend_without_comparison"
    if article.get("body_status") in {"excluded_after_cutoff", "excluded_outside_window"}:
        return "outside_article_cutoff"
    return None


def korean_editorial_exclusion(title: str) -> str | None:
    if (re.search(r"(?:중기|중소기업)중앙회(?:장)?", title)
            and re.search(r"선거|후보", title) and not re.search(r"정책|제도|지원\s*규모", title)):
        return "industry_association_election"
    if re.search(r"^\s*\[MK\s*시그널\]", title, re.I):
        return "stock_signal_promotion"
    if re.search(r"변호사\s*영입|영입.{0,12}변호사", title):
        return "law_firm_personnel_notice"
    if (re.search(r"대학(?:교)?|[가-힣]{2,7}대(?:[,\s]|$)", title)
            and re.search(r"서명\s*운동|서명\s*캠페인", title)):
        return "university_petition"
    if re.search(r"^\[표\]|이\s*시각\s*헤드라인|주요뉴스\s*종합|뉴스\s*브리핑\s*모음", title):
        return "headline_digest"
    if re.search(r"(?:사형|총살형|교수형).{0,12}집행", title) and not re.search(r"제재|공급망|주가|금리", title):
        return "crime_without_market_link"
    if (re.search(r"기술\s*(?:을\s*)?살펴|적용점\s*모색|현장\s*견학|골든벨.{0,7}개최|(?:장관상|대상|어워드)\s*수상", title)
            and not re.search(r"신규\s*투자|투자.{0,8}(?:확정|발표|승인)|협약\s*체결|수요\s*전망", title)):
        return "visit_or_routine_event"
    return None


def news_event(article: dict, region: str) -> str | None:
    if event := article.get("event_key"):
        return event
    title = article["title"]
    if (region == "us" and re.search(r"Gemini|제미나이", title, re.I)
            and re.search(r"코드|\bcode\b", title, re.I)
            and re.search(r"유출|탈취|해킹|breach|stole|stolen|leak|hack", title, re.I)):
        return "us_gemini_code_breach"
    if region == "us" and (priority := us_priority_topic(title)):
        if priority == US_TRADE_RESTRICTION_TOPIC and re.search(
                r"자동차|중국차|중국車|커넥티드\s*차량|\b(?:cars?|vehicles?|autos?)\b", title, re.I):
            return "us_trade_restriction:connected_vehicles"
        if priority == US_RETAIL_TOPIC:
            return "us_monthly_retail_sales"
        if priority == US_PPI_TOPIC:
            return "us_producer_prices"
        if priority == US_FUNDING_TOPIC:
            return "us_federal_funding"
        if priority == "미국 월간 고용":
            return "us_monthly_payrolls"
        if priority == "AI 기업 매출·전망" and (name := re.search(r"open\s*ai|오픈\s*ai|anthropic|앤트로픽", title, re.I)):
            return "ai_revenue:anthropic" if name[0].casefold() in {"anthropic", "앤트로픽"} else "ai_revenue:openai"
        if priority == "미국 공시·내부통제" and re.search(r"nvidia|엔비디아", title, re.I):
            return "filing_delay:nvidia"
    topic = news_topic(title)
    if topic == CAPITAL_COMMITMENT_TOPIC:
        issuer, separator, _ = title.partition(",")
        return f"capital_commitment:{issuer.strip().casefold()}" if separator and len(issuer) <= 32 else None
    if region == "kr":
        focus = article.get("article_body") or article.get("text", "")
        priority = kr_priority_topic(title)
        if priority == KR_GREENBOOK_TOPIC:
            return "kr_growth_assessment"
        if priority == KR_EMPLOYMENT_TOPIC:
            return "kr_monthly_employment"
        if priority == KR_IMPORT_EXPORT_PRICES_TOPIC:
            return "kr_import_export_prices"
        if priority == "한국 성장률 전망" and (publisher := re.search(r"OECD|IMF|한국은행|KDI", title, re.I)):
            return f"kr_growth_outlook:{publisher[0].casefold()}"
        if priority == "한국 통상 정책" and "메르코수르" in title:
            return "kr_trade:mercosur"
        if priority == "금융 제재 면책":
            return "kr_financial_exemption"
        if priority == "미국 월간 고용":
            return "us_monthly_payrolls"
        if priority == "미국 반도체 후속 동향":
            return "us_chip_follow_up"
        if rail_plan := RAIL_NETWORK_PLAN.search(title + "\n" + focus[:600]):
            return f"kr_rail_network_plan:{rail_plan[1]}"
        if RETIREMENT_AGE.search(title) and re.search(r"당정|\b與|민주당|여당|정년연장특위|민병덕", title + "\n" + focus[:320]):
            return "kr_retirement_age_ruling_party"
        if korean_market_interruption(title + "\n" + focus[:600]):
            return "kr_market_interruption"
        if CLINICAL_APPROVAL.search(title) and (drug := DRUG_CODE.search(title)):
            return f"kr_clinical_approval:{drug[1]}{drug[2]}"
        if not topic and "펀드" in title and news_topic(focus[:600]) == "정책금융":
            return "정책금융"
        if BROKER_INDUSTRY_RESULTS.search(title + "\n" + focus[:350]):
            return "kr_broker_industry_results"
    if region == "kr" and topic == "수출입 지표":
        return "kr_monthly_trade"
    if topic == "기업 실적":
        if re.search(r"marvell|마벨", title, re.I):
            return "earnings:marvell"
        if re.search(r"nvidia|엔비디아", title, re.I):
            return "earnings:nvidia"
        for issuer in ("Salesforce", "Snowflake", "Zscaler"):
            if re.search(rf"\b{issuer}\b", title, re.I):
                return f"earnings:{issuer.casefold()}"
        if issuer := article.get("issuer"):
            return f"earnings:{issuer.casefold()}"
        return None
    if topic == "기업 인수·합병":
        if "다올투자증권" in title and re.search(r"유진(?:투자)?증권|유진그룹", title):
            return "acquisition:001200:030210"
        return None
    if topic == "고용·경기 지표":
        return "jolts" if re.search(r"jolts|job openings|구인 건수", title, re.I) else "ism_manufacturing"
    if topic == "미 의회·규제":
        return None
    if topic == "데이터센터 공급 계약":
        for issuer in ("오텍", "가온전선", "효성중공업", "LS ELECTRIC", "CoreWeave", "Vertiv"):
            if issuer.casefold() in title.casefold():
                return f"data_center_contract:{issuer}"
        return None
    return topic


def mark_hearing_coverage(news: dict, events: list[dict], cutoff: datetime) -> None:
    """Keep scheduled Senate hearings separate from prior House testimony."""
    pending = []
    start = datetime.fromisoformat(news["window_start"])
    for event in events:
        scheduled = datetime.fromisoformat(event["scheduled_at"])
        known = datetime.fromisoformat(event["known_by"])
        if not start < scheduled <= cutoff + timedelta(days=2) or known > cutoff:
            continue
        result_found = False
        for article in news["articles"]:
            title = article["title"]
            if (not (HEARING.search(title) or CHIP_DIVERSION.search(title))
                    or not any(name.casefold() in title.casefold() for name in event["subject"])):
                continue
            body = article.get("article_body")
            lead = (body or "")[:750]
            if HOUSE_HEARING.search(title) or (
                    not SENATE_HEARING.search(title) and HOUSE_HEARING.search(lead)):
                article["event_key"] = f"{event['id']}:house"
                if event.get("house_background"):
                    article["hearing_title"] = event["house_background"]
                continue
            if not SENATE_HEARING.search(title) and not SENATE_HEARING.search(lead):
                continue
            published = datetime.fromisoformat(article.get("article_published_at") or article["published_at"])
            result = (scheduled <= published <= cutoff and not HEARING_PREVIEW.search(title)
                      and any(SENATE_HEARING.search(sentence) and HEARING_RESULT.search(sentence)
                              and not HEARING_PREVIEW.search(sentence)
                              for sentence in re.split(r"(?<=[.!?。])\s+|\n", body or "")))
            if result:
                article.update(hearing_status="result", event_key=event["id"])
                result_found = True
            elif published < scheduled or body or HEARING_PREVIEW.search(title):
                article["hearing_status"] = "preview"
        if not result_found:
            pending.append({**event, "status": "예정" if cutoff < scheduled else "결과 원문 미확인"})
    news["pending_hearings"] = pending


TOPICS = {
    "수출통제·입법": ("수출통제", "우회수출", "준법감시인", "국방수권법", "chip security act",
                    "match act", "export control", "chief compliance officer", "ndaa", "tightens chip controls"),
    "실적·주가 반응": ("시간외", "장 마감 후", "after-hours", "extended trading",
                      "upbeat earnings", "earnings beat", "earnings miss"),
    "AI 투자·신용 위험": ("신용위험", "잉여현금흐름", "rising credit risk", "ai spending",
                        "free cash flow"),
    "미국 국채 시황": ("미국 국채금리", "미국채", "뉴욕채권", "u.s. treasury yields", "treasury yields above",
                     "10-year treasury yield", "ten-year treasury yield"),
    "국제유가 마감": ("국제유가", "유가 마감", "oil settles", "wti futures", "crude settles",
                     "crude oil closes", "u.s. crude oil"),
    "중앙은행·물가·고용": ("금리", "한국은행", "연준", "물가", "고용", "inflation", "cpi", "fed ", "payroll", "jobs", "gdp"),
    "정책·관세": ("관세", "세제", "규제", "정책", "tariff", "trade deal", "regulation"),
    "주요 기업 실적·AI": ("실적", "가이던스", "엔비디아", "삼성전자", "하이닉스", "earnings", "nvidia", "guidance", "artificial intelligence"),
    "반도체": ("반도체", "하이닉스", "삼성전자", "엔비디아", "semiconductor", "nvidia", "hbm"),
    "바이오": ("바이오", "제약", "임상", "신약", "biotech", "pharma", "clinical trial"),
    "로봇": ("로봇", "로보", "휴머노이드", "robot", "humanoid"),
    "화장품": ("화장품", "뷰티", "코스맥스", "실리콘투", "cosmetic", "beauty"),
    "이차전지": ("배터리", "이차전지", "2차전지", "에코프로", "battery", "ess"),
    "지정학·원자재": ("전쟁", "중동", "우크라", "원유", "유가", "금값", "oil", "gold", "war ", "geopolit"),
    "금융 불안": ("부도", "신용", "유동성", "파산", "credit", "liquidity", "bankruptcy", "default"),
}


def scan_issues(news: dict, market: dict) -> dict:
    groups = {}
    for topic, words in TOPICS.items():
        def matches_word(title, word):
            # ESS must not match businESS, prESS or assESSment.
            if word.strip().isascii() and len(word.strip()) <= 3:
                return re.search(r"(?<![a-z])" + re.escape(word.strip()) + r"(?![a-z])", title)
            return word in title
        matches = [x for x in news["articles"] if any(matches_word(x["title"].casefold(), w) for w in words)]
        matches.sort(key=lambda x: x["published_at"], reverse=True)
        groups[topic] = [{k: x[k] for k in ("title", "url", "publisher", "published_at")} for x in matches[:2]]
    lead = {}
    for article in news["articles"]:
        topic = news_topic(article["title"])
        if topic is None or (news.get("region") == "us" and topic in KOREAN_POLICY_TOPICS):
            continue
        rank = (news_detail(article["title"]), article["published_at"])
        if topic not in lead or rank > lead[topic][0]:
            lead[topic] = (rank, article)
    for label, (_, article) in lead.items():
        groups[label] = [{key: article[key] for key in ("title", "url", "publisher", "published_at")}]
    alerts = []
    for x in market.get("series", []):
        if x.get("status") != "ok" or x.get("change_pct") is None:
            continue
        threshold = 1 if x.get("symbol") == "KRW=X" else 2
        if abs(x["change_pct"]) >= threshold:
            alerts.append({"name": x["name"], "change_pct": x["change_pct"], "threshold_pct": threshold,
                           "date": x.get("date"), "url": x["url"]})
    return {"topics": groups, "market_alerts": alerts, "method": "headline_keyword_scan_not_causal_analysis"}
