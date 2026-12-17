# Дополнительное практическое задание № 1 (Кейс 1). Верификация ИИ-сгенерированной сортировки

Вариант 17, seed 47. [Задание курса](https://github.com/mel0d1an/data-structures-and-algorithms/blob/70c450af10b6d74026c4a03bb45c19c5325a93fe/Cases/kim-01-ai-verification-sort.md) · [Код](dz01_verification.py) · [Протокол](report/dz01_run.log)

Цель работы — проверить, выполняет ли предложенная функция quicksort условия своей документации. Сохранение числа повторов и время работы проверяются раздельно, поскольку потеря элементов может искусственно ускорить сортировку.

[Отчёт на GitHub](report/README.md) · [Word](report/Отчет_ДЗ1_Кейс1_СИАОД_Сайманов_БВТ2505.docx) · [PDF](report/Отчет_ДЗ1_Кейс1_СИАОД_Сайманов_БВТ2505.pdf)

## Запуск из корня репозитория

```bash
python -m pip install -r requirements.txt
python -X utf8 Case1/dz01_verification.py --variant 17 --out runs/Case1
```

Команда сохраняет новые графики отдельно от материалов в report. Для повторного запуска всех работ с записью протоколов выполните `python run_all.py`.
