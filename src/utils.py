import psycopg2

from config import config
from hh_api import HeadHunterAPI


def fill_database():
    """Заполняет базу данных вакансиями из hh.ru с обработкой ошибок"""
    print("Заполнение базы данных")

    params = config()
    hh_api = HeadHunterAPI()

    # Подключение к БД
    conn = psycopg2.connect(dbname="CoursWork3", **params)
    cur = conn.cursor()

    companies = [
        (67611, "Тензор"),  # Бизнес
        (78638, "2ГИС"),  # карты
        (949812, "Positive Technologies"),  # кибербезопасность
        (116702, "Okko"),  # онлайн-кинотеатр
        (1092247, "ЦИАН"),  # недвижимость
        (2180, "1С"),  # софт
        (1057, "Лаборатория Касперского"),  # антивирусы
        (40339, "JetBrains"),  # инструменты для разработки
        (1740, "Авито"),  # классифайд
        (15478, "VK"),  # соцсети
    ]

    for emp_id, emp_name in companies:
        print(f"  Обрабатываю {emp_name}")

        # Добавляем компанию со ВСЕМИ полями
        cur.execute("""
            INSERT INTO employers (employer_id, name, url, salary, area) 
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (employer_id) DO NOTHING
        """, (
            emp_id,
            emp_name,
            f"https://hh.ru/employer/{emp_id}",  # URL компании
            'Информация в вакансиях',  # Salary (заглушка)
            'Россия'  # Area (заглушка)
        ))

        # Получаем вакансии (без повторных попыток)
        try:
            vacancies = hh_api.get_vacancies(emp_name, per_page=10)
        except Exception as e:
            print(f"Ошибка при получении вакансий для {emp_name}: {e}")
            continue  # Переходим к следующей компании

        for vac in vacancies:
            if not vac.get('id'):  # Пропускаем вакансии без ID
                continue

            cur.execute("""
                INSERT INTO vacancies (vacancy_id, employer_id, title, salary_from, salary_to, url, area) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (vacancy_id) DO NOTHING
            """, (
                vac.get('id'),
                emp_id,
                vac.get('name', 'Без названия'),
                vac.get('salary_from'),
                vac.get('salary_to'),
                vac.get('url', ''),
                vac.get('area', 'Не указан')
            ))

    conn.commit()
    cur.close()
    conn.close()
    print(" База данных заполнена!\n")
