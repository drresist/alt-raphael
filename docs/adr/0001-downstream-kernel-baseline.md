# ADR-0001. Downstream Linux 6.16.9 как опорное ядро

- Статус: принято
- Дата: 2026-12-22

## Контекст

Страница `xiaomi-raphael` в Nura Wiki помечена как archived и work-in-progress.
Пакет `linux-xiaomi-raphael` версии 6.16.9 собирается не из mainline:
[APKBUILD](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/linux-xiaomi-raphael/APKBUILD)
указывает `_repository="linux-downstream"` и commit
`1c2fe67fb1618b04732a1811c7a21d8ad3fabd31` (репозиторий qaz6750).
В той же вики поле `pmoskernel` говорит «Mainline 6.16.9», но `Mainline=no`;
источник истины здесь — APKBUILD.

Mainline Device Tree для raphael существует пока только как серия патчей
[v2 от 2025-11-04](https://lore.kernel.org/linux-devicetree/i6ifiolpf6uthh5cd2mfim4m3gfb6ljt4ozp4obbhv5iuekzkk@loegdnqjtpsr/T/).
В `torvalds/master` на 2026-12-22 (commit `c912c0c963de8cfd561de2f7711a06eb3a623f6c`)
файла `sm8150-xiaomi-raphael.dts` нет, в обсуждении есть замечания ревью.

## Решение

Для первой работающей версии использовать как опорное ядро downstream fork
6.16.9 на commit `1c2fe67fb1618b04732a1811c7a21d8ad3fabd31`, его конфигурацию
`config-xiaomi-raphael.aarch64` и его Device Tree. Конкретные исходники,
конфигурация и патчи фиксируются в `docs/sources.md` и в артефактах сборки.
Минимальные изменения допускаются только с записью причины и проверкой.

Mainline DTS — отдельный исследовательский трек. Он не является критерием
готовности v0.1 и не блокирует остальные этапы.

## Последствия

- Положительно: старт от существующего, хотя и архивного, порта с известным
  набором работающих и неработающих функций; не нужно с нуля писать драйверы.
- Отрицательно: технический долг и зависимость от форка; версия ядра и
  конфигурация могут не совпадать с политикой пакетов ALT.
- Принятие mainline DTS не означает автоматического перехода на mainline:
  переход потребует отдельного ADR и проверки функций на устройстве.

## Пересмотр

Решение пересматривается, если downstream-ядро не удаётся собрать в среде ALT,
оно не проходит минимальные проверки или mainline DTS принят в upstream и
подтверждён на устройстве.
