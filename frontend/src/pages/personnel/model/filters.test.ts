import {describe, expect, it} from 'vitest';

import {buildListParams, EMPTY_FILTERS, groupsForCourse, hasActiveFilters} from './filters';

describe('фильтры личного состава', () => {
    it('пустые фильтры не попадают в параметры запроса', () => {
        expect(buildListParams(EMPTY_FILTERS, {page: 1, pageSize: 50})).toEqual({
            page: 1,
            page_size: 50,
        });
    });

    it('заполненные фильтры и сортировка превращаются в query-параметры', () => {
        expect(
            buildListParams(
                {search: '  Иванов ', rank: 'captain', gender: 'male', course: '2', group: '7'},
                {page: 3, pageSize: 25, ordering: '-full_name'},
            ),
        ).toEqual({
            page: 3,
            page_size: 25,
            ordering: '-full_name',
            search: 'Иванов',
            rank: 'captain',
            gender: 'male',
            course: 2,
            group: 7,
        });
    });

    it('пробелы в поиске не считаются активным фильтром', () => {
        expect(hasActiveFilters({...EMPTY_FILTERS, search: '   '})).toBe(false);
        expect(hasActiveFilters({...EMPTY_FILTERS, rank: 'captain'})).toBe(true);
    });

    it('группы фильтруются по выбранному курсу', () => {
        const groups = [
            {id: 1, name: 'Т-11', course: 1},
            {id: 2, name: 'Т-21', course: 2},
            {id: 3, name: 'Т-12', course: 1},
        ];

        expect(groupsForCourse(groups, null).map((group) => group.id)).toEqual([1, 2, 3]);
        expect(groupsForCourse(groups, '1').map((group) => group.id)).toEqual([1, 3]);
        expect(groupsForCourse(groups, '4')).toEqual([]);
    });
});
