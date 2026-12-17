"""Тесты API личного состава: права, списки, фильтры, сортировка, пагинация."""
from datetime import date

import pytest

from apps.accounts.tests.factories import UserFactory
from apps.personnel.models import Course, Department, Gender, Rank

from .factories import (
    CadetFactory,
    DepartmentFactory,
    EmployeeFactory,
    GroupFactory,
    WorkerFactory,
)

CADETS_URL = "/api/personnel/cadets"
EMPLOYEES_URL = "/api/personnel/employees"
WORKERS_URL = "/api/personnel/workers"

ALL_READ_URLS = [
    CADETS_URL,
    EMPLOYEES_URL,
    WORKERS_URL,
    "/api/personnel/options",
    "/api/personnel/groups",
    "/api/personnel/departments",
]


@pytest.mark.django_db
@pytest.mark.parametrize("url", ALL_READ_URLS)
def test_endpoints_require_authentication(client, url):
    response = client.get(url)

    assert response.status_code == 401
    assert response.json()["code"] == "authentication_error"


@pytest.mark.django_db
@pytest.mark.parametrize("url", ALL_READ_URLS)
def test_endpoints_require_permission(client, auth_headers, url):
    headers = auth_headers(UserFactory())  # пользователь без ролей и прав

    response = client.get(url, headers=headers)

    assert response.status_code == 403
    assert response.json()["code"] == "permission_denied"


@pytest.mark.django_db
def test_cadets_list_returns_page_meta_and_fields(client, admin_headers):
    group = GroupFactory(name="Т-11", course=1)
    CadetFactory(
        full_name="Иванов Иван Иванович",
        group=group,
        rank=Rank.SERGEANT,
        personnel_number="Л-001",
        birth_date=date(2005, 1, 2),
    )
    CadetFactory(full_name="Петров Пётр Петрович")

    response = client.get(CADETS_URL, headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["meta"] == {"page": 1, "page_size": 50, "total": 2, "pages": 1}
    items = body["items"]
    assert [item["full_name"] for item in items] == [
        "Иванов Иван Иванович",
        "Петров Пётр Петрович",
    ]
    ivanov = items[0]
    assert ivanov["rank"] == Rank.SERGEANT
    assert ivanov["rank_display"] == "сержант вн. сл."
    assert ivanov["personnel_number"] == "Л-001"
    assert ivanov["birth_date"] == "2005-01-02"
    assert ivanov["gender_display"] == "Мужской"
    assert ivanov["group"] == {"id": group.pk, "name": "Т-11", "course": 1}
    assert items[1]["group"] is None


@pytest.mark.django_db
def test_cadets_pagination(client, admin_headers):
    for index in range(5):
        CadetFactory(full_name=f"Курсант {index}")

    response = client.get(CADETS_URL, {"page": 2, "page_size": 2}, headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["meta"] == {"page": 2, "page_size": 2, "total": 5, "pages": 3}
    assert [item["full_name"] for item in body["items"]] == ["Курсант 2", "Курсант 3"]

    # страница за пределами списка — не ошибка, пустой items
    beyond = client.get(CADETS_URL, {"page": 99, "page_size": 2}, headers=admin_headers)
    assert beyond.status_code == 200
    assert beyond.json()["items"] == []
    assert beyond.json()["meta"]["total"] == 5


@pytest.mark.django_db
def test_cadets_ordering(client, admin_headers):
    first_course = GroupFactory(name="А-11", course=1)
    fourth_course = GroupFactory(name="Б-41", course=4)
    CadetFactory(full_name="Борисов", group=fourth_course)
    CadetFactory(full_name="Алексеев", group=first_course)

    by_name = client.get(CADETS_URL, {"ordering": "-full_name"}, headers=admin_headers)
    assert [i["full_name"] for i in by_name.json()["items"]] == ["Борисов", "Алексеев"]

    by_course = client.get(CADETS_URL, {"ordering": "group__course"}, headers=admin_headers)
    assert [i["full_name"] for i in by_course.json()["items"]] == ["Алексеев", "Борисов"]

    # неизвестное поле отбрасывается → сортировка по умолчанию (по ФИО)
    unknown = client.get(CADETS_URL, {"ordering": "password"}, headers=admin_headers)
    assert unknown.status_code == 200
    assert [i["full_name"] for i in unknown.json()["items"]] == ["Алексеев", "Борисов"]


@pytest.mark.django_db
def test_cadets_search_is_case_insensitive_and_partial(client, admin_headers):
    CadetFactory(full_name="Иванов Иван Иванович")
    CadetFactory(full_name="Петров Пётр Петрович")

    response = client.get(CADETS_URL, {"search": "  ИВАН "}, headers=admin_headers)

    assert response.status_code == 200
    assert [i["full_name"] for i in response.json()["items"]] == ["Иванов Иван Иванович"]


@pytest.mark.django_db
def test_cadets_filters_by_rank_gender_group_course(client, admin_headers):
    first_group = GroupFactory(name="Т-11", course=1)
    second_group = GroupFactory(name="Т-21", course=2)
    CadetFactory(full_name="Алексеев", rank=Rank.PRIVATE, gender="male", group=first_group)
    CadetFactory(full_name="Борисова", rank=Rank.SERGEANT, gender="female", group=second_group)

    def _names(params):
        response = client.get(CADETS_URL, params, headers=admin_headers)
        assert response.status_code == 200
        return [item["full_name"] for item in response.json()["items"]]

    assert _names({"rank": Rank.SERGEANT}) == ["Борисова"]
    assert _names({"gender": "female"}) == ["Борисова"]
    assert _names({"group": second_group.pk}) == ["Борисова"]
    assert _names({"course": 1}) == ["Алексеев"]
    assert _names({"search": "алек", "gender": "male", "course": 1}) == ["Алексеев"]
    assert _names({"course": 3}) == []


@pytest.mark.django_db
def test_employees_list_filters_and_fields(client, admin_headers):
    EmployeeFactory(full_name="Сидоров Сидор Сидорович", rank=Rank.MAJOR, position="Начальник")
    EmployeeFactory(full_name="Смирнова Анна", rank=Rank.LIEUTENANT, gender="female")

    response = client.get(EMPLOYEES_URL, headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["meta"]["total"] == 2
    items = {item["full_name"]: item for item in body["items"]}
    sidorov = items["Сидоров Сидор Сидорович"]
    assert sidorov["rank_display"] == "майор вн. сл."
    assert sidorov["position"] == "Начальник"

    by_rank = client.get(EMPLOYEES_URL, {"rank": Rank.LIEUTENANT}, headers=admin_headers)
    assert [i["full_name"] for i in by_rank.json()["items"]] == ["Смирнова Анна"]

    by_search = client.get(EMPLOYEES_URL, {"search": "сидор"}, headers=admin_headers)
    assert [i["full_name"] for i in by_search.json()["items"]] == ["Сидоров Сидор Сидорович"]


@pytest.mark.django_db
def test_workers_list_search_gender_and_payload(client, admin_headers):
    WorkerFactory(full_name="Кузнецова Мария", gender="female", position="Бухгалтер")
    WorkerFactory(full_name="Кузнецов Иван", gender="male")

    response = client.get(
        WORKERS_URL, {"gender": "female", "search": "кузнец"}, headers=admin_headers
    )

    assert response.status_code == 200
    body = response.json()
    assert [item["full_name"] for item in body["items"]] == ["Кузнецова Мария"]
    worker = body["items"][0]
    assert worker["position"] == "Бухгалтер"
    # у работников нет звания / личного номера / удостоверения
    assert "rank" not in worker
    assert "personnel_number" not in worker


@pytest.mark.django_db
def test_get_person_by_id_and_not_found(client, admin_headers):
    cadet = CadetFactory(full_name="Иванов", group=GroupFactory(course=3))
    employee = EmployeeFactory(full_name="Петров")
    worker = WorkerFactory(full_name="Сидоров")

    cadet_response = client.get(f"{CADETS_URL}/{cadet.pk}", headers=admin_headers)
    assert cadet_response.status_code == 200
    assert cadet_response.json()["full_name"] == "Иванов"
    assert cadet_response.json()["group"]["course"] == 3

    employee_response = client.get(f"{EMPLOYEES_URL}/{employee.pk}", headers=admin_headers)
    assert employee_response.status_code == 200
    assert employee_response.json()["full_name"] == "Петров"

    worker_response = client.get(f"{WORKERS_URL}/{worker.pk}", headers=admin_headers)
    assert worker_response.status_code == 200
    assert worker_response.json()["full_name"] == "Сидоров"

    for url in (CADETS_URL, EMPLOYEES_URL, WORKERS_URL):
        missing = client.get(f"{url}/999999", headers=admin_headers)
        assert missing.status_code == 404
        assert missing.json()["code"] == "not_found"


@pytest.mark.django_db
def test_options_returns_dictionaries_for_filters(client, admin_headers):
    GroupFactory(name="Т-21", course=2)
    GroupFactory(name="Т-11", course=1)

    response = client.get("/api/personnel/options", headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert [item["value"] for item in body["genders"]] == list(Gender.values)
    assert body["genders"][0] == {"value": "male", "label": "Мужской"}
    assert len(body["ranks"]) == len(Rank.choices)
    assert {"value": Rank.CAPTAIN, "label": "капитан вн. сл."} in body["ranks"]
    assert [item["value"] for item in body["courses"]] == list(Course.values)
    assert body["courses"][0] == {"value": 1, "label": "1 курс"}
    assert [group["name"] for group in body["groups"]] == ["Т-11", "Т-21"]


@pytest.mark.django_db
def test_groups_and_departments_lists(client, admin_headers):
    GroupFactory(name="Б-21", course=2)
    GroupFactory(name="А-11", course=1)
    DepartmentFactory(name="Второй отдел", short_name="О-2", order=2)
    DepartmentFactory(name="Первый отдел", short_name="О-1", order=1)

    groups = client.get("/api/personnel/groups", headers=admin_headers)
    assert groups.status_code == 200
    assert [(g["course"], g["name"]) for g in groups.json()] == [(1, "А-11"), (2, "Б-21")]

    departments = client.get("/api/personnel/departments", headers=admin_headers)
    assert departments.status_code == 200
    first = Department.objects.get(short_name="О-1")
    assert departments.json() == [
        {"id": first.pk, "name": "Первый отдел", "short_name": "О-1", "order": 1},
        {
            "id": Department.objects.get(short_name="О-2").pk,
            "name": "Второй отдел",
            "short_name": "О-2",
            "order": 2,
        },
    ]
