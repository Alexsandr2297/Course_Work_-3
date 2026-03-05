from config import config
from dmbanager import DBManager
from bd import create_database
from utils import fill_database


def print_vacancies(vacancies, title):
    """Красивый вывод вакансий с форматированием зарплаты"""
    if not vacancies:
        print(f"  {title}: ничего не найдено")
        return

    print(f"\n{title}:")
    for i, vac_data in enumerate(vacancies[:100], 1):
        # распаковка
        if len(vac_data) == 6:
            company, title, sal_from, sal_to, url, area = vac_data
        else:
            company, title, sal_from, sal_to, url = vac_data
            area = "Не указан"

        # Форматируем зарплату
        if sal_from and sal_to:
            salary = f"{sal_from} - {sal_to} руб."
        elif sal_from:
            salary = f"от {sal_from} руб."
        elif sal_to:
            salary = f"до {sal_to} руб."
        else:
            salary = "не указана"  # "не указана" для пользователя

        print(f"{i}.      {company} — {title}")
        print(f"Зарплата: {salary}")
        print(f"Ссылка:   {url}")
        print(f"Город     {area}\n")


def main():
    """Главная функция с пользовательским интерфейсом"""

    # Создаем базу данных
    params = config()
    create_database("CoursWork3", params)

    # Заполняем данными
    fill_database()

    # Создаем менеджер для работы с БД
    db = DBManager("CoursWork3", params)

    # Интерфейс пользователя
    while True:
        print("\n" + "=" * 50)
        print("ДОБРО ПОЖАЛОВАТЬ В БАЗУ ВАКАНСИЙ HH.RU")
        print("=" * 50)
        print("1. Показать все компании и количество вакансий")
        print("2. Показать все вакансии")
        print("3. Показать среднюю зарплату")
        print("4. Показать вакансии с зарплатой выше средней")
        print("5. Поиск вакансий по ключевому слову")
        print("0. Выход")
        print("-" * 50)

        choice = input("Выберите действие (0-5): ").strip()

        if choice == "1":
            print("\n КОМПАНИИ И КОЛИЧЕСТВО ВАКАНСИЙ:")
            companies = db.get_companies_and_vacancies_count()
            for company, count in companies:
                print(f"  • {company}: {count} вакансий")

        elif choice == "2":
            vacancies = db.get_all_vacancies()
            print_vacancies(vacancies, "ВСЕ ВАКАНСИИ")

        elif choice == "3":
            avg = db.get_avg_salary()
            if avg:
                print(f"\n Средняя зарплата: {avg:.0f} руб.")
            else:
                print("\n Нет данных о зарплатах")

        elif choice == "4":
            vacancies = db.get_vacancies_with_higher_salary()
            print_vacancies(vacancies, "ВАКАНСИИ С ЗАРПЛАТОЙ ВЫШЕ СРЕДНЕЙ")

        elif choice == "5":
            keyword = input("\nВведите ключевое слово для поиска (например, python): ").strip()
            if keyword:
                vacancies = db.get_vacancies_with_keyword(keyword)
                print_vacancies(vacancies, f"ВАКАНСИИ С '{keyword}'")

        elif choice == "0":
            print("\n До свидания!")
            break

        else:
            print("\n Неверный выбор. Попробуйте снова.")

        input("\nНажмите Enter, чтобы продолжить...")

    db.close()


if __name__ == "__main__":
    main()
