# Отчёт по этапу 4 — ядро и Device Tree

Дата проверки — 2026-12-22. Статус этапа — критерий выхода для сборки
выполнен; на устройстве ядро и DTB не проверялись.

## 1. Что сделано

- Скачан и сверен по SHA512 закреплённый архив
  `qaz6750/linux-downstream` 6.16.9, commit
  `1c2fe67fb1618b04732a1811c7a21d8ad3fabd31`.
- К конфигурации Nura `config-xiaomi-raphael.aarch64` применён
  [full.config](../../kernel/config/full.config); собран полный вариант
  `6.16.9-alt-raphael` с 143 модулями, UFS и модулями для будущей
  RPM-упаковки.
- Собрана самостоятельная минимальная конфигурация
  [ram.config](../../kernel/config/ram.config) без блочного слоя и модулей:
  `6.16.9-alt-ram`.
- Собраны board DTB из downstream-источника и оверлей
  [raphael-ram.dts](../../kernel/raphael-ram.dts) с фактическими банками
  памяти, резервами и отключёнными периферийными узлами.
- Добавлены [docs/kernel.md](../kernel.md),
  [configs/stage4.json](../../configs/stage4.json),
  `scripts/stage4/fetch_source.py`, `scripts/stage4/build_kernel.sh`,
  `scripts/validate_stage4.py`, `tests/test_stage4.py` и патч
  [0001-arm64-dts-qcom-add-raphael-ram-dtb.patch](../../kernel/patches/0001-arm64-dts-qcom-add-raphael-ram-dtb.patch).
- Две чистые сборки дали побайтно одинаковые `Image`, `Image.gz`, DTB,
  `.config` и содержимое модулей.

## 2. Какие исходники изучены

Журнал — [docs/sources.md](../sources.md), строки S04, S05 и S23:

- [linux-xiaomi-raphael APKBUILD](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/linux-xiaomi-raphael/APKBUILD)
  — версия 6.16.9, `_repository=linux-downstream`, commit;
- [qaz6750/linux-downstream](https://github.com/qaz6750/linux-downstream/tree/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31)
  и его `config-xiaomi-raphael.aarch64`;
- [sm8150-xiaomi-raphael.dts](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/arch/arm64/boot/dts/qcom/sm8150-xiaomi-raphael.dts),
  `sm8150.dtsi` и `raphael_defconfig` (хеши сверены с
  [configs/nura-baseline.json](../../configs/nura-baseline.json));
- [карточка устройства](../device-info.md) — банки памяти и резервы XBL.

## 3. Какие файлы созданы или изменены

Добавлены `docs/kernel.md`, этот отчёт, `configs/stage4.json`,
`scripts/stage4/fetch_source.py`, `scripts/stage4/build_kernel.sh`,
`scripts/validate_stage4.py`, `tests/test_stage4.py`,
`kernel/config/full.config`, `kernel/config/ram.config`,
`kernel/config/qemu-test.config`, `kernel/raphael-ram.dts` и
`kernel/patches/0001-arm64-dts-qcom-add-raphael-ram-dtb.patch`.
Обновлены `Makefile`, `ROADMAP.md`, `CHANGELOG.md`, `README.md`,
`docs/sources.md` и список обязательных файлов валидатора.

Бинарные артефакты и полные логи лежат в `artifacts/stage4/` вне Git;
SHA256 всех файлов записаны в `configs/stage4.json`.

## 4. Какие команды выполнены

```sh
python3 scripts/stage4/fetch_source.py          # в стенде использовано --url зеркала
STAGE4_SRC=~/raphael/src \
STAGE4_NURA_CONFIG=~/raphael/ports/artifacts/nura-refs/config \
STAGE4_OUT=~/raphael/kbuild JOBS=4 \
  bash scripts/stage4/build_kernel.sh
make -C src ARCH=arm64 O=... kernelrelease
make -C src ARCH=arm64 O=... modules_install INSTALL_MOD_PATH=...
make stage4-verify
make validate
```

В хост-репозитории после копирования артефактов:
`shasum -a 256 artifacts/stage4/...`, `python3 -m unittest`.

## 5. Какие тесты пройдены и их результат

- `make kernelversion` — `6.16.9`; после сборки `make kernelrelease` —
  `6.16.9-alt-raphael` и `6.16.9-alt-ram`.
- `dtc -I dtb -O dts` для `raphael-ram.dtb` и исходного board DTB —
  по 27 одинаковых предупреждений upstream DTS, новых нет.
- `readelf -h vmlinux` — ELF64 AArch64; `file Image` — ARM64 kernel Image.
- 143 модуля: общий vermagic `6.16.9-alt-raphael SMP mod_unload aarch64`;
  `depmod -b` завершился с кодом 0; `WARNING: modpost` — 0.
- Компилятор выдал 16 предупреждений (Goodix/`qcom_fg.c`) — это
  downstream-код; ещё 9 строк — ожидаемые Kconfig-override от фрагмента.
- Две чистые сборки из архива: SHA256 всех `Image`, `Image.gz`, DTB,
  `.config` совпали; нормализованный архив модулей тоже совпал
  (`3ce629f5…`).
- `make stage4-verify` и `make validate` — OK (новые тесты включены).

## 6. Какие проблемы обнаружены

- Прямая загрузка архива с GitHub шла медленно и один раз оборвалась;
  архив перекачан через зеркало, SHA512 совпал с APKBUILD. Это не меняет
  закреплённый источник.
- Без фиксированного `KBUILD_BUILD_TIMESTAMP` сборка не была бы
  воспроизводимой; после закрепления времени и пользователя две чистые
  сборки совпали.
- Исходный DTS даёт 27 предупреждений `dtc` в основном дереве, не в
  оверлее; исправление upstream DTS не входило в задачу.
- В собранном JSON/логе не найдено секретов и серийных номеров.

## 7. Какие решения приняты

Архитектурных изменений нет: действуют ADR-0001 (downstream 6.16.9) и
ADR-0002 (для ядра допустима кросс-компиляция). Разделение на полный и
RAM-вариант — практическое решение этапа, описано в
[docs/kernel.md](../kernel.md). `qemu-test.config` не входит в образы
телефона и нужен только для проверки rootfs.

## 8. Что требуется от пользователя

Для этапа 4 — ничего. Устройство не использовалось. Для любой следующей
пробе на телефоне нужно отдельное явное согласие на конкретный образ и
хеш по ADR-0005.

## 9. Следующий этап и его критерий выхода

Этап 5 — минимальный консольный rootfs ALT Mobile: systemd доходит до
multi-user в тестовой среде, проверки зависимостей и целостности
проходят, дефолтных паролей и ключей нет. Результат в QEMU/HVF остаётся
экспериментальным fallback по ADR-0002 до повтора на нативном Linux
aarch64.
