"""Эндпоинты личного состава: списки курсантов/сотрудников/работников и справочники.

Пока только чтение: данные заводятся в админке, API — для страницы «Личный
состав» и внешних потребителей. Все ручки требуют право `personnel.view`
(`Perm.PERSONNEL_VIEW`). Общие контракты списков — `docs/BACKEND.md`:
`page`/`page_size` + `PageMeta`, `ordering` только из белого списка полей.
"""
from django.db.models import QuerySet
from ninja import Router

from apps.accounts.permissions import Perm
from apps.accounts.services import require_permission
from apps.core.errors import APIError
from apps.core.pagination import DEFAULT_PAGE_SIZE, paginate
from apps.core.queryset import apply_ordering

from .models import Cadet, Course, Department, Employee, Gender, Group, Rank, Worker
from .schemas import (
    CadetOut,
    CadetPageOut,
    DepartmentOut,
    EmployeeOut,
    EmployeePageOut,
    GroupOut,
    OptionsOut,
    WorkerOut,
    WorkerPageOut,
)

router = Router(tags=["Личный состав"])

# Белые списки полей сортировки (`apply_ordering`); id колонок таблицы фронта
# совпадают с этими именами (например, `group__course` — курс курсанта).
CADET_SORT_FIELDS = (
    "full_name",
    "birth_date",
    "rank",
    "personnel_number",
    "position",
    "group__name",
    "group__course",
    "id",
)
EMPLOYEE_SORT_FIELDS = (
    "full_name",
    "birth_date",
    "rank",
    "personnel_number",
    "position",
    "id",
)
WORKER_SORT_FIELDS = ("full_name", "birth_date", "position", "id")

# Сортировка по умолчанию: по ФИО, `id` — для стабильных страниц при совпадении ФИО.
DEFAULT_ORDERING = "full_name,id"


# ---------- преобразование моделей в ответы ----------


def _group_out(group: Group) -> dict:
    return {"id": group.pk, "name": group.name, "course": group.course}


def _group_ref(group: Group | None) -> dict | None:
    return None if group is None else _group_out(group)


def _person_out(person) -> dict:
    return {
        "id": person.pk,
        "full_name": person.full_name,
        "birth_date": person.birth_date,
        "birth_place": person.birth_place,
        "gender": person.gender,
        "gender_display": str(person.get_gender_display()),
        "position": person.position,
        "phone": person.phone,
        "passport_series": person.passport_series,
        "passport_number": person.passport_number,
        "passport_unit_code": person.passport_unit_code,
        "passport_issued_by": person.passport_issued_by,
        "passport_issue_date": person.passport_issue_date,
        "snils": person.snils,
        "inn": person.inn,
        "registration_address": person.registration_address,
        "residence_address": person.residence_address,
        "email": person.email,
        "user_id": person.user_id,
        "created_at": person.created_at,
        "updated_at": person.updated_at,
    }


def _uniformed_out(person) -> dict:
    return {
        **_person_out(person),
        "rank": person.rank,
        "rank_display": str(person.get_rank_display()),
        "personnel_number": person.personnel_number,
        "id_card_number": person.id_card_number,
    }


def _cadet_out(cadet: Cadet) -> dict:
    return {
        **_uniformed_out(cadet),
        "group": _group_ref(cadet.group),
        "enrollment_order_number": cadet.enrollment_order_number,
        "enrollment_order_date": cadet.enrollment_order_date,
        "came_from": cadet.came_from,
        "contract_with": cadet.contract_with,
    }


def _employee_out(employee: Employee) -> dict:
    return {
        **_uniformed_out(employee),
        "appointment_order_number": employee.appointment_order_number,
        "appointment_order_date": employee.appointment_order_date,
    }


def _filter_persons(queryset: QuerySet, *, search: str | None, gender: str | None) -> QuerySet:
    """Общие фильтры всех категорий: поиск по ФИО (подстрока) и пол.

    Поиск — `icontains` (ILIKE '%...%'); по ФИО есть GIN-индекс pg_trgm
    (см. миграцию с `TrigramExtension`), поэтому подстрочный поиск не
    превращается в seq scan при росте справочника.
    """
    search = (search or "").strip()
    if search:
        queryset = queryset.filter(full_name__icontains=search)
    if gender:
        queryset = queryset.filter(gender=gender)
    return queryset


# ---------- курсанты ----------


@router.get("/cadets", response=CadetPageOut)
def list_cadets(
    request,
    search: str | None = None,
    rank: str | None = None,
    group: int | None = None,
    course: int | None = None,
    gender: str | None = None,
    ordering: str | None = None,
    page: int = 1,
    page_size: int = DEFAULT_PAGE_SIZE,
):
    """Список курсантов: поиск по ФИО, фильтры по званию, группе, курсу и полу."""
    require_permission(request, Perm.PERSONNEL_VIEW)

    queryset = Cadet.objects.select_related("group")
    queryset = _filter_persons(queryset, search=search, gender=gender)
    if rank:
        queryset = queryset.filter(rank=rank)
    if group is not None:
        queryset = queryset.filter(group_id=group)
    if course is not None:
        queryset = queryset.filter(group__course=course)

    queryset = apply_ordering(
        queryset, ordering, allowed=CADET_SORT_FIELDS, default=DEFAULT_ORDERING
    )
    items, meta = paginate(queryset, page=page, page_size=page_size)
    return {"items": [_cadet_out(item) for item in items], "meta": meta}


@router.get("/cadets/{cadet_id}", response=CadetOut)
def get_cadet(request, cadet_id: int):
    """Карточка курсанта."""
    require_permission(request, Perm.PERSONNEL_VIEW)
    cadet = Cadet.objects.select_related("group").filter(pk=cadet_id).first()
    if cadet is None:
        raise APIError("not_found", "Курсант не найден", status_code=404)
    return _cadet_out(cadet)


# ---------- сотрудники ----------


@router.get("/employees", response=EmployeePageOut)
def list_employees(
    request,
    search: str | None = None,
    rank: str | None = None,
    gender: str | None = None,
    ordering: str | None = None,
    page: int = 1,
    page_size: int = DEFAULT_PAGE_SIZE,
):
    """Список сотрудников: поиск по ФИО, фильтры по званию и полу."""
    require_permission(request, Perm.PERSONNEL_VIEW)

    queryset = _filter_persons(Employee.objects.all(), search=search, gender=gender)
    if rank:
        queryset = queryset.filter(rank=rank)

    queryset = apply_ordering(
        queryset, ordering, allowed=EMPLOYEE_SORT_FIELDS, default=DEFAULT_ORDERING
    )
    items, meta = paginate(queryset, page=page, page_size=page_size)
    return {"items": [_employee_out(item) for item in items], "meta": meta}


@router.get("/employees/{employee_id}", response=EmployeeOut)
def get_employee(request, employee_id: int):
    """Карточка сотрудника."""
    require_permission(request, Perm.PERSONNEL_VIEW)
    employee = Employee.objects.filter(pk=employee_id).first()
    if employee is None:
        raise APIError("not_found", "Сотрудник не найден", status_code=404)
    return _employee_out(employee)


# ---------- работники ----------


@router.get("/workers", response=WorkerPageOut)
def list_workers(
    request,
    search: str | None = None,
    gender: str | None = None,
    ordering: str | None = None,
    page: int = 1,
    page_size: int = DEFAULT_PAGE_SIZE,
):
    """Список работников: поиск по ФИО и фильтр по полу."""
    require_permission(request, Perm.PERSONNEL_VIEW)

    queryset = _filter_persons(Worker.objects.all(), search=search, gender=gender)
    queryset = apply_ordering(
        queryset, ordering, allowed=WORKER_SORT_FIELDS, default=DEFAULT_ORDERING
    )
    items, meta = paginate(queryset, page=page, page_size=page_size)
    return {"items": [_person_out(item) for item in items], "meta": meta}


@router.get("/workers/{worker_id}", response=WorkerOut)
def get_worker(request, worker_id: int):
    """Карточка работника."""
    require_permission(request, Perm.PERSONNEL_VIEW)
    worker = Worker.objects.filter(pk=worker_id).first()
    if worker is None:
        raise APIError("not_found", "Работник не найден", status_code=404)
    return _person_out(worker)


# ---------- справочники ----------


@router.get("/options", response=OptionsOut)
def get_options(request):
    """Справочники для фильтров страницы: пол, звания, курсы, группы."""
    require_permission(request, Perm.PERSONNEL_VIEW)
    return {
        "genders": [
            {"value": value, "label": str(label)} for value, label in Gender.choices
        ],
        "ranks": [{"value": value, "label": str(label)} for value, label in Rank.choices],
        "courses": [
            {"value": value, "label": str(label)} for value, label in Course.choices
        ],
        "groups": [_group_out(group) for group in Group.objects.all()],
    }


@router.get("/groups", response=list[GroupOut])
def list_groups(request):
    """Справочник учебных групп (курс + название)."""
    require_permission(request, Perm.PERSONNEL_VIEW)
    return [_group_out(group) for group in Group.objects.all()]


@router.get("/departments", response=list[DepartmentOut])
def list_departments(request):
    """Справочник подразделений."""
    require_permission(request, Perm.PERSONNEL_VIEW)
    return [
        {
            "id": department.pk,
            "name": department.name,
            "short_name": department.short_name,
            "order": department.order,
        }
        for department in Department.objects.all()
    ]
