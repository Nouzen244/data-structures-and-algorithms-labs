# Дополнительное практическое задание № 4 (Кейс 4). Семантический подбор резюме и вакансий по векторным представлениям

Вариант 17, seed 47. [Задание курса](https://github.com/mel0d1an/data-structures-and-algorithms/blob/70c450af10b6d74026c4a03bb45c19c5325a93fe/Cases/kim-04-hh-semantic-matching.md) · [Код](dz04-semantic-matching-starter.py) · [Протокол](report/dz04_run.log)

Цель работы — найти десять ближайших вакансий для каждого резюме и определить, сколько точных совпадений теряется при ускорении поиска случайными гиперплоскостями.

[Отчёт на GitHub](report/README.md) · [Word](report/Отчет_ДЗ4_Кейс4_СИАОД_Сайманов_БВТ2505.docx) · [PDF](report/Отчет_ДЗ4_Кейс4_СИАОД_Сайманов_БВТ2505.pdf)

## Запуск из корня репозитория

```bash
python -m pip install -r requirements.txt
python scripts/generate_data.py --variant 17 --only embeddings
python -X utf8 Case4/dz04-semantic-matching-starter.py --variant 17 --out runs/Case4
```

Команда сохраняет новые графики отдельно от материалов в report. Для повторного запуска всех работ с записью протоколов выполните `python run_all.py`.
