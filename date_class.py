from datetime import datetime, timedelta


class Date:
    """Клас для роботи з датами"""

    def __init__(self, year, month, day):
        """
        Ініціалізація дати

        :param year: рік
        :param month: місяць (1-12)
        :param day: день (1-31)
        """
        self.year = year
        self.month = month
        self.day = day
        self._validate()

    def _validate(self):
        """Перевірка коректності дати"""
        try:
            datetime(self.year, self.month, self.day)
        except ValueError as e:
            raise ValueError(f"Некоректна дата: {self.year}-{self.month}-{self.day}")

    def increase_year(self):
        """Збільшення року на 1"""
        self.year += 1
        self._validate()
        return self

    def decrease_year(self):
        """Зменшення року на 1"""
        if self.year > 1:
            self.year -= 1
            self._validate()
        return self

    def increase_month(self):
        """Збільшення місяця на 1"""
        self.month += 1
        if self.month > 12:
            self.month = 1
            self.year += 1
        self._validate()
        return self

    def decrease_month(self):
        """Зменшення місяця на 1"""
        self.month -= 1
        if self.month < 1:
            self.month = 12
            self.year -= 1
        self._validate()
        return self

    def increase_day(self):
        """Збільшення дня на 1"""
        dt = datetime(self.year, self.month, self.day)
        dt += timedelta(days=1)
        self.year = dt.year
        self.month = dt.month
        self.day = dt.day
        return self

    def decrease_day(self):
        """Зменшення дня на 1"""
        dt = datetime(self.year, self.month, self.day)
        dt -= timedelta(days=1)
        self.year = dt.year
        self.month = dt.month
        self.day = dt.day
        return self

    def change_date(self, n_days):
        """
        Зміна дати на n днів

        :param n_days: кількість днів (може бути від'ємною)
        """
        dt = datetime(self.year, self.month, self.day)
        dt += timedelta(days=n_days)
        self.year = dt.year
        self.month = dt.month
        self.day = dt.day
        return self

    def to_dict(self):
        """Повернення дати як словник"""
        return {
            'year': self.year,
            'month': self.month,
            'day': self.day,
            'formatted': self.format()
        }

    def format(self):
        """Форматування дати як рядок"""
        return f"{self.day:02d}.{self.month:02d}.{self.year}"

    def __str__(self):
        return self.format()

    def __repr__(self):
        return f"Date({self.year}, {self.month}, {self.day})"
