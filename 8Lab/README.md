# Лабораторная работа № 8. Хеш-таблица с отдельным цепочечным хешированием

Вариант 17, seed 47. [Задание курса](https://github.com/mel0d1an/data-structures-and-algorithms/blob/70c450af10b6d74026c4a03bb45c19c5325a93fe/M4-search-and-hashing/kim-08-hash-table.md) · [Код](lab08-hash-table-starter.py) · [Протокол](report/lab08_run.log)

Цель работы — реализовать хеш-таблицу для строковых ключей и определить, как распределение ключей и коэффициент загрузки влияют на время поиска, обновления и вставки.

[Отчёт на GitHub](report/README.md) · [Word](report/Отчет_ЛР8_СИАОД_Сайманов_БВТ2505.docx) · [PDF](report/Отчет_ЛР8_СИАОД_Сайманов_БВТ2505.pdf)

## Запуск из корня репозитория

```bash
python -m pip install -r requirements.txt
python scripts/generate_data.py --variant 17 --only pairs
python -X utf8 8Lab/lab08-hash-table-starter.py --variant 17 --pairs data/generated/pairs_keys.txt --out runs/8Lab
```

Команда сохраняет новые графики отдельно от материалов в report. Для повторного запуска всех работ с записью протоколов выполните `python run_all.py`.
