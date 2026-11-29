"""Topic discovery over headlines, not a claim of causal analysis or completeness."""
import re

TOPICS = {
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
    alerts = []
    for x in market.get("series", []):
        if x.get("status") != "ok" or x.get("change_pct") is None:
            continue
        threshold = 1 if x.get("symbol") == "KRW=X" else 2
        if abs(x["change_pct"]) >= threshold:
            alerts.append({"name": x["name"], "change_pct": x["change_pct"], "threshold_pct": threshold,
                           "date": x.get("date"), "url": x["url"]})
    return {"topics": groups, "market_alerts": alerts, "method": "headline_keyword_scan_not_causal_analysis"}
