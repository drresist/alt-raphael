# ALT Mobile на Xiaomi Mi 9T Pro (raphael)

![ALT Mobile raphael](docs/images/banner.svg)

Цель проекта — нативный порт ALT Mobile 11.0 (p11) для Xiaomi Mi 9T Pro /
Redmi K20 Pro (`xiaomi-raphael`, Qualcomm SM8150): Linux работает на
аппаратном обеспечении смартфона без Android, виртуализации и chroot.

Это не замена Android и не готовый продукт для ежедневного использования.
Текущая загрузка — исследовательская: ядро и initramfs передаются в ОЗУ
через `fastboot boot`, rootfs размещён на UFS (`/dev/sda31`), графический
интерфейс — Phosh. Разделы загрузчика, `modem`, `persist`, `EFS` и другие
критические разделы не изменяются.

## Статус

На 2026-12-23 этапы 0–9 закрыты (этапы 1 и 5 остаются `partial` по
ADR-0002; этап 9 закрыт с оговорками). Этап 10 (P1–P3) — `partial`.

Подробно и с логами: [ROADMAP.md](ROADMAP.md),
[docs/hardware-support.md](docs/hardware-support.md) и отчёты в
`docs/reports/`.

### Что подтверждено на устройстве

- **Загрузка RAM** через `fastboot boot`, **UFS** (чтение),
  **экран** (`fb0`, 1080×2340), **touchscreen** (физическое касание,
  холодные старты), **USB** (gadget/CDC ACM, `usb0`), **SSH**,
  **зарядка** и **thermal control** (30-минутный smoke) — P0 `pass`
  этапа 8.
- **Phosh UI** на UFS-rootfs, 3/3 холодных старта, касания и свайпы,
  экранная клавиатура Stevia; P2/P3 не начаты.
- **Этап 10, P1**: Wi‑Fi, Bluetooth, GPU/Freedreno (GLES2) и battery
  status — `pass`; звук, яркость и кнопки — `partial`;
  firmware GPU/ADSP/modem/BT и userspace-пакеты добавлены в rootfs
  `/dev/sda31` с согласия владельца.

### Ограничения и открытые вопросы

- Этап 10 не закрыт: P1 `partial` (звук/UCM2, яркость/gamma,
  `KEY_VOLUMEUP`), P2 (modem/SIM/SMS/LTE/voice/GPS/suspend) и P3
  (камеры, fingerprint, NFC, сенсоры) — `untested`/`deferred`.
- Rootfs этапа 9/10 адаптирован in-place из официального образа ALT
  Mobile; полный повтор на нативном aarch64 и канонический `boot.img`
  пока не закрыты.
- Причина самопроизвольных выходов из загруженной системы (test5,
  boot1 этапа 9) не установлена.
- Живые операции вроде `unbind`/`bind` `slim-ngd` и `systemctl restart
  phosh` на работающей сессии небезопасны — см. отчёт этапа 10.

## Скриншоты

| | |
|---|---|
| ![Локскрин Phosh](docs/images/screen-lock.jpg) | ![Рабочий стол и приложения](docs/images/screen-apps.jpg) |
| Локскрин Phosh | Рабочий стол и список приложений |
| ![Настройки → Питание](docs/images/screen-settings.jpg) | ![Мобильные настройки → Композитор](docs/images/screen-composer.jpg) |
| Настройки → Питание | Мобильные настройки → Композитор (GLES2/Freedreno) |

Скриншоты сняты `grim` в Phosh-сессии на устройстве; исходные
артефакты лежат вне Git в `artifacts/`.

## Публичный репозиторий

- Проприетарная firmware, стоковые образы, дампы и полные наборы
  логов и скриншотов лежат вне Git в `artifacts/` (игнорируется
  `.gitignore`) и не должны публиковаться.
- В репозитории нет серийных номеров, IMEI, MAC-адресов, SSID и
  приватных ключей; в DTS используется только LAA-placeholder
  (`02:1a:7d:da:71:13`), в тестах — синтетические значения.
- Команды прошивки не входят в сборку, Makefile и CI.

## Структура репозитория

- `docs/` — архитектура, источники, риски, журнал исследований,
  матрица железа, методика тестов и отчёты `docs/reports/`.
- `docs/adr/` — принятые архитектурные решения; `docs/archive/` —
  исходная ревизия плана.
- `kernel/` — DTS (`raphael-ram.dts`, `raphael-p0.dts`,
  `raphael-p1.dts`), конфигурации и патчи ядра 6.16.9.
- `boot/`, `initramfs/` — shim, упаковка `boot.img` и initramfs.
- `rootfs/` — списки пакетов и подготовка консольного rootfs.
- `scripts/` — воспроизводимые скрипты этапов и валидаторы;
  `configs/` — манифесты и SHA256 закреплённых входов.
- `tests/` — автотесты без телефона и SDK.

## Документы

- [AGENTS.md](AGENTS.md) — правила работы и безопасности.
- [CHANGELOG.md](CHANGELOG.md) — журнал изменений.
- [docs/architecture.md](docs/architecture.md) — принятая архитектура.
- [docs/sources.md](docs/sources.md) — журнал источников и снимок версий.
- [docs/hardware-support.md](docs/hardware-support.md) — матрица
  поддержки железа.
- [docs/risks.md](docs/risks.md) — реестр рисков.
- [docs/test-methods.md](docs/test-methods.md) — методика P0-тестов.
- [docs/device-info.md](docs/device-info.md) и
  [docs/recovery.md](docs/recovery.md) — карточка телефона и возврат в
  OrangeFox.
- [docs/build-environment.md](docs/build-environment.md),
  [docs/kernel.md](docs/kernel.md), [docs/rootfs.md](docs/rootfs.md),
  [docs/boot-image.md](docs/boot-image.md) — сборка и образы.
- [docs/plan-review.md](docs/plan-review.md) — разбор исходного плана.
- [docs/adr/](docs/adr/) — архитектурные решения.
- [docs/nura-baseline.md](docs/nura-baseline.md) — архивный порт Nura.
- Отчёты: [этап 0](docs/reports/stage-0.md),
  [этап 1](docs/reports/stage-1.md),
  [этап 2](docs/reports/stage-2.md),
  [этап 3](docs/reports/stage-3.md),
  [этап 4](docs/reports/stage-4.md),
  [этап 5](docs/reports/stage-5.md),
  [этап 6](docs/reports/stage-6.md),
  [этап 7](docs/reports/stage-7.md),
  [этап 8](docs/reports/stage-8.md),
  [этап 9](docs/reports/stage-9.md),
  [этап 10](docs/reports/stage-10.md).

## Проверка

```sh
make validate
```

`make validate` проверяет документы, локальные ссылки, манифесты и
автотесты (Python 3). Цели подготовки и сборки перечислены в
`make help`. Автоматическая прошивка не входит в сборку; проверки на
физическом устройстве выполняются вручную по отчётам и
`docs/test-methods.md`.

## Лицензия

Исходный код и документация проекта лицензируются по GPL-2.0-or-later,
если в файле явно не указана другая лицензия. Сторонние материалы
сохраняют собственные лицензии. Проприетарная firmware и данные
устройства не должны попадать в репозиторий без проверки лицензии и
обезличивания.
