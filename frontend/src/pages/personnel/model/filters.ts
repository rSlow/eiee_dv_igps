import type {CadetListParams, Group} from '@entities/personnel';

/** Категории личного состава — вкладки страницы «Личный состав». */
export type PersonnelCategory = 'cadets' | 'employees' | 'workers';

/**
 * Значения фильтров так, как их хранит форма: Select Mantine отдаёт
 * `string | null`, поэтому курс и группа хранятся строками и переводятся
 * в числа при сборке параметров запроса.
 */
export interface PersonnelFilters {
    search: string;
    rank: string | null;
    gender: string | null;
    course: string | null;
    group: string | null;
}

export const EMPTY_FILTERS: PersonnelFilters = {
    search: '',
    rank: null,
    gender: null,
    course: null,
    group: null,
};

/** Есть ли хотя бы один заполненный фильтр (пробелы в поиске не считаются). */
export function hasActiveFilters(filters: PersonnelFilters): boolean {
    return Boolean(
        filters.search.trim() ||
            filters.rank ||
            filters.gender ||
            filters.course ||
            filters.group,
    );
}

/** Параметры запроса списка: пустые фильтры не отправляются на сервер. */
export function buildListParams(
    filters: PersonnelFilters,
    paging: {page: number; pageSize: number; ordering?: string},
): CadetListParams {
    const params: CadetListParams = {
        page: paging.page,
        page_size: paging.pageSize,
    };

    const search = filters.search.trim();
    if (search) {
        params.search = search;
    }
    if (filters.rank) {
        params.rank = filters.rank;
    }
    if (filters.gender) {
        params.gender = filters.gender;
    }
    if (filters.course) {
        params.course = Number(filters.course);
    }
    if (filters.group) {
        params.group = Number(filters.group);
    }
    if (paging.ordering) {
        params.ordering = paging.ordering;
    }
    return params;
}

/** Группы для фильтра: при выбранном курсе — только группы этого курса. */
export function groupsForCourse(groups: Group[], course: string | null): Group[] {
    if (!course) {
        return groups;
    }
    const courseNumber = Number(course);
    return groups.filter((group) => group.course === courseNumber);
}
