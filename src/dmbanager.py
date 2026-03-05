import psycopg2


class DBManager:
    """Класс для работы с БД PostgreSQL"""

    def __init__(self, dbname, params):
        """Инициализация атрибутов"""

        self.conn = psycopg2.connect(dbname=dbname, **params)
        self.cur = self.conn.cursor()

    def get_companies_and_vacancies_count(self):
        """получает список всех компаний и количество вакансий у каждой компании."""

        self.cur.execute("""
            SELECT e.name, COUNT(v.vacancy_id)
            FROM employers e
            LEFT JOIN vacancies v USING(employer_id)
            GROUP BY e.name
        """)
        return self.cur.fetchall()

    def get_all_vacancies(self):
        """получает список всех вакансий с указанием названия компании, названия вакансии, зарплаты, ссылки на вакансию"""

        self.cur.execute("""
            SELECT e.name, v.title, v.salary_from, v.salary_to, v.url, v.area
            FROM vacancies v
            JOIN employers e USING(employer_id)
        """)
        return self.cur.fetchall()

    def get_avg_salary(self):
        """получает среднюю зарплату по вакансиям."""

        self.cur.execute("""
            SELECT AVG(COALESCE(salary_from, salary_to, 
                   (salary_from + salary_to)/2))
            FROM vacancies
        """)
        return self.cur.fetchone()[0]

    def get_vacancies_with_higher_salary(self):
        """получает список всех вакансий, у которых зарплата выше средней по всем вакансиям."""

        avg = self.get_avg_salary()
        self.cur.execute("""
            SELECT e.name, v.title, v.salary_from, v.salary_to, v.url, v.area
            FROM vacancies v
            JOIN employers e USING(employer_id)
            WHERE COALESCE(salary_from, salary_to, 
                  (salary_from + salary_to)/2) > %s
        """, (avg,))
        return self.cur.fetchall()

    def get_vacancies_with_keyword(self, keyword):
        """получает список всех вакансий, в названии которых содержатся переданные в метод слова, например python."""

        self.cur.execute("""
            SELECT e.name, v.title, v.salary_from, v.salary_to, v.url, v.area
            FROM vacancies v
            JOIN employers e USING(employer_id)
            WHERE v.title LIKE %s
        """, (f'%{keyword}%',))
        return self.cur.fetchall()

    def close(self):
        """Закрывает соединение с БД"""
        self.cur.close()
        self.conn.close()
