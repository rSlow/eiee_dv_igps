import {
    createColumnHelper,
    rowPaginationFeature,
    rowSortingFeature,
    tableFeatures,
    type RowData,
} from '@tanstack/react-table';

/**
 * Набор фич TanStack Table для наших таблиц.
 *
 * Пагинация и сортировка — серверные (`manualPagination`/`manualSorting`),
 * поэтому клиентские row-модели (sortedRowModel и т.п.) не подключаем:
 * строки приходят с API уже обработанными.
 */
export const dataTableFeatures = tableFeatures({
    rowPaginationFeature,
    rowSortingFeature,
});

export type DataTableFeatures = typeof dataTableFeatures;

/**
 * Хелпер колонок с уже привязанными фичами DataTable.
 * Пример:
 *   const columnHelper = createDataTableColumnHelper<Employee>();
 *   const columns = columnHelper.columns([
 *       columnHelper.accessor('full_name', { header: 'ФИО' }),
 *   ]);
 */
export function createDataTableColumnHelper<TData extends RowData>() {
    return createColumnHelper<DataTableFeatures, TData>();
}
