# Как обновлять ассистента

## 1) Промпт и сценарии (Google Docs → репозиторий)
- «Источник правды»: Google Docs
- При изменениях обновляйте Markdown-копии в `prompt/`
- После правок обновите `prompt/instructions_for_paste.md` (склейка для Playground)

## 2) База знаний (Google Sheets → CSV)
- «Источник правды»: Google Sheets
- Экспорт: CSV (UTF-8)
- Файл в репозитории: `knowledge/feedback_kb.csv`

## 3) Проверка
- Прогоните `qa/test_cases.md` (ручные кейсы)
- Если используете демо-скрипт: `python demo/process_feedback.py --batch demo/sample_inputs.txt`

## 4) Публикация
Публикация в рамках ТЗ — через OpenAI Playground: обновите инструкции/промпт и загрузите актуальные материалы.

