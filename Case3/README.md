# Дополнительное практическое задание № 3 (Кейс 3). Обнаружение аномалий в журналах событий ОС

Вариант 17, seed 47. [Задание курса](https://github.com/mel0d1an/data-structures-and-algorithms/blob/70c450af10b6d74026c4a03bb45c19c5325a93fe/Cases/kim-03-astra-log-anomalies.md) · [Код](dz03-log-anomalies-starter.py) · [Протокол](report/dz03_run.log)

Цель работы — найти всплески событий и заданные сигнатуры в журнале ОС, измерить стоимость каждого этапа и сравнить отмеченные строки с разметкой генератора.

[Отчёт на GitHub](report/README.md) · [Word](report/Отчет_ДЗ3_Кейс3_СИАОД_Сайманов_БВТ2505.docx) · [PDF](report/Отчет_ДЗ3_Кейс3_СИАОД_Сайманов_БВТ2505.pdf)

## Запуск из корня репозитория

```bash
python -m pip install -r requirements.txt
python scripts/generate_data.py --variant 17 --only logs
python -X utf8 Case3/dz03-log-anomalies-starter.py --variant 17 --log data/generated/logs_events.csv --answers data/generated/logs_answers.json --out runs/Case3
```

Команда сохраняет новые графики отдельно от материалов в report. Для повторного запуска всех работ с записью протоколов выполните `python run_all.py`.
