import {Stack, Title} from '@mantine/core';
import {useDebouncedValue} from '@mantine/hooks';
import type {SortingState} from '@tanstack/react-table';
import {useMemo, useState} from 'react';

import {
    useCadets,
    useEmployees,
    usePersonnelOptions,
    useWorkers,
    type Cadet,
    type Employee,
    type PersonListParams,
    type Worker,
} from '@entities/personnel';
import {sortingToOrdering} from '@shared/lib/ordering';
import {DataTable} from '@shared/ui';

import {
    buildListParams,
    EMPTY_FILTERS,
    type PersonnelCategory,
    type PersonnelFilters,
} from '../model/filters';
import {cadetColumns, employeeColumns, workerColumns} from './columns';
import {FiltersBar} from './FiltersBar';

const CATEGORY_TITLES: Record<PersonnelCategory, string> = {
    cadets: 'Курсанты',
    employees: 'Сотрудники',
    workers: 'Работники',
};

const DEFAULT_PAGE_SIZE = 50;

/** Стабильные пустые массивы — иначе TanStack пересчитывает модель на каждый рендер. */
const EMPTY_CADETS: Cadet[] = [];
const EMPTY_EMPLOYEES: Employee[] = [];
const EMPTY_WORKERS: Worker[] = [];

interface TableProps {
    params: PersonListParams;
    page: number;
    pageSize: number;
    sorting: SortingState;
    onPageChange: (page: number) => void;
    onPageSizeChange: (pageSize: number) => void;
    onSortingChange: (sorting: SortingState) => void;
}

function CadetsTable({params, ...props}: TableProps) {
    const query = useCadets(params);
    return (
        <DataTable<Cadet>
            columns={cadetColumns}
            data={query.data?.items ?? EMPTY_CADETS}
            total={query.data?.meta.total ?? 0}
            isLoading={query.isFetching}
            error={query.error}
            emptyText="Курсанты не найдены"
            {...props}
        />
    );
}

function EmployeesTable({params, ...props}: TableProps) {
    const query = useEmployees(params);
    return (
        <DataTable<Employee>
            columns={employeeColumns}
            data={query.data?.items ?? EMPTY_EMPLOYEES}
            total={query.data?.meta.total ?? 0}
            isLoading={query.isFetching}
            error={query.error}
            emptyText="Сотрудники не найдены"
            {...props}
        />
    );
}

function WorkersTable({params, ...props}: TableProps) {
    const query = useWorkers(params);
    return (
        <DataTable<Worker>
            columns={workerColumns}
            data={query.data?.items ?? EMPTY_WORKERS}
            total={query.data?.meta.total ?? 0}
            isLoading={query.isFetching}
            error={query.error}
            emptyText="Работники не найдены"
            {...props}
        />
    );
}

/**
 * Страница категории личного состава: панель фильтров + таблица `DataTable`
 * (серверные фильтры, сортировка, пагинация). Категория задаётся маршрутом —
 * пунктами меню «Личный состав» → «Курсанты / Сотрудники / Работники».
 * Данные пока заводятся в админке, страница — только просмотр/поиск.
 */
function PersonnelPage({category}: {category: PersonnelCategory}) {
    const [filters, setFilters] = useState<PersonnelFilters>(EMPTY_FILTERS);
    const [page, setPage] = useState(1);
    const [pageSize, setPageSize] = useState(DEFAULT_PAGE_SIZE);
    const [sorting, setSorting] = useState<SortingState>([]);
    const [debouncedSearch] = useDebouncedValue(filters.search, 300);

    const optionsQuery = usePersonnelOptions();

    // если поле поиска очистили, старый debounced-запрос не ждём
    const search = filters.search.trim() === '' ? '' : debouncedSearch;

    const params = useMemo(
        () =>
            buildListParams(
                {...filters, search},
                {page, pageSize, ordering: sortingToOrdering(sorting)},
            ),
        [filters, search, page, pageSize, sorting],
    );

    const handleFiltersChange = (next: PersonnelFilters) => {
        setFilters(next);
        setPage(1);
    };

    const handleSortingChange = (next: SortingState) => {
        setSorting(next);
        setPage(1);
    };

    const handlePageSizeChange = (next: number) => {
        setPageSize(next);
        setPage(1);
    };

    const tableProps: TableProps = {
        params,
        page,
        pageSize,
        sorting,
        onPageChange: setPage,
        onPageSizeChange: handlePageSizeChange,
        onSortingChange: handleSortingChange,
    };

    return (
        <Stack gap="md">
            <Title order={2}>{CATEGORY_TITLES[category]}</Title>
            <FiltersBar
                category={category}
                filters={filters}
                options={optionsQuery.data}
                onChange={handleFiltersChange}
                onReset={() => handleFiltersChange(EMPTY_FILTERS)}
            />
            {category === 'cadets' ? <CadetsTable {...tableProps}/> : null}
            {category === 'employees' ? <EmployeesTable {...tableProps}/> : null}
            {category === 'workers' ? <WorkersTable {...tableProps}/> : null}
        </Stack>
    );
}

/** Страница «Личный состав → Курсанты» (пункт меню `personnel-cadets`). */
export function PersonnelCadetsPage() {
    return <PersonnelPage category="cadets"/>;
}

/** Страница «Личный состав → Сотрудники» (пункт меню `personnel-employees`). */
export function PersonnelEmployeesPage() {
    return <PersonnelPage category="employees"/>;
}

/** Страница «Личный состав → Работники» (пункт меню `personnel-workers`). */
export function PersonnelWorkersPage() {
    return <PersonnelPage category="workers"/>;
}
