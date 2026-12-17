import {MantineProvider} from '@mantine/core';
import {fireEvent, render, screen} from '@testing-library/react';
import type {SortingState} from '@tanstack/react-table';
import {describe, expect, it, vi} from 'vitest';

import {DataTable} from './DataTable';
import {createDataTableColumnHelper} from './dataTableFeatures';

interface Person {
    id: number;
    full_name: string;
    rank: string;
}

const columnHelper = createDataTableColumnHelper<Person>();
const columns = columnHelper.columns([
    columnHelper.accessor('full_name', {header: 'ФИО'}),
    columnHelper.accessor('rank', {header: 'Звание'}),
    columnHelper.accessor('id', {header: '№', enableSorting: false}),
]);

const people: Person[] = [
    {id: 1, full_name: 'Иванов И.И.', rank: 'капитан'},
    {id: 2, full_name: 'Петров П.П.', rank: 'лейтенант'},
];

interface RenderTableProps {
    data?: Person[];
    total?: number;
    page?: number;
    pageSize?: number;
    sorting?: SortingState;
    onSortingChange?: (sorting: SortingState) => void;
    onPageChange?: (page: number) => void;
    error?: unknown;
    emptyText?: string;
}

function renderTable({data = people, ...rest}: RenderTableProps = {}) {
    return render(
        <MantineProvider env="test">
            <DataTable<Person> columns={columns} data={data} {...rest}/>
        </MantineProvider>,
    );
}

describe('DataTable', () => {
    it('рисует заголовки и строки', () => {
        renderTable();

        expect(screen.getByText('ФИО')).toBeInTheDocument();
        expect(screen.getByText('Звание')).toBeInTheDocument();
        expect(screen.getByText('Иванов И.И.')).toBeInTheDocument();
        expect(screen.getByText('Петров П.П.')).toBeInTheDocument();
        expect(screen.getByText('Записей: 2')).toBeInTheDocument();
    });

    it('клик по сортируемому заголовку сообщает новую сортировку', () => {
        const onSortingChange = vi.fn();
        renderTable({onSortingChange});

        fireEvent.click(screen.getByText('ФИО'));

        expect(onSortingChange).toHaveBeenCalledWith([{id: 'full_name', desc: false}]);
    });

    it('несортируемая колонка сортировку не меняет', () => {
        const onSortingChange = vi.fn();
        renderTable({onSortingChange});

        fireEvent.click(screen.getByText('№'));

        expect(onSortingChange).not.toHaveBeenCalled();
    });

    it('пустой список показывает заглушку', () => {
        renderTable({data: [], emptyText: 'Список пуст'});

        expect(screen.getByText('Список пуст')).toBeInTheDocument();
    });

    it('ошибка показывается алертом вместо таблицы', () => {
        renderTable({error: {code: 'server_error', message: 'Внутренняя ошибка'}});

        expect(screen.getByText('Не удалось загрузить данные')).toBeInTheDocument();
        expect(screen.getByText('Внутренняя ошибка')).toBeInTheDocument();
    });

    it('пагинация считается по total и сообщает о смене страницы', () => {
        const onPageChange = vi.fn();
        renderTable({total: 120, page: 1, pageSize: 50, onPageChange});

        expect(screen.getByText('Записей: 120')).toBeInTheDocument();
        fireEvent.click(screen.getByRole('button', {name: '2'}));

        expect(onPageChange).toHaveBeenCalledWith(2);
    });
});
