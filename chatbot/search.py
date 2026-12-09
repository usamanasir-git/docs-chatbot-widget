"""BM25 keyword search over chunks. No embeddings, no vector database."""

import json
import math
import re
from collections import Counter
from pathlib import Path

from .ingest import Chunk

STOP = set("""a an and are as at be but by can do does for from get got have how i if in into is it its me my
no not of on or our so that the their them then there these they this to was we what when where which who
why will with you your yours please help need want""".split())


def tokens(text: str) -> list[str]:
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if len(w) < 2 or w in STOP:
            continue
        if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return out


class Index:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75):
        self.chunks, self.k1, self.b = chunks, k1, b
        # Titles count twice: a heading is a strong signal of what a section is about.
        self.docs = [Counter(tokens(f"{c.title} {c.title} {c.text}")) for c in chunks]
        self.lens = [sum(d.values()) for d in self.docs]
        self.avg = (sum(self.lens) / len(self.lens)) if self.lens else 0.0
        df: Counter = Counter()
        for d in self.docs:
            df.update(d.keys())
        n = len(chunks)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search(self, query: str, k: int = 5) -> list[tuple[Chunk, float]]:
        q = set(tokens(query))
        scored = []
        for i, d in enumerate(self.docs):
            s = 0.0
            for t in q:
                tf = d.get(t)
                if tf:
                    norm = tf + self.k1 * (1 - self.b + self.b * self.lens[i] / (self.avg or 1))
                    s += self.idf[t] * tf * (self.k1 + 1) / norm
            if s > 0:
                scored.append((self.chunks[i], s))
        scored.sort(key=lambda x: -x[1])
        return scored[:k]

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps([c.to_dict() for c in self.chunks], ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "Index":
        return cls([Chunk(**c) for c in json.loads(Path(path).read_text(encoding="utf-8"))])
