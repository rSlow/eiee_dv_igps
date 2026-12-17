import {Button, Group, Select, TextInput} from '@mantine/core';

import type {PersonnelOptions} from '@entities/personnel';

import {
    groupsForCourse,
    hasActiveFilters,
    type PersonnelCategory,
    type PersonnelFilters,
} from '../model/filters';

interface FiltersBarProps {
    category: PersonnelCategory;
    filters: PersonnelFilters;
    options: PersonnelOptions | undefined;
    onChange: (filters: PersonnelFilters) => void;
    onReset: () => void;
}

/** Панель фильтров личного состава: набор полей зависит от категории. */
export function FiltersBar({category, filters, options, onChange, onReset}: FiltersBarProps) {
    const ranks = options?.ranks ?? [];
    const genders = options?.genders ?? [];
    const courses = (options?.courses ?? []).map((course) => ({
        value: String(course.value),
        label: course.label,
    }));
    const groups = groupsForCourse(options?.groups ?? [], filters.course).map((group) => ({
        value: String(group.id),
        label: `${group.name} · ${group.course} курс`,
    }));

    return (
        <Group align="flex-end" gap="sm">
            <TextInput
                label="Поиск по ФИО"
                placeholder="Например, Иванов"
                value={filters.search}
                onChange={(event) => onChange({...filters, search: event.currentTarget.value})}
                w={240}
            />
            {category !== 'workers' ? (
                <Select
                    label="Звание"
                    placeholder="Все"
                    data={ranks}
                    value={filters.rank}
                    onChange={(value) => onChange({...filters, rank: value})}
                    clearable
                    w={200}
                />
            ) : null}
            <Select
                label="Пол"
                placeholder="Все"
                data={genders}
                value={filters.gender}
                onChange={(value) => onChange({...filters, gender: value})}
                clearable
                w={150}
            />
            {category === 'cadets' ? (
                <>
                    <Select
                        label="Курс"
                        placeholder="Все"
                        data={courses}
                        value={filters.course}
                        // при смене курса группа сбрасывается: могла быть с другого курса
                        onChange={(value) => onChange({...filters, course: value, group: null})}
                        clearable
                        w={140}
                    />
                    <Select
                        label="Группа"
                        placeholder="Все"
                        data={groups}
                        value={filters.group}
                        onChange={(value) => onChange({...filters, group: value})}
                        clearable
                        w={220}
                    />
                </>
            ) : null}
            {hasActiveFilters(filters) ? (
                <Button variant="subtle" onClick={onReset}>
                    Сбросить фильтры
                </Button>
            ) : null}
        </Group>
    );
}
