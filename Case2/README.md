# Дополнительное практическое задание № 2 (Кейс 2). Высота бинарного дерева поиска и деградация операций

Вариант 17, seed 47. [Задание курса](https://github.com/mel0d1an/data-structures-and-algorithms/blob/70c450af10b6d74026c4a03bb45c19c5325a93fe/Cases/kim-02-bst-height-experiment.md) · [Код](dz02_bst_height.py) · [Протокол](report/dz02_run.log)

Цель работы — измерить, как порядок вставки одних и тех же ключей меняет форму бинарного дерева поиска (BST) и время поиска. Основные показатели — высота дерева h и средняя глубина узла d.

[Отчёт на GitHub](report/README.md) · [Word](report/Отчет_ДЗ2_Кейс2_СИАОД_Сайманов_БВТ2505.docx) · [PDF](report/Отчет_ДЗ2_Кейс2_СИАОД_Сайманов_БВТ2505.pdf)

## Запуск из корня репозитория

```bash
python -m pip install -r requirements.txt
python -X utf8 Case2/dz02_bst_height.py --variant 17 --out runs/Case2
```

Команда сохраняет новые графики отдельно от материалов в report. Для повторного запуска всех работ с записью протоколов выполните `python run_all.py`.
