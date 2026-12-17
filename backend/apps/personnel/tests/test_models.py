"""Тесты моделей личного состава: миксины, связи, справочники."""
import pytest

from apps.accounts.tests.factories import UserFactory
from apps.personnel.models import Cadet, Employee, Rank, Worker

from .factories import (
    CadetFactory,
    DepartmentFactory,
    EmployeeFactory,
    GroupFactory,
    WorkerFactory,
)


def _field_names(model) -> set[str]:
    return {field.name for field in model._meta.get_fields()}


@pytest.mark.django_db
def test_cadet_combines_person_and_uniformed_fields():
    group = GroupFactory(course=2)
    cadet = CadetFactory(
        full_name="Иванов Иван Иванович",
        group=group,
        rank=Rank.LIEUTENANT,
        personnel_number="Л-001",
        id_card_number="УД-001",
        passport_series="0800",
        passport_number="123456",
        snils="123-456-789 00",
        inn="123456789012",
        phone="8 (999) 123-45-67",
    )

    cadet.refresh_from_db()
    assert cadet.full_name == "Иванов Иван Иванович"
    assert cadet.group_id == group.pk
    assert cadet.get_rank_display() == "лейтенант вн. сл."
    assert cadet.passport_series == "0800"
    assert cadet.birth_date is not None
    assert str(cadet) == cadet.full_name


@pytest.mark.django_db
def test_cadet_optional_fields_may_be_empty():
    cadet = CadetFactory(group=None, rank="", personnel_number="", phone="")

    cadet.refresh_from_db()
    assert cadet.group is None
    assert cadet.rank == ""
    assert cadet.get_rank_display() == ""
    assert cadet.birth_place == ""
    assert cadet.passport_issue_date is None


@pytest.mark.django_db
def test_employee_has_uniformed_and_appointment_fields():
    employee = EmployeeFactory(
        rank=Rank.CAPTAIN,
        personnel_number="Л-100",
        appointment_order_number="№ 15",
    )

    employee.refresh_from_db()
    assert employee.get_rank_display() == "капитан вн. сл."
    assert employee.personnel_number == "Л-100"
    assert employee.appointment_order_number == "№ 15"
    assert employee.appointment_order_date is None


def test_worker_has_no_uniformed_fields():
    fields = _field_names(Worker)
    assert "full_name" in fields
    assert "birth_date" in fields
    assert "rank" not in fields
    assert "personnel_number" not in fields
    assert "id_card_number" not in fields


@pytest.mark.django_db
def test_person_category_tables_are_separate():
    cadet = CadetFactory()
    employee = EmployeeFactory()
    worker = WorkerFactory()

    assert Cadet.objects.filter(pk=cadet.pk).exists()
    assert Employee.objects.filter(pk=employee.pk).exists()
    assert Worker.objects.filter(pk=worker.pk).exists()
    assert not Cadet.objects.filter(pk=employee.pk).exists()
    assert not Employee.objects.filter(pk=worker.pk).exists()


@pytest.mark.django_db
def test_duplicates_are_allowed_for_person_numbers_and_documents():
    """Уникальность личного номера/телефона/СНИЛС/ИНН не требуется (решение 17.12.2026)."""
    first = CadetFactory(
        personnel_number="Л-001", phone="+79991234567", snils="123-456-789 00", inn="123456789012"
    )
    second = CadetFactory(
        personnel_number="Л-001", phone="+79991234567", snils="123-456-789 00", inn="123456789012"
    )

    assert first.pk != second.pk
    assert Cadet.objects.filter(personnel_number="Л-001").count() == 2


@pytest.mark.django_db
def test_user_link_is_optional_one_to_one_for_each_category():
    user = UserFactory()
    cadet = CadetFactory(user=user)
    employee = EmployeeFactory(user=UserFactory())
    worker = WorkerFactory(user=UserFactory())

    assert user.cadet == cadet
    assert employee.user.employee == employee
    assert worker.user.worker == worker
    # у большинства людей учётной записи может не быть
    assert CadetFactory().user is None


@pytest.mark.django_db
def test_group_belongs_to_course():
    group = GroupFactory(name="Т-11", course=1)

    assert group.get_course_display() == "1 курс"
    assert str(group) == "1 курс, Т-11"


@pytest.mark.django_db
def test_department_str_prefers_short_name():
    assert str(DepartmentFactory(name="Факультет", short_name="Ф-1")) == "Ф-1"
    assert str(DepartmentFactory(name="Отдел кадров", short_name="")) == "Отдел кадров"
