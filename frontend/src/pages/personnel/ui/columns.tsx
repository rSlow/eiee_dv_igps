import dayjs from 'dayjs';

import type {Cadet, Employee, Worker} from '@entities/personnel';
import {createDataTableColumnHelper} from '@shared/ui';

/** Дата в формате ДД.ММ.ГГГГ; пустое значение — прочерк. */
function formatDate(value: string | null | undefined): string {
    if (!value) {
        return '—';
    }
    return dayjs(value).format('DD.MM.YYYY');
}

/** Пустая строка в ячейке — прочерк. */
function orDash(value: string | null | undefined): string {
    return value && value.trim() ? value : '—';
}

/*
 * id колонок = имена полей сортировки API (белые списки в apps/personnel/api.py):
 * `rank`, `group__course`, `group__name` и т.д. Несортируемые колонки — enableSorting: false.
 */

const cadetHelper = createDataTableColumnHelper<Cadet>();

export const cadetColumns = cadetHelper.columns([
    cadetHelper.accessor('full_name', {header: 'ФИО'}),
    cadetHelper.accessor((row) => row.rank_display, {
        id: 'rank',
        header: 'Звание',
        cell: ({getValue}) => orDash(getValue()),
    }),
    cadetHelper.accessor('personnel_number', {
        header: 'Личный номер',
        cell: ({getValue}) => orDash(getValue()),
    }),
    cadetHelper.accessor((row) => row.group?.course ?? null, {
        id: 'group__course',
        header: 'Курс',
        cell: ({getValue}) => getValue() ?? '—',
    }),
    cadetHelper.accessor((row) => row.group?.name ?? null, {
        id: 'group__name',
        header: 'Группа',
        cell: ({getValue}) => getValue() ?? '—',
    }),
    cadetHelper.accessor('birth_date', {
        header: 'Дата рождения',
        cell: ({getValue}) => formatDate(getValue()),
    }),
    cadetHelper.accessor('phone', {
        header: 'Телефон',
        enableSorting: false,
        cell: ({getValue}) => orDash(getValue()),
    }),
]);

const employeeHelper = createDataTableColumnHelper<Employee>();

export const employeeColumns = employeeHelper.columns([
    employeeHelper.accessor('full_name', {header: 'ФИО'}),
    employeeHelper.accessor((row) => row.rank_display, {
        id: 'rank',
        header: 'Звание',
        cell: ({getValue}) => orDash(getValue()),
    }),
    employeeHelper.accessor('position', {
        header: 'Должность',
        cell: ({getValue}) => orDash(getValue()),
    }),
    employeeHelper.accessor('personnel_number', {
        header: 'Личный номер',
        cell: ({getValue}) => orDash(getValue()),
    }),
    employeeHelper.accessor('birth_date', {
        header: 'Дата рождения',
        cell: ({getValue}) => formatDate(getValue()),
    }),
    employeeHelper.accessor('phone', {
        header: 'Телефон',
        enableSorting: false,
        cell: ({getValue}) => orDash(getValue()),
    }),
]);

const workerHelper = createDataTableColumnHelper<Worker>();

export const workerColumns = workerHelper.columns([
    workerHelper.accessor('full_name', {header: 'ФИО'}),
    workerHelper.accessor('position', {
        header: 'Должность',
        cell: ({getValue}) => orDash(getValue()),
    }),
    workerHelper.accessor('birth_date', {
        header: 'Дата рождения',
        cell: ({getValue}) => formatDate(getValue()),
    }),
    workerHelper.accessor('phone', {
        header: 'Телефон',
        enableSorting: false,
        cell: ({getValue}) => orDash(getValue()),
    }),
    workerHelper.accessor('email', {
        header: 'Эл. почта',
        enableSorting: false,
        cell: ({getValue}) => orDash(getValue()),
    }),
]);
