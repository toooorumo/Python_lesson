"""AIに渡す前の下ごしらえ（すべてローカルで実行、外部送信なし）。

1. sanitize_posts : 個人を特定しうる情報（@ID・URL・メール・電話番号）を伏せ字にする
2. count_mentions : 売りごとのキーワード言及数を数える（沈黙検知の土台）
"""

import re
import unicodedata

from .schemas import SellingPoint

# 伏せ字にするパターン（上から順に適用）
_MASK_RULES: list[tuple[re.Pattern, str]] = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[EMAIL]"),
    (re.compile(r"https?://\S+"), "[URL]"),
    (re.compile(r"@[A-Za-z0-9_]{1,30}"), "[USER]"),
    (re.compile(r"0\d{1,4}-?\d{1,4}-?\d{3,4}"), "[TEL]"),
]

MAX_POST_CHARS = 500  # 1投稿あたりの上限（長文コピペ対策）
MAX_POSTS = 1000  # 1回の分析で扱う上限


def normalize(text: str) -> str:
    """全角/半角・大文字/小文字のゆれを吸収する（例：ＧＡＣＨＡ → gacha）。"""
    return unicodedata.normalize("NFKC", text).lower()


def sanitize_posts(posts: list[str]) -> tuple[list[str], int]:
    """投稿をクリーニングして (きれいな投稿リスト, 伏せ字にした件数) を返す。

    ・空行を除く
    ・個人情報らしき文字列を伏せ字に
    ・完全な重複（RT・コピペ）を除く
    """
    cleaned: list[str] = []
    seen: set[str] = set()
    masked_count = 0

    for raw in posts:
        text = raw.strip()
        if not text:
            continue
        for pattern, replacement in _MASK_RULES:
            text, n = pattern.subn(replacement, text)
            masked_count += n
        text = text[:MAX_POST_CHARS]

        key = normalize(text)
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(text)

        if len(cleaned) >= MAX_POSTS:
            break

    return cleaned, masked_count


def count_mentions(posts: list[str], selling_points: list[SellingPoint]) -> dict[str, int]:
    """売りごとに「何件の投稿で言及されたか」を数える。

    AIに数えさせると数え間違い（幻覚）が起きるので、数はPythonで確定させる。
    キーワード未登録の売りは、売りの名前そのものをキーワードにする。
    """
    normalized_posts = [normalize(p) for p in posts]
    counts: dict[str, int] = {}

    for sp in selling_points:
        keywords = [normalize(k) for k in (sp.keywords or [sp.name]) if k.strip()]
        counts[sp.name] = sum(
            1 for post in normalized_posts if any(k in post for k in keywords)
        )

    return counts
