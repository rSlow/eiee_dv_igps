import {SegmentedControl, Stack, Title} from '@mantine/core';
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

const CATEGORY_OPTIONS = [
    {value: 'cadets', label: 'Курсанты'},
    {value: 'employees', label: 'Сотрудники'},
    {value: 'workers', label: 'Работники'},
];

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
 * Страница «Личный состав»: три категории (курсанты, сотрудники, работники) —
 * отдельные вкладки с таблицами `DataTable` (серверные фильтры, сортировка, пагинация).
 * Данные пока заводятся в админке, страница — только просмотр/поиск.
 */
export function PersonnelPage() {
    const [category, setCategory] = useState<PersonnelCategory>('cadets');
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

    const handleCategoryChange = (value: string | null) => {
        if (value === null || value === category) {
            return;
        }
        setCategory(value as PersonnelCategory);
        setFilters(EMPTY_FILTERS);
        setPage(1);
        setPageSize(DEFAULT_PAGE_SIZE);
        setSorting([]);
    };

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
            <Title order={2}>Личный состав</Title>
            <SegmentedControl
                value={category}
                onChange={handleCategoryChange}
                data={CATEGORY_OPTIONS}
                style={{alignSelf: 'flex-start'}}
            />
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
