import {ActionIcon, Popover, SegmentedControl, Stack, Switch, Text} from '@mantine/core';
import {IconAccessible} from '@tabler/icons-react';

import {
    type A11yContrast,
    type A11yFontSize,
    useA11yStore,
} from '../model/a11yStore';

const FONT_SIZE_DATA = [
    {label: 'Обычный', value: 'normal'},
    {label: 'Крупный', value: 'large'},
    {label: 'Очень крупный', value: 'xlarge'},
];

const CONTRAST_DATA = [
    {label: 'Чёрным по белому', value: 'bw'},
    {label: 'Белым по чёрному', value: 'wb'},
];

/**
 * Версия сайта для слабовидящих: включение режима, размер шрифта и контраст.
 * Настройки хранятся в localStorage (ключ `eiee.a11y`) и применяются к `<html>`
 * через `A11ySync`; контрастная схема задаёт цветовую схему Mantine в `AppProviders`.
 */
export function AccessibilityToggle() {
    const enabled = useA11yStore((state) => state.enabled);
    const fontSize = useA11yStore((state) => state.fontSize);
    const contrast = useA11yStore((state) => state.contrast);
    const setEnabled = useA11yStore((state) => state.setEnabled);
    const setFontSize = useA11yStore((state) => state.setFontSize);
    const setContrast = useA11yStore((state) => state.setContrast);

    return (
        // hideDetached={false} — как у меню пользователя: иначе в шапке AppShell
        // на мобильных дропдаун после переоткрытия может остаться скрытым
        <Popover position="bottom-end" withArrow hideDetached={false} width={260}>
            <Popover.Target>
                <ActionIcon
                    variant={enabled ? 'filled' : 'default'}
                    size="lg"
                    aria-label="Версия для слабовидящих"
                    aria-pressed={enabled}
                >
                    <IconAccessible size={18}/>
                </ActionIcon>
            </Popover.Target>

            <Popover.Dropdown>
                <Stack gap="sm">
                    <Switch
                        label="Версия для слабовидящих"
                        checked={enabled}
                        onChange={(event) => setEnabled(event.currentTarget.checked)}
                    />

                    {enabled ? (
                        <>
                            <Stack gap={4}>
                                <Text size="sm" fw={500}>
                                    Размер шрифта
                                </Text>
                                <SegmentedControl
                                    size="xs"
                                    fullWidth
                                    data={FONT_SIZE_DATA}
                                    value={fontSize}
                                    onChange={(value) => setFontSize(value as A11yFontSize)}
                                />
                            </Stack>

                            <Stack gap={4}>
                                <Text size="sm" fw={500}>
                                    Цвета
                                </Text>
                                <SegmentedControl
                                    size="xs"
                                    fullWidth
                                    orientation="vertical"
                                    data={CONTRAST_DATA}
                                    value={contrast}
                                    onChange={(value) => setContrast(value as A11yContrast)}
                                />
                            </Stack>
                        </>
                    ) : null}
                </Stack>
            </Popover.Dropdown>
        </Popover>
    );
}
