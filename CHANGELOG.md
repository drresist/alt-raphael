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

- 2026-12-22: этап 0 закрыт; этап 1 — `partial`: сборка и приглашение входа
  подтверждены в QEMU/HVF (Linux aarch64-гость), нужен повтор на нативном
  Linux aarch64 по ADR-0002.
