# Схема CSV базы знаний (`feedback_kb.csv`)

Файл: `knowledge/feedback_kb.csv`

## Колонки

- `id`: стабильный ID строки (например `KB-DEL-NEG-001`)
- `tone`: `negative|neutral|positive`
- `type`: `complaint|thanks|suggestion`
- `topic`: тема (например `delivery|quality|support|price|assortment|site|other`)
- `patterns`: ключевые слова/фразы через `;` (для простого матчинга)
- `response_template`: заготовка ответа (можно с плейсхолдерами)
- `handoff_rule`: правило эскалации (когда передавать человеку)
- `notes`: примечания (внутренние)

## Правила заполнения

- `patterns` делайте короткими (1–3 слова) и разделяйте `;`
- `response_template` — вежливый, корректный, без обещаний «точно вернём деньги» и т.п.
- В учебном проекте — только вымышленные данные

