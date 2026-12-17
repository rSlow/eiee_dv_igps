"""Фабрики тестовых данных приложения personnel (factory_boy)."""
from datetime import date

import factory

from apps.personnel.models import Cadet, Department, Employee, Group, Worker


class DepartmentFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Department

    name = factory.Sequence(lambda n: f"Подразделение {n}")
    short_name = factory.Sequence(lambda n: f"П-{n}")
    order = factory.Sequence(lambda n: n)


class GroupFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Group

    name = factory.Sequence(lambda n: f"Группа {n}")
    course = 1


class CadetFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Cadet

    full_name = factory.Sequence(lambda n: f"Курсантов Курсант Курсантович {n}")
    birth_date = date(2005, 5, 15)
    gender = "male"
    rank = "private"


class EmployeeFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Employee

    full_name = factory.Sequence(lambda n: f"Сотрудников Сотрудник Сотрудникович {n}")
    birth_date = date(1985, 3, 10)
    gender = "male"
    rank = "captain"


class WorkerFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Worker

    full_name = factory.Sequence(lambda n: f"Работников Работник Работникович {n}")
    birth_date = date(1990, 7, 20)
    gender = "female"
