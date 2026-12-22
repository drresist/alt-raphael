# Changelog

## [Unreleased] — 2026-12-22

### Added

- Разбор исходного плана: `docs/plan-review.md`.
- Журнал источников `docs/sources.md`, архитектура и реестр рисков.
- Архитектурные решения ADR-0001…ADR-0004.
- Базовые файлы репозитория: README, AGENTS, лицензия, `.gitignore`, Makefile.
- Проверка документации `make validate` и CI-workflow для неё.
- Отчёт по этапу 0: `docs/reports/stage-0.md`.
- Этап 1: `docs/build-environment.md`, отчёт `docs/reports/stage-1.md`,
  манифест `configs/stage1.json` и закоммиченные списки пакетов.
- Скрипты этапа 1: `scripts/stage1/fetch_inputs.py`,
  `scripts/stage1/provision_host.sh`, `scripts/stage1/build_def.sh`;
  цели `stage1-inputs`, `stage1-build`, `stage1-verify`,
  `kernel-toolchain-info`.
- Проверка `scripts/validate_stage1.py`: манифест и документация согласованы.
- Этап 4: `docs/kernel.md`, `configs/stage4.json`, `kernel/config/`,
  `kernel/raphael-ram.dts`, `kernel/patches/`,
  `scripts/stage4/{fetch_source.py,build_kernel.sh}`,
  `scripts/validate_stage4.py`, `tests/test_stage4.py` и цель
  `stage4-verify`.
- Этап 5: `docs/rootfs.md`, `configs/stage5.json`, `scripts/stage5/`,
  `scripts/validate_stage5.py`, `tests/test_stage5.py` и цель
  `stage5-verify`; минимальный консольный rootfs дошёл до multi-user
  в QEMU/HVF, статус `partial` по ADR-0002.
- Этап 6: `docs/boot-image.md`, `configs/stage6.json`, `boot/` (shim и
  v1/OMR1 упаковка), `initramfs/init`, `scripts/stage6/`,
  `scripts/validate_stage6.py`, `tests/test_stage6.py` и цель
  `stage6-verify`; собран `boot.img` 95879168 байт, проверены v1,
  OMR1, shim_host и QEMU/HVF сценарии.
- Этап 7: `docs/reports/stage-7.md`, `configs/stage7.json`,
  `scripts/validate_stage7.py`, `tests/test_stage7.py` и цель
  `stage7-verify`; ALT Mobile 11.0 загружен на raphael через slim-вариант
  RAM-образа, проверены systemd, USB-сеть, консоль и SSH, возврат в
  OrangeFox и совпадение SHA256 четырёх разделов.
- Этап 8: зафиксирована `docs/test-methods.md` — thermal zones и trip
  points из DTB, холодные старты, 30-минутная нагрузка, зарядка и критерии
  остановки до аппаратных проб.
- Этап 8: `docs/reports/stage-8.md` — первая промежуточная P0-диагностика
  образа `layout_variant=p0`; статусы обновлены в `docs/hardware-support.md`
  (UFS/чтение, USB и SSH `pass`; экран `partial`; touchscreen `fail` с
  root cause; зарядка и thermal `partial`).

### Changed

- ROADMAP переработан: этапы переупорядочены, добавлены зависимости,
  артефакты и измеримые критерии выхода.
- Этап baseline Nura/pmOS стал справочным, а не обязательным gate.
- Этап сборки разделён на кросс-компиляцию ядра и сборку userspace на aarch64.
- Метод первой загрузки и восстановления описан как проверяемый gate.
- Этап UI перенесён после P0 bring-up.
- Добавлены сквозные требования к источникам, CI, лицензиям и приватности.
- По итогам независимого ревью: добавлен gate контрольного восстановления,
  уточнены критерии P0/UI, единая шкала статусов, ограничения QEMU,
  SHA256 закреплённых файлов, проверка line-якорей и pin Actions по commit.

### Fixed

- Валидатор принимает BLAKE2b-512, сверяет списки RPM по SHA256. Добавлены
  тесты проверки среза и безопасной замены скачанного образа. Подготовка
  стенда включает `kpartx` и HTTPS.

- Удалено допущение, что для raphael доступна актуальная штатная конфигурация
  postmarketOS.
- Удалено допущение, что базовое ядро — mainline.

### Stage status

- 2026-12-23. Этап 8 — в работе: первая P0-диагностика на raphael
  (`layout_variant=p0`, загрузка в ОЗУ). Загрузка, чтение UFS, USB и SSH
  подтверждены логами; экран `partial`, touchscreen `fail` (нет
  `goodix_gt9886_cfg_f11.bin` при выключенной прошивке Goodix), зарядка и
  thermal `partial`. Запись в разделы не выполнялась, возврат в OrangeFox
  после запуска не делался; этап не закрыт.
  Отчёт — `docs/reports/stage-8.md`.

- 2026-12-22. Этап 7 закрыт: ALT Mobile 11.0 впервые загружен на raphael
  (slim-вариант RAM-образа из этапа 6, 49.1 МБ initramfs). Systemd вышел
  в multi-user, работают USB-консоль и SSH по link-local. После возврата
  в OrangeFox совпали SHA256 boot, dtbo, vbmeta, recovery. Канонический
  `boot.img` этапа 6 не запускался: его полный RAM-образ не помещается в
  найденную область памяти.

- 2026-12-22. Этап 6 закрыт для сборки: структура и поля `boot.img`
  совпали с manifest, QEMU-проверки (включая shim и USB ACM+ECM на
  dummy_hcd) прошли. На телефоне не запускалось.

- 2026-12-22. Этап 5 — `partial`: rootfs из 260 пакетов и 143 модулей
  дошёл до multi-user и login в QEMU/HVF, ELF/зависимости/пароли
  проверены. Нужен нативный Linux aarch64.

- 2026-12-22. Этап 4 закрыт для сборки: downstream 6.16.9 собран в полном
  и RAM-вариантах, DTB проверен, модули соответствуют ядру, две чистые
  сборки совпали. На устройстве не проверялось.

- 2026-12-22. На этапе 3 прошли проверка загрузки из RAM по пути A и
  контрольный возврат в OrangeFox с полной сверкой четырёх разделов.
  Добавлены диагностика без записи, тесты, ADR-0005 и отчёт.

- 2026-12-22. Закрыт справочный этап 2. Проверены 25 файлов и четыре
  контрольные суммы из рецептов. Разобраны DTB, риски записи в Goodix,
  конфликт USB-функций и ограничения сведений о зарядке.
- 2026-12-22: этап 0 закрыт; этап 1 — `partial`: сборка и приглашение входа
  подтверждены в QEMU/HVF (Linux aarch64-гость), нужен повтор на нативном
  Linux aarch64 по ADR-0002.
