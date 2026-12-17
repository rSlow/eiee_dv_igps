import {keepPreviousData} from '@tanstack/react-query';

import {$api} from '@shared/api';
import type {components} from '@shared/types/api';

export type Cadet = components['schemas']['CadetOut'];
export type Employee = components['schemas']['EmployeeOut'];
export type Worker = components['schemas']['WorkerOut'];
export type Group = components['schemas']['GroupOut'];
export type PersonnelOptions = components['schemas']['OptionsOut'];

/** Параметры списков личного состава (query-параметры API). */
export interface PersonListParams {
    page?: number;
    page_size?: number;
    ordering?: string;
    search?: string;
    rank?: string;
    gender?: string;
}

/** Доп. фильтры курсантов: группа и курс (курс — свойство группы). */
export interface CadetListParams extends PersonListParams {
    group?: number;
    course?: number;
}

/** Справочники для фильтров страницы «Личный состав». */
export function personnelOptionsQueryOptions() {
    return $api.queryOptions('get', '/api/personnel/options', {}, {staleTime: 5 * 60 * 1000});
}

/** Справочники фильтров (пол, звания, курсы, группы); кешируются на 5 минут. */
export function usePersonnelOptions() {
    return $api.useQuery('get', '/api/personnel/options', {}, {staleTime: 5 * 60 * 1000});
}

/** Параметры запроса списка курсантов — для `prefetch` в реестре страниц. */
export function cadetsQueryOptions(params: CadetListParams) {
    return $api.queryOptions('get', '/api/personnel/cadets', {params: {query: params}});
}

/** Параметры запроса списка сотрудников — для `prefetch` в реестре страниц. */
export function employeesQueryOptions(params: PersonListParams) {
    return $api.queryOptions('get', '/api/personnel/employees', {params: {query: params}});
}

/** Параметры запроса списка работников — для `prefetch` в реестре страниц. */
export function workersQueryOptions(params: PersonListParams) {
    return $api.queryOptions('get', '/api/personnel/workers', {params: {query: params}});
}

/** Список курсантов (серверные фильтры/сортировка/пагинация). */
export function useCadets(params: CadetListParams) {
    return $api.useQuery(
        'get',
        '/api/personnel/cadets',
        {params: {query: params}},
        {placeholderData: keepPreviousData},
    );
}

/** Список сотрудников. */
export function useEmployees(params: PersonListParams) {
    return $api.useQuery(
        'get',
        '/api/personnel/employees',
        {params: {query: params}},
        {placeholderData: keepPreviousData},
    );
}

/** Список работников. */
export function useWorkers(params: PersonListParams) {
    return $api.useQuery(
        'get',
        '/api/personnel/workers',
        {params: {query: params}},
        {placeholderData: keepPreviousData},
    );
}
