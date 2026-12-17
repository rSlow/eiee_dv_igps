"""Схемы API личного состава: списки курсантов/сотрудников/работников и справочники."""
from datetime import date, datetime

from ninja import Schema

from apps.core.schemas import PageMeta


class GroupOut(Schema):
    id: int
    name: str
    course: int


class DepartmentOut(Schema):
    id: int
    name: str
    short_name: str
    order: int


class PersonOut(Schema):
    """Общие поля личного состава (см. apps/personnel/models.py, PersonBase)."""

    id: int
    full_name: str
    birth_date: date
    birth_place: str
    gender: str
    gender_display: str
    position: str
    phone: str
    passport_series: str
    passport_number: str
    passport_unit_code: str
    passport_issued_by: str
    passport_issue_date: date | None = None
    snils: str
    inn: str
    registration_address: str
    residence_address: str
    email: str
    user_id: int | None = None
    created_at: datetime
    updated_at: datetime


class UniformedPersonOut(PersonOut):
    """Звание, личный номер и номер удостоверения (курсанты и сотрудники)."""

    rank: str
    rank_display: str
    personnel_number: str
    id_card_number: str


class CadetOut(UniformedPersonOut):
    group: GroupOut | None = None
    enrollment_order_number: str
    enrollment_order_date: date | None = None
    came_from: str
    contract_with: str


class EmployeeOut(UniformedPersonOut):
    appointment_order_number: str
    appointment_order_date: date | None = None


class WorkerOut(PersonOut):
    """Работник — только общие поля."""


class CadetPageOut(Schema):
    items: list[CadetOut]
    meta: PageMeta


class EmployeePageOut(Schema):
    items: list[EmployeeOut]
    meta: PageMeta


class WorkerPageOut(Schema):
    items: list[WorkerOut]
    meta: PageMeta


class ChoiceOut(Schema):
    """Вариант выбора (пол, звание): значение для фильтра и подпись."""

    value: str
    label: str


class CourseOut(Schema):
    value: int
    label: str


class OptionsOut(Schema):
    """Справочники для фильтров страницы «Личный состав»."""

    genders: list[ChoiceOut]
    ranks: list[ChoiceOut]
    courses: list[CourseOut]
    groups: list[GroupOut]
