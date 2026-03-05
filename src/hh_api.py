from abc import ABC, abstractmethod

import requests

class HH(ABC):
    """абстрактный класс для подключения с API"""

    @abstractmethod
    def get_vacancies(self, text: str, per_page: int):
        """получение вакансий"""

        pass

class HeadHunterAPI(HH):
    """Класс для работы с API (HH.ru)"""

    def __init__(self):
        """Кокнструктор для API"""

        self.__url = 'https://api.hh.ru/vacancies'

    def get_connect(self, text: str, per_page: int):
        """Получем запрос на подключение API"""

        params = {"text": text, "per_page": per_page}
        connect = requests.get(self.__url, params=params)
        return connect

    def get_vacancies(self, text: str, per_page: int = 20):
        response = self.get_connect(text, per_page)
        vacancies = response.json()["items"]

        vacancies_filter = []
        for vacancy in vacancies:
            # Получаем зарплату
            salary = vacancy.get("salary")
            salary_from = None
            salary_to = None

            if salary:
                salary_from = salary.get("from")
                salary_to = salary.get("to")

            vacancies_filter.append({
                "id": vacancy.get("id"),
                "name": vacancy.get("name", ""),
                "url": vacancy.get("alternate_url") or vacancy.get("url", ""),
                "employer": vacancy.get("employer", {}).get("name", ""),
                "salary_from": salary_from,  #
                "salary_to": salary_to,
                "area": vacancy.get("area", {}).get("name", "")
            })
        return vacancies_filter

# hh = HeadHunterAPI()
# print(hh.get_vacancies("python"))


# hh = HeadHunterAPI()
# print(hh.get_vacancies("python"))
