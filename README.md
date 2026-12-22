# ALT Mobile на Xiaomi Mi 9T Pro (raphael)

Цель проекта — нативный порт ALT Mobile для Xiaomi Mi 9T Pro / Redmi K20 Pro
(`xiaomi-raphael`, Qualcomm SM8150): Linux работает на аппаратном обеспечении
смартфона без Android, виртуализации и chroot.

## Статус

Этапы 0 и 2 закрыты 2026-12-22. Этап 1 — `partial`: в Linux aarch64-госте под
QEMU/HVF (Apple M1) собран `alt-mobile-phosh-def` из закреплённых входов и
загружен до приглашения входа; пакетный состав совпал с официальным образом
11.0. Для приёмки по ADR-0002 нужен повтор на нативном Linux aarch64-хосте.
Устройство не прошивалось и не изменялось. Ни один компонент не считается
работающим без результата теста на устройстве.

## Документы

- [ROADMAP.md](ROADMAP.md) — пересмотренный план, ревизия 2.
- [docs/plan-review.md](docs/plan-review.md) — разбор исходного плана и
  обоснование изменений.
- [docs/sources.md](docs/sources.md) — журнал источников и снимок версий.
- [docs/architecture.md](docs/architecture.md) — принятая архитектура.
- [docs/research.md](docs/research.md) — текущее состояние исследования.
- [docs/hardware-support.md](docs/hardware-support.md) — предварительная
  матрица поддержки железа.
- [docs/risks.md](docs/risks.md) — реестр рисков и способов их снижения.
- [docs/adr/](docs/adr/) — архитектурные решения.
- [docs/reports/stage-0.md](docs/reports/stage-0.md) — отчёт по этапу 0.
- [docs/build-environment.md](docs/build-environment.md) — среда сборки и
  закреплённые входы этапа 1.
- [docs/reports/stage-1.md](docs/reports/stage-1.md) — отчёт по этапу 1.
- [Архивный порт Nura](docs/nura-baseline.md) и [отчёт по этапу 2](docs/reports/stage-2.md).

## Проверка

```sh
make validate
```

Цели подготовки и сборки перечислены в `make help`. Автоматическая
прошивка не входит в сборку.

## Лицензия

Исходный код и документация проекта лицензируются по
GPL-2.0-or-later, если в файле явно не указана другая лицензия. Сторонние
материалы сохраняют собственные лицензии. Проприетарная firmware и данные
устройства не должны попадать в репозиторий без проверки лицензии и
обезличивания.
