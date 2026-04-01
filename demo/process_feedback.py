#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
KB_PATH = ROOT / "knowledge" / "feedback_kb.csv"


@dataclass(frozen=True)
class KBRow:
    """Одна строка базы знаний (CSV) с условиями подбора и шаблоном ответа."""

    id: str
    tone: str
    type: str
    topic: str
    patterns: list[str]
    response_template: str
    handoff_rule: str


def read_kb(path: Path) -> list[KBRow]:
    """Читает `knowledge/feedback_kb.csv` и возвращает список строк базы знаний."""

    rows: list[KBRow] = []
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            patterns = [p.strip().lower() for p in (r.get("patterns") or "").split(";") if p.strip()]
            rows.append(
                KBRow(
                    id=(r.get("id") or "").strip(),
                    tone=(r.get("tone") or "").strip(),
                    type=(r.get("type") or "").strip(),
                    topic=(r.get("topic") or "").strip(),
                    patterns=patterns,
                    response_template=(r.get("response_template") or "").strip(),
                    handoff_rule=(r.get("handoff_rule") or "").strip(),
                )
            )
    return rows


def normalize(text: str) -> str:
    """Нормализует текст для грубых эвристик: lower + схлопывание пробелов."""

    return re.sub(r"\s+", " ", text.strip().lower())


def classify_tone(text: str) -> str:
    """Определяет тональность (negative/neutral/positive) по простым словарным эвристикам."""

    t = normalize(text)
    neg = ["ужас", "плохо", "неприят", "не работает", "задерж", "брак", "слом", "дорого", "ошибка", "игнор", "долго"]
    pos = ["спасибо", "отлично", "вовремя", "быстро помог", "рады", "класс"]
    if any(k in t for k in neg):
        return "negative"
    if any(k in t for k in pos):
        return "positive"
    return "neutral"


def classify_type(text: str) -> str:
    """Определяет тип отзыва: complaint / thanks / suggestion."""

    t = normalize(text)
    if any(k in t for k in ["спасибо", "благодар", "отлично", "супер"]):
        return "thanks"
    if any(k in t for k in ["хотелось бы", "предлагаю", "добавьте", "можно ли", "было бы круто"]):
        return "suggestion"
    return "complaint"


def guess_topic(text: str) -> str:
    """Определяет тему (topic) по ключевым словам (delivery/site/support/quality/price/assortment/other)."""

    t = normalize(text)
    rules = [
        ("delivery", ["достав", "курьер", "привез", "опоздал", "задерж"]),
        ("site", ["сайт", "оплат", "корзин", "ошибка"]),
        ("support", ["поддерж", "чат", "оператор", "не ответ", "игнор"]),
        ("quality", ["брак", "не включ", "слом", "дефект", "качество"]),
        ("price", ["дорого", "цена", "стоимость", "подняли"]),
        ("assortment", ["ассортимент", "добав", "вариант", "выбор"]),
    ]
    for topic, keys in rules:
        if any(k in t for k in keys):
            return topic
    return "other"


def pick_kb_row(kb: list[KBRow], tone: str, type_: str, topic: str, text: str) -> KBRow | None:
    """
    Подбирает наиболее подходящую строку из базы знаний:
    - фильтрует по (tone, type, topic)
    - ранжирует по количеству совпавших patterns
    - если совпадений нет, делает fallback по (type, topic).
    """

    t = normalize(text)
    scored: list[tuple[int, KBRow]] = []
    for row in kb:
        if row.tone and row.tone != tone:
            continue
        if row.type and row.type != type_:
            continue
        if row.topic and row.topic != topic:
            continue
        score = 0
        for p in row.patterns:
            if p and p in t:
                score += 1
        scored.append((score, row))
    scored.sort(key=lambda x: (-x[0], x[1].id))
    if scored and scored[0][0] > 0:
        return scored[0][1]

    # fallback: по type/topic без patterns
    fallback = [r for r in kb if r.type == type_ and r.topic == topic]
    return fallback[0] if fallback else None


def generate_response(row: KBRow | None, tone: str, type_: str, topic: str, text: str) -> str:
    """
    Генерирует текст ответа:
    - если найден шаблон в базе знаний — возвращает его
    - иначе использует общий fallback по типу/тональности.
    """

    if row and row.response_template:
        return row.response_template

    # общий fallback
    if type_ == "thanks":
        return "Спасибо за отзыв! Рады, что вы довольны. Если появятся вопросы — напишите, пожалуйста, мы на связи."
    if type_ == "suggestion":
        return "Спасибо за идею! Передадим предложение команде. Уточните, пожалуйста, что именно вы хотели бы улучшить?"
    if tone == "negative":
        return "Извините за неудобства. Уточните, пожалуйста, детали ситуации — мы разберёмся и предложим решение."
    return "Спасибо за обратную связь! Уточните, пожалуйста, что именно вы имеете в виду — мы поможем."


def summarize(text: str, tone: str, type_: str, topic: str) -> str:
    """Короткая метка для отчётности/аналитики (1 строка)."""

    return f"{topic} — {type_} ({tone})"


def process_one(kb: list[KBRow], text: str) -> dict:
    """Обрабатывает один отзыв: классификация → подбор шаблона → ответ → сводка."""

    tone = classify_tone(text)
    type_ = classify_type(text)
    topic = guess_topic(text)
    row = pick_kb_row(kb, tone, type_, topic, text)
    response = generate_response(row, tone, type_, topic, text)
    out = {
        "input": text,
        "classification": {"tone": tone, "type": type_, "topic": topic},
        "kb_id": row.id if row else None,
        "handoff_rule": row.handoff_rule if row else None,
        "response": response,
        "summary": summarize(text, tone, type_, topic),
    }
    return out


def read_lines(path: Path) -> list[str]:
    """Читает файл построчно, пропуская пустые строки и комментарии (#...)."""

    text = path.read_text(encoding="utf-8")
    out: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        out.append(s)
    return out


def main() -> None:
    """CLI-обёртка: принимает один текст или batch-файл и печатает результаты + агрегаты."""

    parser = argparse.ArgumentParser(description="Демо: обработка отзывов (классификация + ответ + сводка).")
    parser.add_argument("--kb", type=Path, default=KB_PATH, help="Путь к knowledge/feedback_kb.csv")
    parser.add_argument("-q", "--text", help="Один отзыв (строкой).")
    parser.add_argument("--batch", type=Path, help="Файл с отзывами (по одному на строку).")
    parser.add_argument("--json", action="store_true", help="Выводить результат в JSON.")
    args = parser.parse_args()

    if bool(args.text) == bool(args.batch):
        raise SystemExit("Укажите либо --text, либо --batch.")

    kb = read_kb(args.kb)

    items = [args.text] if args.text else read_lines(args.batch)
    results = [process_one(kb, t) for t in items]

    if args.json:
        print(json.dumps({"results": results}, ensure_ascii=False, indent=2))
        return

    # человекочитаемо + агрегаты
    tone_c = Counter(r["classification"]["tone"] for r in results)
    type_c = Counter(r["classification"]["type"] for r in results)
    topic_c = Counter(r["classification"]["topic"] for r in results)

    print("=== SUMMARY ===")
    print("count:", len(results))
    print("tone:", dict(tone_c))
    print("type:", dict(type_c))
    print("topic:", dict(topic_c))
    print()

    print("=== ITEMS ===")
    for i, r in enumerate(results, start=1):
        c = r["classification"]
        print(f"[{i}] tone={c['tone']} type={c['type']} topic={c['topic']} kb={r['kb_id']}")
        print("input:", r["input"])
        print("response:", r["response"])
        print("summary:", r["summary"])
        if r.get("handoff_rule"):
            print("handoff_rule:", r["handoff_rule"])
        print()


if __name__ == "__main__":
    main()

