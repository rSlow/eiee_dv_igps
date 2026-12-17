import {
    Alert,
    Group,
    Loader,
    Pagination,
    Paper,
    Select,
    Stack,
    Table,
    Text,
} from '@mantine/core';
import {
    functionalUpdate,
    useTable,
    type ColumnDef,
    type PaginationState,
    type RowData,
    type SortingState,
} from '@tanstack/react-table';
import {IconArrowsSort, IconSortAscending, IconSortDescending} from '@tabler/icons-react';

import {getErrorMessage} from '@shared/api';

import {dataTableFeatures, type DataTableFeatures} from './dataTableFeatures';

/**
 * Тип колонки DataTable.
 * `any` в третьем параметре — сознательно: `ColumnDef` инвариантен по типу значения
 * колонки, и без него нельзя принять колонки с разными типами значений (строка/число/дата).
 */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type DataTableColumn<TData extends RowData> = ColumnDef<DataTableFeatures, TData, any>;

/** Пустые данные и сортировка — стабильные ссылки (иначе TanStack пересчитывает модель). */
const EMPTY_ROWS: never[] = [];
const EMPTY_SORTING: SortingState = [];

export interface DataTableProps<TData extends RowData> {
    /** Колонки таблицы (удобнее создавать через `createDataTableColumnHelper`). */
    columns: DataTableColumn<TData>[];
    /** Строки текущей страницы — данные уже обработаны сервером. */
    data: TData[];
    /** Всего строк на сервере (для пагинации); по умолчанию — `data.length`. */
    total?: number;
    /** Текущая страница, начиная с 1 (как в API). */
    page?: number;
    /** Размер страницы (по умолчанию 50, как в API). */
    pageSize?: number;
    onPageChange?: (page: number) => void;
    onPageSizeChange?: (pageSize: number) => void;
    /** Текущая сортировка (id колонки = имя поля API). */
    sorting?: SortingState;
    onSortingChange?: (sorting: SortingState) => void;
    isLoading?: boolean;
    /** Ошибка загрузки — показывается алертом вместо таблицы. */
    error?: unknown;
    emptyText?: string;
    pageSizeOptions?: number[];
}

function SortIcon({direction}: {direction: false | 'asc' | 'desc'}) {
    if (direction === 'asc') {
        return <IconSortAscending size={14}/>;
    }
    if (direction === 'desc') {
        return <IconSortDescending size={14}/>;
    }
    return <IconArrowsSort size={14} style={{opacity: 0.4}}/>;
}

/**
 * Таблица данных: Mantine Table + TanStack Table 9.
 *
 * Полностью контролируемая: страница, размер страницы и сортировка живут
 * у родителя (обычно в состоянии страницы), а таблица только рисует и
 * сообщает об изменениях — удобно для серверных фильтров/пагинации.
 */
export function DataTable<TData extends RowData>({
    columns,
    data,
    total,
    page = 1,
    pageSize = 50,
    onPageChange,
    onPageSizeChange,
    sorting = EMPTY_SORTING,
    onSortingChange,
    isLoading = false,
    error,
    emptyText = 'Нет данных',
    pageSizeOptions = [25, 50, 100, 200],
}: DataTableProps<TData>) {
    const rows = data.length === 0 ? (EMPTY_ROWS as unknown as TData[]) : data;

    const table = useTable({
        features: dataTableFeatures,
        columns,
        data: rows,
        manualPagination: true,
        manualSorting: true,
        rowCount: total ?? data.length,
        state: {
            pagination: {pageIndex: page - 1, pageSize},
            sorting,
        },
        onPaginationChange: (updater) => {
            const current: PaginationState = {pageIndex: page - 1, pageSize};
            const next = functionalUpdate(updater, current);
            if (next.pageSize !== pageSize) {
                onPageSizeChange?.(next.pageSize);
                return;
            }
            if (next.pageIndex + 1 !== page) {
                onPageChange?.(next.pageIndex + 1);
            }
        },
        onSortingChange: (updater) => {
            onSortingChange?.(functionalUpdate(updater, sorting));
        },
    });

    if (error) {
        return (
            <Alert color="red" variant="light" title="Не удалось загрузить данные">
                {getErrorMessage(error)}
            </Alert>
        );
    }

    const totalRows = total ?? data.length;
    const pageCount = Math.max(1, Math.ceil(totalRows / pageSize));

    return (
        <Stack gap="sm">
            <Paper withBorder radius="md" style={{overflow: 'hidden'}}>
                <Table.ScrollContainer minWidth={480}>
                    <Table striped highlightOnHover stickyHeader>
                        <Table.Thead>
                            {table.getHeaderGroups().map((headerGroup) => (
                                <Table.Tr key={headerGroup.id}>
                                    {headerGroup.headers.map((header) => {
                                        const canSort = header.column.getCanSort();
                                        const sorted = header.column.getIsSorted();
                                        return (
                                            <Table.Th
                                                key={header.id}
                                                style={{
                                                    cursor: canSort ? 'pointer' : undefined,
                                                    whiteSpace: 'nowrap',
                                                }}
                                                onClick={
                                                    canSort
                                                        ? header.column.getToggleSortingHandler()
                                                        : undefined
                                                }
                                            >
                                                <Group gap={4} wrap="nowrap">
                                                    {header.isPlaceholder ? null : (
                                                        <table.FlexRender header={header}/>
                                                    )}
                                                    {canSort ? <SortIcon direction={sorted}/> : null}
                                                </Group>
                                            </Table.Th>
                                        );
                                    })}
                                </Table.Tr>
                            ))}
                        </Table.Thead>
                        <Table.Tbody>
                            {isLoading && rows.length === 0 ? (
                                <Table.Tr>
                                    <Table.Td colSpan={columns.length} align="center">
                                        <Loader size="sm"/>
                                    </Table.Td>
                                </Table.Tr>
                            ) : rows.length === 0 ? (
                                <Table.Tr>
                                    <Table.Td colSpan={columns.length} align="center">
                                        <Text size="sm" c="dimmed">
                                            {emptyText}
                                        </Text>
                                    </Table.Td>
                                </Table.Tr>
                            ) : (
                                table.getRowModel().rows.map((row) => (
                                    <Table.Tr
                                        key={row.id}
                                        style={{opacity: isLoading ? 0.6 : undefined}}
                                    >
                                        {row.getAllCells().map((cell) => (
                                            <Table.Td key={cell.id}>
                                                <table.FlexRender cell={cell}/>
                                            </Table.Td>
                                        ))}
                                    </Table.Tr>
                                ))
                            )}
                        </Table.Tbody>
                    </Table>
                </Table.ScrollContainer>
            </Paper>

            {totalRows > 0 ? (
                <Group justify="space-between" wrap="wrap">
                    <Text size="sm" c="dimmed">
                        Записей: {totalRows}
                    </Text>
                    <Group gap="sm">
                        {onPageSizeChange ? (
                            <Select
                                aria-label="Строк на странице"
                                size="xs"
                                w={110}
                                allowDeselect={false}
                                data={pageSizeOptions.map((size) => ({
                                    value: String(size),
                                    label: String(size),
                                }))}
                                value={String(pageSize)}
                                onChange={(value) => {
                                    if (value !== null) {
                                        onPageSizeChange(Number(value));
                                    }
                                }}
                            />
                        ) : null}
                        {pageCount > 1 ? (
                            <Pagination
                                size="sm"
                                total={pageCount}
                                value={page}
                                onChange={onPageChange}
                            />
                        ) : null}
                    </Group>
                </Group>
            ) : null}
        </Stack>
    );
}
