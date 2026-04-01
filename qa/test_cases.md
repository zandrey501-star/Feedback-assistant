# Ручные тест-кейсы

После правок в `prompt/` или `knowledge/feedback_kb.csv` прогоните демо:

```bash
python3 demo/process_feedback.py --batch demo/sample_inputs.txt
```

## Кейсы

1) **Жалоба на доставку** → tone=negative, type=complaint, topic=delivery, ответ с извинением и шагами.  
2) **Благодарность** → tone=positive, type=thanks, topic=support/delivery, ответ с благодарностью.  
3) **Предложение** → type=suggestion, ответ «передадим команде», уточнение деталей.  
4) **Сайт/оплата** → topic=site, запрос уточнения шага/устройства.  
5) **Брак/качество** → topic=quality, без обещаний компенсации, эскалация по правилу.  

