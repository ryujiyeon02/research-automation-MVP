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


def normalize(text: str) -> str:
    return re.sub(r"[^\w]", "", EDITION_MARK.sub("", unicodedata.normalize("NFKC", text).casefold()))


def trigrams(text: str) -> set[str]:
    return {text[i:i + 3] for i in range(len(text) - 2)}


def quality(article: dict) -> tuple:
    """Prefer primary sources, an informative RSS lead, and the latest available version."""
    title = article["title"]
    snippet = article.get("text", "").partition("\n")[2]
    additional_text = set(re.findall(r"\w+", snippet.casefold())) - set(re.findall(r"\w+", title.casefold()))
    return (article.get("source_kind") in {"official", "issuer"}, bool(article.get("article_body")),
            min(30, len(additional_text)), min(180, len(snippet)), article["published_at"])


def compatible(left: str, right: str) -> bool:
    left_numbers = set(re.findall(r"\d+(?:\.\d+)?%?", EDITION_MARK.sub("", left)))
    right_numbers = set(re.findall(r"\d+(?:\.\d+)?%?", EDITION_MARK.sub("", right)))
    if left_numbers and right_numbers and left_numbers != right_numbers:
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
        matches = Counter(number for gram in grams for number in index[gram])
        representative = None
        for number, shared in matches.most_common():
            existing, other_title, other_grams = representatives[number]
            similarity = shared / len(grams | other_grams)
            if similarity < 0.55 or not compatible(article["title"], existing["title"]):
                continue
            if SequenceMatcher(None, title, other_title).ratio() >= 0.79:
                representative = existing
                break
        if representative is None:
            number = len(representatives)
            representatives.append((article, title, grams))
            for gram in grams:
                index[gram].append(number)
        else:
            groups[representative["id"]].append(article)
    selected = sorted((article for article, _, _ in representatives),
                      key=lambda article: min(positions[item["id"]] for item in
                                              [article, *groups.get(article["id"], [])]))
    return selected, dict(groups)
