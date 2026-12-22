# ALT Mobile на Xiaomi Mi 9T Pro (raphael)

Цель проекта — нативный порт ALT Mobile для Xiaomi Mi 9T Pro / Redmi K20 Pro
(`xiaomi-raphael`, Qualcomm SM8150): Linux работает на аппаратном обеспечении
смартфона без Android, виртуализации и chroot.

## Статус

Подтверждена временная загрузка на raphael. 22 декабря 2026 года
диагностический Linux 7.0 из ОЗУ ответил по USB. После возврата в
OrangeFox совпали все четыре контрольные суммы. [Отчёт](docs/reports/stage-3.md).
Запуск ALT и работа Phosh на телефоне пока не проверены.

Этапы 0, 2, 4 и 6 закрыты. На этапе 1 профиль ALT Mobile 11.0 `def` собран
в QEMU/HVF на M1. Состав 1716 пакетов совпал с официальным образом.
Для приёмки нужен повтор на нативном Linux aarch64. Путь A выбран для
пробы из RAM. Прошивка, загрузка Android и стирание данных исключены.
На этапе 4 собраны полный и RAM-варианты ядра 6.16.9, DTB и модули;
это проверка сборки, а не запуск на телефоне. См. [docs/kernel.md](docs/kernel.md).
На этапе 5 минимальный консольный ALT rootfs дошёл до multi-user в
QEMU/HVF; статус `partial` до повтора на нативном aarch64. См.
[docs/rootfs.md](docs/rootfs.md).
На этапе 6 собран `boot.img` v1 с initramfs и shim; его структура и
поля проверены, но на телефоне образ не запускался. См.
[docs/boot-image.md](docs/boot-image.md).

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
- [docs/kernel.md](docs/kernel.md) — собранное ядро 6.16.9, DTB и модули.
- [docs/rootfs.md](docs/rootfs.md) — минимальный консольный rootfs и QEMU-проверка.
- [docs/boot-image.md](docs/boot-image.md) — initramfs, shim и `boot.img` v1.
- [docs/reports/stage-1.md](docs/reports/stage-1.md) — отчёт по этапу 1.
- [Архивный порт Nura](docs/nura-baseline.md) и [отчёт по этапу 2](docs/reports/stage-2.md).
- [Карточка телефона](docs/device-info.md) и [возврат в OrangeFox](docs/recovery.md).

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
