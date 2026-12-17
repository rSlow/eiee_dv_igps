"""Админка личного состава: курсанты, сотрудники, работники, группы, подразделения."""
from django.contrib import admin

from .models import Cadet, Department, Employee, Group, Worker

# Общие блоки полей для всех категорий (паспорт, контакты, учётная запись).
PERSON_FIELDSETS = (
    (
        "Личные данные",
        {"fields": ("full_name", "birth_date", "birth_place", "gender", "position")},
    ),
    (
        "Документы",
        {
            "fields": (
                "passport_series",
                "passport_number",
                "passport_unit_code",
                "passport_issued_by",
                "passport_issue_date",
                "snils",
                "inn",
            )
        },
    ),
    (
        "Контакты и адреса",
        {"fields": ("phone", "email", "registration_address", "residence_address")},
    ),
    ("Учётная запись", {"fields": ("user",)}),
)

UNIFORMED_FIELDSETS = (
    (
        "Служебные данные",
        {"fields": ("rank", "personnel_number", "id_card_number")},
    ),
)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "short_name", "order")
    search_fields = ("name", "short_name")
    ordering = ("order", "name")


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ("name", "course")
    list_filter = ("course",)
    search_fields = ("name",)


@admin.register(Cadet)
class CadetAdmin(admin.ModelAdmin):
    fieldsets = (
        PERSON_FIELDSETS[0],
        UNIFORMED_FIELDSETS[0],
        (
            "Обучение",
            {
                "fields": (
                    "group",
                    "enrollment_order_number",
                    "enrollment_order_date",
                    "came_from",
                    "contract_with",
                )
            },
        ),
        *PERSON_FIELDSETS[1:],
    )
    list_display = ("full_name", "birth_date", "rank", "group", "personnel_number", "phone")
    list_filter = ("rank", "gender", "group__course")
    search_fields = ("full_name", "personnel_number", "id_card_number", "phone", "snils", "inn")
    autocomplete_fields = ("group",)
    list_select_related = ("group",)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    fieldsets = (
        PERSON_FIELDSETS[0],
        UNIFORMED_FIELDSETS[0],
        (
            "Назначение на должность",
            {"fields": ("appointment_order_number", "appointment_order_date")},
        ),
        *PERSON_FIELDSETS[1:],
    )
    list_display = ("full_name", "position", "rank", "personnel_number", "phone", "birth_date")
    list_filter = ("rank", "gender")
    search_fields = ("full_name", "personnel_number", "id_card_number", "phone", "snils", "inn")
    list_select_related = ()


@admin.register(Worker)
class WorkerAdmin(admin.ModelAdmin):
    fieldsets = PERSON_FIELDSETS
    list_display = ("full_name", "position", "phone", "birth_date")
    list_filter = ("gender",)
    search_fields = ("full_name", "phone", "snils", "inn")
