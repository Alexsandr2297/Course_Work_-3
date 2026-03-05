import psycopg2
from psycopg2 import sql


def create_database(database_name, params):
    conn = psycopg2.connect(dbname='postgres', **params)
    conn.autocommit = True
    cur = conn.cursor()

    try:
        # Закрываем все подключения к базе, если она существует
        cur.execute(sql.SQL("""
            SELECT pg_terminate_backend(pid)
            FROM pg_stat_activity 
            WHERE datname = {} AND pid <> pg_backend_pid();
        """).format(sql.Literal(database_name)))

        # Удаляем базу если существует
        cur.execute(sql.SQL("DROP DATABASE IF EXISTS {}").format(
            sql.Identifier(database_name)
        ))

        # Создаем новую базу
        cur.execute(sql.SQL("CREATE DATABASE {}").format(
            sql.Identifier(database_name)
        ))

        print(f" База данных {database_name} создана успешно")

    except Exception as e:
        print(f" Ошибка при создании БД: {e}")
        raise

    finally:
        cur.close()
        conn.close()

    # 2. Подключаемся к новой базе для создания таблиц
    conn = psycopg2.connect(dbname=database_name, **params)

    try:
        with conn.cursor() as cur:
            # Создаем таблицу employers
            cur.execute("""
                CREATE TABLE IF NOT EXISTS employers (
                    employer_id INTEGER PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    url VARCHAR(255),
                    salary TEXT,
                    area VARCHAR(100)
                )
            """)
            print("Таблица employers создана")

            # Создаем таблицу vacancies
            cur.execute("""
                CREATE TABLE IF NOT EXISTS vacancies (
                    vacancy_id INTEGER PRIMARY KEY,
                    employer_id INTEGER REFERENCES employers(employer_id),
                    title VARCHAR(255) NOT NULL,
                    salary_from INTEGER,
                    salary_to INTEGER,
                    url VARCHAR(255),
                    area VARCHAR(100)
                )
            """)
            print("Таблица vacancies создана")

            conn.commit()

    except Exception as e:
        print(f"Ошибка при создании таблиц: {e}")
        conn.rollback()
        raise

    finally:
        conn.close()
        print("Соединение закрыто")
