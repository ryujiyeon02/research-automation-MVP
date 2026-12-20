"""Group high-confidence headline duplicates without filtering by financial topic."""
from __future__ import annotations

import re
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher


EDITION_MARK = re.compile(r"\[(?:종합\d*보?|속보|단독|상보|특징주|포토|영상|마켓라이브|오후시황|오전시황)\]|"
                          r"\((?:종합\d*보?|속보|상보|\d+보|\d+차종합)\)")
OPPOSITES = (("상승", "하락"), ("인상", "인하"), ("인상", "동결"), ("인하", "동결"), ("증가", "감소"), ("흑자", "적자"),
             ("승인", "거부"), ("추진", "철회"), ("순매수", "순매도"), ("raise", "cut"), ("rise", "fall"))


def number_text(text: str) -> str:
    text = re.sub(r"(?<=\d),(?=\d{3}(?:\D|$))", "", text)
    return re.sub(r"(\d+)천(\d{1,3})(?=\D|$)",
                  lambda match: str(int(match[1]) * 1000 + int(match[2])), text)


def numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+(?:\.\d+)?%?", number_text(EDITION_MARK.sub("", text))))


def normalize(text: str) -> str:
    return re.sub(r"[^\w]", "", number_text(EDITION_MARK.sub("", unicodedata.normalize("NFKC", text).casefold())))


def clean_rss_excerpt(article: dict) -> str:
    snippet = article.get("text", "").partition("\n")[2]
    # Publisher bylines contain no event details and consume the short model input budget.
    return re.sub(r"^\s*\([^)]{1,50}\)\s*[^=]{0,35}(?:기자|특파원)\s*=\s*", "", snippet).strip()



def trigrams(text: str) -> set[str]:
    return {text[i:i + 3] for i in range(len(text) - 2)}


def quality(article: dict) -> tuple:
    """Prefer primary sources, an informative RSS lead, and the latest available version."""
    title = article["title"]
    snippet = clean_rss_excerpt(article)
    additional_text = set(re.findall(r"\w+", snippet.casefold())) - set(re.findall(r"\w+", title.casefold()))
    return (article.get("source_kind") in {"official", "issuer"}, bool(article.get("article_body")),
            min(6, len(numbers(title + " " + snippet))), min(30, len(additional_text)),
            min(180, len(snippet)), article["published_at"])


def compatible(left: str, right: str, *, shared_lead: bool = False) -> bool:
    left_numbers, right_numbers = numbers(left), numbers(right)
    if left_numbers and right_numbers and left_numbers != right_numbers:
        if not shared_lead or not (left_numbers <= right_numbers or right_numbers <= left_numbers):
            return False
    left, right = left.casefold(), right.casefold()
    negation = r"부인|미확정|무산|철회|취소|(?:안|못)\s*(?:한다|했다|한|할)|\bnot\b|\bdenies\b"
    if bool(re.search(negation, left)) != bool(re.search(negation, right)):
        return False
    return not any((up in left and down in right and down not in left and up not in right)
                   or (down in left and up in right and up not in left and down not in right)
                   for up, down in OPPOSITES)


def group_near_duplicates(articles: list[dict]) -> tuple[list[dict], dict[str, list[dict]]]:
    """One representative per near-identical story; alternatives remain available for retrieval."""
    representatives = []
    groups = defaultdict(list)
    index = defaultdict(list)
    positions = {article["id"]: rank for rank, article in enumerate(articles)}
    for article in sorted(articles, key=quality, reverse=True):
        title = normalize(article["title"])
        grams = trigrams(title)
        lead = normalize(clean_rss_excerpt(article)[:200])
        matches = Counter(number for gram in grams for number in index[gram])
        representative = None
        for number, shared in matches.most_common():
            existing, other_title, other_grams, other_lead = representatives[number]
            similarity = shared / len(grams | other_grams)
            if similarity < 0.35:
                continue
            title_ratio = SequenceMatcher(None, title, other_title).ratio()
            shared_lead = False
            shorter = min(len(lead), len(other_lead))
            if title_ratio >= 0.70 and shorter >= 40:
                matching = SequenceMatcher(None, lead, other_lead).find_longest_match().size
                shared_lead = matching >= 40 and matching / shorter >= 0.85
            if not compatible(article["title"], existing["title"], shared_lead=shared_lead):
                continue
            if shared_lead or (similarity >= 0.55 and title_ratio >= 0.79):
                representative = existing
                break
        if representative is None:
            number = len(representatives)
            representatives.append((article, title, grams, lead))
            for gram in grams:
                index[gram].append(number)
        else:
            groups[representative["id"]].append(article)
    selected = sorted((article for article, _, _, _ in representatives),
                      key=lambda article: min(positions[item["id"]] for item in
                                              [article, *groups.get(article["id"], [])]))
    return selected, dict(groups)
