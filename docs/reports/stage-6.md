# Отчёт по этапу 6 — initramfs и загрузочный образ

Дата проверки — 2026-12-22. Критерий выхода выполнен для сборки:
поля и размеры `boot.img` совпали с manifest, структура v1 и OMR1
проверена. Образ на телефоне не запускался.

## 1. Что сделано

- Собран initramfs ALT: rootfs этапа 5 плюс `initramfs/init` и
  char-узлы `dev/console`/`dev/null`. Init монтирует pseudo-FS, печатает
  диагностику, настраивает configfs USB ACM+ECM, даёт rescue-shell и
  запускает systemd из RAM. Отдельно реализована ветка поиска блочного
  root (`root=`, `LABEL=`, `UUID=`, перебор `/sys/class/block`) и
  `switch_root`.
- Собран маленький busybox-initramfs для проверки ветки поиска root.
- Адаптирован цепной загрузчик shim из omaxiaomi9t под
  `6.16.9-alt-ram` (`RAPHAEL_BIG_IMAGE`): stub на `+0x800000`, DTB на
  `+0x900000`. Собран `boot.img` v1 с OMR1-ramdisk и SoC DTB для ABL.
- Добавлены `boot/bootimg.py` (разбор/сборка v1), `boot/ramdisk.py`
  (OMR1), `scripts/stage6/build_boot.py`,
  `scripts/stage6/build_initramfs.sh`,
  `scripts/stage6/build_rootsearch_initramfs.sh`,
  `scripts/stage6/fix_cpio_devices.py`, `tests/shim_host.c`,
  `scripts/validate_stage6.py`, `tests/test_stage6.py`,
  `configs/stage6.json`, [docs/boot-image.md](../boot-image.md).
- Проверены: `shim_host` на aarch64, QEMU/HVF с прямым запуском
  `6.16.9-alt-ram`, QEMU с тем же образом через shim (на QEMU `virt` DTB),
  QEMU с busybox initramfs + virtio rootfs, QEMU с `dummy_hcd` для
  configfs USB ACM+ECM.

## 2. Какие исходники изучены

- Заводской boot v1 / deviceinfo: [device-info.md](../device-info.md),
  источники S24–S31; разбор заголовка подтверждает v1, page 4096,
  kernel `0x8000`, tags `0x100`, непустой ramdisk `0x01000000`.
- omaxiaomi9t `device/raphael/shim.S`, `image.py`, `tests/shim_host.c`,
  commit `502241359027a11fd5a020a2d6d5809f8b61a11e` (S29) — MIT;
  shim адаптирован, оригинальные функции и ограничения сохранены.
- `qaz6750/linux-downstream` 6.16.9, commit
  `1c2fe67fb1618b04732a1811c7a21d8ad3fabd31` — `Image` и
  `raphael-ram.dtb` этапа 4; rootfs — этап 5.

## 3. Какие файлы созданы или изменены

Добавлены `boot/shim.S`, `boot/bootimg.py`, `boot/ramdisk.py`,
`initramfs/init`, `scripts/stage6/*`, `tests/shim_host.c`,
`tests/test_stage6.py`, `scripts/validate_stage6.py`,
`configs/stage6.json`, `docs/boot-image.md` и этот отчёт.
Обновлены `Makefile`, `ROADMAP.md`, `CHANGELOG.md`, `README.md`,
`scripts/validate_docs.py`, `docs/sources.md`.
Артефакты и логи лежат в `artifacts/stage6/` вне Git.

## 4. Какие команды выполнены

```sh
scripts/stage6/build_initramfs.sh \
  artifacts/stage5/rootfs.tar.zst artifacts/stage6/initramfs.cpio.zst
scripts/stage6/build_rootsearch_initramfs.sh \
  /path/to/busybox artifacts/stage6/root-search-initramfs.cpio.zst
python3 scripts/stage6/build_boot.py \
  --soc-dtb /path/to/factory/base-0.dtb --out artifacts/stage6
python3 scripts/validate_stage6.py
make validate
```

На VM: gcc-сборка `shim_host`, прогон `stage`/`apply`/`walk`/`choose_base`.
В QEMU/HVF: прямой запуск `Image` + initramfs; shim с `virt` DTB;
busybox initramfs с virtio-диском; тестовое ядро с `dummy_hcd`.
Шапки — в [boot-image.md](../boot-image.md).

## 5. Какие тесты пройдены и их результат

- `bootimg.unpack_header` проверил `boot.img`: v1, header 1648,
  page 4096, kernel 502695, ramdisk 95370448, used 95879168, ID
  `5c4724a2…`; OMR1-части побайтно равны исходным `Image`, DTB и
  initramfs.
- `shim_host`: `SHIM PASS` для FDT, ядра, DTB, initrd-полей и отказов.
- QEMU без shim: `Linux 6.16.9-alt-ram`, initramfs-диагностика,
  `Reached target multi-user.target`.
- QEMU через shim: тот же результат после переноса ядра/DTB и
  подмены `linux,initrd-*`.
- QEMU root-search: найден `/dev/vda`, смонтирован `/sysroot`,
  `switch_root`, multi-user.
- QEMU с `dummy_hcd`: привязан `dummy_udc.0`, `usb0` —
  `169.254.42.1/24`, `/dev/ttyGS0`, multi-user.
- QEMU с `altraphael.rescue=1`: после отказа UDC получен rescue-shell на
  `/dev/console`; проверка через serial прошла (`RESCUE_OK`).
- `boot.img` 95879168 < 134217728 байт раздела boot; `make validate` — OK
  (35 тестов).

## 6. Какие проблемы обнаружены

- В QEMU без USB-контроллера init честно ждёт UDC 20 с; для проверки
  реальной configfs-логики понадобилось тестовое ядро с `dummy_hcd`.
- Vconsole-сервис в QEMU падает при `-display none` (как на этапе 5);
  multi-user и консоль это не блокирует.
- Нельзя проверить настоящий ABL/DTBO и DWC3 на QEMU; это остаётся
  задачей этапа 7. `hardware_boot_tested` в manifest — `false`.
- `boot.img` содержит rootfs в RAM (около 1.4 ГиБ после распаковки);
  путь A рассчитан на 6 ГиБ устройство и ограничение
  `max-download-size=805306368`. Запись в раздел не выполняется.

## 7. Какие решения приняты

- Использовать проверенную схему shim из omaxiaomi9t: ABL получает
  SoC DTB с board-id 40/0, shim переносит ядро/DTB/initrd.
- Для `image_size=0x7f0000` подняты смещения (`0x800000`/ `0x900000`)
  и добавлен `RAPHAEL_BIG_IMAGE`; small-путь сохранён.
- Основной `boot.img` — путь A: initramfs с rootfs ALT в RAM, без
  блочного слоя. Root-search initramfs — отдельная проверочная ветка.

## 8. Что требуется от пользователя

Сейчас — ничего. Для этапа 7 нужен явный выбор: запускать конкретный
`boot.img` (SHA256
`0b7f7e6770f89ca28f001d8883b147721c35ace92b32e65aee9ce4b71059ca09`)
через `fastboot boot` на подключённом raphael с возможным ручным
возвратом в OrangeFox. Без такого согласия телефон не трогается.

## 9. Следующий этап и его критерий выхода

Этап 7 — первая загрузка ALT на raphael: проверить SHA256 и бэкапы,
согласованно загрузить образ, получить диагностику, проверить
монтирование rootfs/systemd/USB/SSH и при неудаче вернуть OrangeFox.
Критерий — ALT загружается и доступен через SSH или консоль; устройство
восстановимо. Текущие проверки — только QEMU/HVF и не считаются
доказательством для устройства.
