"""Sparse concept embeddings for Vietnamese lab questions."""

import math
import re

# Fold equivalent expressions into one dimension before computing TF-IDF.
_GROUPS = (
    ("nhom", "doi"),
    ("tinh huong", "dien canh", "kich ban"),
    ("api key", "khoa api", "ma api"),
    ("bao ve", "bi lo", "bao mat"),
    ("lms", "he thong hoc tap"),
    ("ghi am", "thu am", "audio"),
    ("khai bao", "ghi vao bao cao", "ke khai"),
    ("thong tin ca nhan", "du lieu ca nhan"),
    ("han nop", "deadline", "han chot"),
    ("gia han", "keo dai thoi han", "xin them gio"),
    ("video", "clip", "phim"),
    ("thoi luong", "dai may phut", "dai bao lau", "do dai"),
    ("link", "url", "duong dan", "duong lien ket"),
    ("repo", "repository", "kho ma"),
    ("ai tool", "chatgpt", "copilot", "claude", "cong cu ai", "su dung ai"),
    ("knowledge base", "kho kien thuc", "co so tri thuc"),
    ("retrieval", "tim kiem", "truy xuat"),
    ("accuracy", "do chinh xac"),
    ("tuning", "tinh chinh"),
    ("bonus", "diem bonus", "nang cao", "diem cong", "cong diem"),
    (
        "quy mo",
        "bon nguoi",
        "ba nguoi",
        "hai nguoi",
        "may thanh vien",
        "may nguoi",
        "bao nhieu nguoi",
    ),
    ("chia se", "quyen xem", "cap quyen xem"),
)
_CONCEPTS = {phrase: group[0].replace(" ", "_") for group in _GROUPS for phrase in group}
_PATTERN = re.compile(r"\b(?:" + "|".join(sorted(_CONCEPTS, key=len, reverse=True)) + r")\b")


def features(normalized: str, stopwords: frozenset[str]) -> set[str]:
    text = _PATTERN.sub(lambda match: _CONCEPTS[match[0]], normalized)
    return set(text.split()) - stopwords - {"may", "can", "phai", "roi", "nhi"}


class ConceptIndex:
    def __init__(self, documents: list[set[str]]):
        from collections import Counter

        counts = Counter(term for doc in documents for term in doc)
        self.idf = {term: math.log1p(len(documents) / n) for term, n in counts.items()}
        self.unknown = math.log1p(len(documents))
        self.vectors = [self.embed(doc) for doc in documents]

    def embed(self, terms: set[str]) -> dict[str, float]:
        weights = {t: self.idf.get(t, self.unknown) for t in terms}
        norm = math.hypot(*weights.values())
        return {t: w / norm for t, w in weights.items()}

    def similarities(self, terms: set[str]) -> list[float]:
        concepts = terms.intersection(_CONCEPTS.values())
        if not concepts:
            return [0.0] * len(self.vectors)
        query = self.embed(terms)
        return [
            sum(w * doc.get(t, 0) for t, w in query.items())
            if not concepts.isdisjoint(doc)
            else 0.0
            for doc in self.vectors
        ]
