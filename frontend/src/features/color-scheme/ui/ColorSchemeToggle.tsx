import {ActionIcon, Tooltip, useComputedColorScheme, useMantineColorScheme} from '@mantine/core';
import {IconMoon, IconSun} from '@tabler/icons-react';

/**
 * Переключатель цветовой схемы (светлая ↔ тёмная) для шапки.
 *
 * Выбранное значение сохраняет менеджер схемы Mantine (`app/providers/colorScheme.ts`),
 * поэтому после перезагрузки страницы тема остаётся прежней.
 */
export function ColorSchemeToggle() {
    const {setColorScheme} = useMantineColorScheme();
    const computedColorScheme = useComputedColorScheme('light', {getInitialValueInEffect: true});
    const isDark = computedColorScheme === 'dark';

    return (
        <Tooltip label={isDark ? 'Светлая тема' : 'Тёмная тема'} withArrow>
            <ActionIcon
                variant="default"
                size="lg"
                aria-label={isDark ? 'Включить светлую тему' : 'Включить тёмную тему'}
                onClick={() => setColorScheme(isDark ? 'light' : 'dark')}
            >
                {isDark ? <IconSun size={18}/> : <IconMoon size={18}/>}
            </ActionIcon>
        </Tooltip>
    );
}
