"""Тесты админки личного состава: списки, карточки, поиск и фильтры."""
import pytest

from apps.accounts.tests.factories import UserFactory

from .factories import CadetFactory, DepartmentFactory, EmployeeFactory, GroupFactory, WorkerFactory


@pytest.fixture
def admin_client_logged(client, db):
    """Клиент, залогиненный в админку суперпользователем."""
    admin = UserFactory(is_superuser=True, is_staff=True)
    client.force_login(admin)
    return client


@pytest.mark.parametrize(
    "url",
    [
        "/admin/personnel/cadet/",
        "/admin/personnel/employee/",
        "/admin/personnel/worker/",
        "/admin/personnel/group/",
        "/admin/personnel/department/",
    ],
)
def test_admin_changelists_render(admin_client_logged, url):
    assert admin_client_logged.get(url).status_code == 200


def test_admin_cadet_change_page_renders_fieldsets(admin_client_logged):
    cadet = CadetFactory(group=GroupFactory(), rank="lieutenant")

    response = admin_client_logged.get(f"/admin/personnel/cadet/{cadet.pk}/change/")

    assert response.status_code == 200
    form = response.context["adminform"].form
    fields = list(form.fields)
    assert {"full_name", "group", "rank", "personnel_number", "user"} <= set(fields)
    assert form["full_name"].value() == cadet.full_name
    assert form["rank"].value() == "lieutenant"


def test_admin_cadet_add_form_renders(admin_client_logged):
    response = admin_client_logged.get("/admin/personnel/cadet/add/")

    assert response.status_code == 200
    form = response.context["adminform"].form
    assert "rank" in form.fields
    assert "group" in form.fields


def test_admin_cadet_search_finds_by_personnel_number(admin_client_logged):
    CadetFactory(full_name="Иванов Иван", personnel_number="Л-777")
    CadetFactory(full_name="Петров Пётр", personnel_number="Л-888")

    response = admin_client_logged.get("/admin/personnel/cadet/", {"q": "Л-777"})

    assert response.status_code == 200
    content = response.content.decode()
    assert "Иванов Иван" in content
    assert "Петров Пётр" not in content


def test_admin_cadet_changelist_filter_by_course(admin_client_logged):
    CadetFactory(full_name="Курсант Первого", group=GroupFactory(course=1))
    CadetFactory(full_name="Курсант Второго", group=GroupFactory(course=2))

    response = admin_client_logged.get("/admin/personnel/cadet/", {"group__course__exact": "2"})

    assert response.status_code == 200
    content = response.content.decode()
    assert "Курсант Второго" in content
    assert "Курсант Первого" not in content


def test_admin_employee_and_worker_pages_show_records(admin_client_logged):
    employee = EmployeeFactory(full_name="Сотрудников Иван")
    worker = WorkerFactory(full_name="Работникова Мария")
    DepartmentFactory(name="Отдел кадров", short_name="ОК")

    employees = admin_client_logged.get("/admin/personnel/employee/")
    assert "Сотрудников Иван" in employees.content.decode()

    workers = admin_client_logged.get("/admin/personnel/worker/")
    assert "Работникова Мария" in workers.content.decode()

    employee_change = admin_client_logged.get(f"/admin/personnel/employee/{employee.pk}/change/")
    assert employee_change.status_code == 200
    worker_change = admin_client_logged.get(f"/admin/personnel/worker/{worker.pk}/change/")
    assert worker_change.status_code == 200
    assert "rank" not in worker_change.context["adminform"].form.fields
