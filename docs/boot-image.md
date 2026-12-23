# Initramfs и загрузочный образ raphael

Дата проверки: 2026-12-22. Критерий выхода этапа 6 выполнен для сборки:
структура `boot.img` разобрана и поля совпали с
[configs/stage6.json](../configs/stage6.json). На телефоне образ не
запускался; для любого следующего запуска нужно отдельное согласие на
конкретный SHA256 (ADR-0005).

## Путь A: временная загрузка из RAM

Образ устроен по проверенной на этапе 3 схеме: ABL получает совместимый
SoC DTB из заводского SM8150 v2 `base-0.dtb` (SHA256
`2a1ec87b98bf1c63f6f0a0fc3c5755b5503a701fb3b69184613069bb06d58db4`),
у которого заменён только `qcom,board-id` с `0,0` на `40,0`. Полученный
DTB (SHA256
`7af5f3c5804fcf912c25abbff08f4b82ee013174b44d7baf9916b3a55209665e`)
проверен по `qcom,msm-id` 339/0x20000. Файл проприетарный и в Git не
входит; в манифесте только хеши.

В boot v1 «kernel» — контейнер Qualcomm `UNCOMPRESSED_IMG`: длина shim,
shim и SoC DTB. Shim из
[boot/shim.S](../boot/shim.S) (MIT, адаптирован из omaxiaomi9t, commit
`50224135…`) получает управление от ABL, копирует настоящее ядро
`Image` в свободное окно (`choose_base`), переносит raphael DTB на
`+0x900000`, подменяет `linux,initrd-start/end` и передаёт управление
ядру. Для `6.16.9-alt-ram` (`image_size` 0x7f0000) добавлен режим
`RAPHAEL_BIG_IMAGE`: entry-stub на `+0x800000`, DTB на `+0x900000`.
Окно 0xa00000 вмещает оба. Это единственная правка shim; проверка на
хосте прошла через `tests/shim_host.c` (FDT, копирование ядра/DTB,
initrd-поля и отрицательные случаи).

«ramdisk» — контейнер OMR1: 32-байтный заголовок, ядро, DTB и
initramfs с 8-байтным выравниванием. Shim читает именно этот
заголовок. Важно: **не путать** OMR1 с Android ramdisk.

## Заголовок boot v1

| Поле | Значение |
|---|---:|
| `header_version` / `header_size` | 1 / 1648 |
| `page_size` | 4096 |
| `kernel_addr` | 0x8000 |
| `ramdisk_addr` | 0x01000000 |
| `tags_addr` | 0x100 |
| `kernel_size` | 502695 |
| `ramdisk_size` | 95370448 |
| `used` (размер файла) | 95879168 |
| `os_version` | 0 |
| `id_sha1` | `5c4724a29d2f51239d65883f69ec0a43719b9590` |

`boot.img` занимает 95879168 байт (< 134217728 байт раздела boot),
значит помещается и в раздел. Выбранный путь всё равно A —
однократная `fastboot boot` после согласия, без записи разделов.

Cmdline полностью повторяет проверенный baseline этапа 3:
`console=tty0 consoleblank=0 fbcon=font:TER16x32 rdinit=/init panic=0
clk_ignore_unused pd_ignore_unused regulator_ignore_unused cpuidle.off=1
deferred_probe_timeout=8`. При запуске через shim итоговым DTB является
`raphael-ram.dtb`, в его `/chosen` те же
`bootargs`.

Проверка выполнена собственным `boot/bootimg.py` — аналогом
`unpack_bootimg` без Android SDK: проверяются magic, v1-поля,
страничное выравнивание, нулевые second/recovery_dtbo, размер и SHA1 ID;
затем OMR1 разбирается и побайтно сравнивается с исходными `Image`,
DTB и initramfs.

## Initramfs

Основной initramfs для пути A: `initramfs/init` добавлен в корневой
rootfs этапа 5 (тот же rootfs.tar.zst), плюс узлы `dev/console` (5:1) и
`dev/null` (1:3). Init:

1. монтирует proc/sys/devtmpfs/devpts/run/configfs;
2. печатает диагностику (ядро, cmdline, память, block devices, UDC);
3. через configfs создаёт gadget ACM + ECM (`0525:a4a7`), ждёт UDC до
   20 с и назначает `usb0` адрес `169.254.42.1/24`;
4. при `altraphael.rescue=1` или ошибке даёт rescue-shell на
   `/dev/ttyGS0` (или `/dev/console`);
5. при наличии rootfs в initramfs (путь A) запускает
   `/usr/lib/systemd/systemd`.

Если rootfs в initramfs нет, тот же init ищет блочный root: `root=` из
cmdline, `LABEL=`/`UUID=` через blkid, иначе перебирает `/sys/class/block`.
Найденный root монтируется в `/sysroot`, затем `switch_root` в systemd.
Для этой ветки собран маленький busybox-initramfs
`root-search-initramfs.cpio.zst` (764020 байт в сжатом виде).

USB-часть проверена в QEMU с тестовым ядром, содержащим `dummy_hcd`:
init увидел `dummy_udc.0`, привязал gadget, получил `/dev/ttyGS0` и
`usb0` с назначенным адресом, после чего systemd дошёл до multi-user.
Это проверка configfs-логики, не проверка DWC3 на телефоне.

## Сборка

```sh
# На Linux aarch64 (каталог artifacts/stage6 уже содержит initramfs):
bash scripts/stage6/build_initramfs.sh \
  artifacts/stage5/rootfs.tar.zst artifacts/stage6/initramfs.cpio.zst
bash scripts/stage6/build_rootsearch_initramfs.sh \
  /path/to/busybox artifacts/stage6/root-search-initramfs.cpio.zst

# Сборка boot.img (на macOS с aarch64-linux-gnu clang или Linux aarch64):
python3 scripts/stage6/build_boot.py \
  --soc-dtb /path/to/factory/base-0.dtb \
  --out artifacts/stage6
```

`build_boot.py` собирает shim из `boot/shim.S`, проверяет factory SoC по
SHA256, собирает OMR1 и boot v1, пишет `manifest.json` и `SHA256SUMS`.
Исходники: `boot/bootimg.py`, `boot/ramdisk.py`,
`scripts/stage6/build_boot.py`, `initramfs/init`,
`scripts/stage6/build_initramfs.sh`,
`scripts/stage6/build_rootsearch_initramfs.sh`,
`scripts/stage6/fix_cpio_devices.py`, `tests/shim_host.c`.

## Проверки и ограничения

- `scripts/validate_stage6.py`: поля boot v1, ID, размеры, OMR1-части и
  совпадение SHA256 с `configs/stage6.json`.
- `tests/shim_host.c` на aarch64: `SHIM PASS` для FDT, ядра, DTB,
  initrd-полей и отказов.
- QEMU/HVF: прямой запуск `6.16.9-alt-ram` с initramfs — multi-user;
  отдельный запуск с `altraphael.rescue=1` дал rescue-shell на
  `/dev/console` (источник — ttyAMA0);
  тот же образ через shim с подменённым на QEMU `virt` DTB — multi-user
  (проверяется тракт shim, не прошивочный DTB); busybox-initramfs с
  virtio-диском `rootfs.img` — найден root, `switch_root` и multi-user;
  отдельный прогон с `dummy_hcd` — USB ACM+ECM.
- На этапе 7 на устройстве прошёл slim-вариант этого же ядра, DTB и shim
  (49.1 МБ initramfs); подробности — в
  [отчёте этапа 7](reports/stage-7.md). Этот точный `boot.img` этапа 6
  не запускался: его полный RAM-образ не помещается в область под
  `0x85700000`. `hardware_boot_tested` в его manifest поэтому остаётся
  `false`. Прошивка/стирание `dtbo` в эти этапы не входят; временная
  загрузка требует отдельного согласия и процедуры
  [recovery](recovery.md).
- Firmware, UFS и работа Android не проверялись; QEMU/HVF — только
  экспериментальный fallback по ADR-0002.

## Этап 9: загрузка с rootfs на UFS

На [этапе 9](reports/stage-9.md) постоянный rootfs (метка `ALT-RAPHAEL`)
записан в `/dev/sda31` и загружается через `boot.img` `ea2ab4c3…` (35241984 Б,
`layout_variant=p0`, `Image-goodix4` `5c0cbcb5…`, DTB `915e0824…`,
root-search initramfs с Goodix cfg/fw `ce8fe378…`). Перепаковка
initramfs — `scripts/stage9/build_rootsearch.sh`; в
`scripts/stage8/build_p0.py` добавлен опциональный `--cmdline-append`
(без него cmdline прежний). В manifest/boot cmdline добавлен
`root=LABEL=ALT-RAPHAEL`, но на устройстве он не дошёл до `/proc/cmdline`
и `altraphael-init: cmdline:`; root смонтирован fallback-перебором
`/sys/class/block` (`/dev/sda31`). Причина не установлена (вероятно
`bootargs` chosen DTB/ABL), дефект открыт, работе не мешает. QEMU
проверил root-search init по `LABEL` (`ROOTFS_OK`); `Image-goodix4` в
QEMU не запускался (нет `ARCH_VIRT` в full-конфиге). `hardware_boot_tested`
в `artifacts/stage9/manifest.json` — `false`; фактическая загрузка на
устройстве подтверждена логами Phosh-сессий 3/3 (`artifacts/stage9/`).

## Этап 10: boot.img P1

На [этапе 10](reports/stage-10.md) для P1 пересобирались только DTB и
rootfs-обновления; ядро `Image-goodix4` (`5c0cbcb5…`), initramfs
`ce8fe378…` и shim `d888146e…` не менялись. `boot.img` (35241984 Б,
`layout_variant=p0`, cmdline с `root=LABEL=ALT-RAPHAEL`):
stage10 `cef5a75a…` (DTB `447c52cf…`), stage11 `6ed0ae48…`
(`8a706c48…`), stage12 `406b8073…` (`6a4333ee…`), stage13
`cdc8e4d2…` (`0ef87aa1…`). Все загрузки — `fastboot boot` (RAM),
разделы не прошивались; `hardware_boot_tested` в manifest остаётся
`false`. Cmdline `root=LABEL=` по-прежнему не доходит до `/proc/cmdline`
(root найден fallback, `/dev/sda31`). Подробности DTB — в
[kernel.md](kernel.md), логи — `artifacts/stage10..13/`.

## Артефакты

| Файл | SHA256 |
|---|---|
| `boot.img` | `0b7f7e6770f89ca28f001d8883b147721c35ace92b32e65aee9ce4b71059ca09` |
| `initramfs.cpio.zst` | `1ebcc132dbe91dc29a59c73bdb170700b6b5d42ab0a407eeda79614776e0aac1` |
| `root-search-initramfs.cpio.zst` | `a9e5e9fa271bad5d41ce2e30e695830b5a315b7e69fe70bdd6294055dcdb0ff1` |
| `manifest.json` | `d602020657df14bdd4163e1a64ccaa4cf32dffd846997d61ce434e50accad1dd` |
| `SHA256SUMS` | `5e730bf5ae34bb0fb8929435cfd44b48ec50baf6c885677bd9f91c079f702f3b` |
| `qemu-direct-final.log` | `53418bb9613933a21bc5ed6e69d9c620a1b150ca539af1604b5d414aa83d102c` |
| `qemu-shim-final.log` | `1d1433ae32840ccb6497a1c042c5a19fa280e6cbe0cc0241748662aefa84365a` |
| `qemu-rootsearch.log` | `36f82050e8a10cd3bddb85a100d372a0fade0ffbb13e1e518ce81128c0e51e43` |
| `qemu-usbtest.log` | `123c529f2bcece0186b8e9243721854a5902b000d6e1a0e40f249ea06309dd58` |
| `usbtest-build.log` | `6d0d254e2eed4e8540cd91561b48e269b9ac9ed264a3b6d1775c8f1374d400d2` |
| `usbtest-config` | `c9ea97c6164df747b33d86a7931dce6b85679036a47596dbfed6a486b3b1fbf6` |

Входы: ядро `a59433dc8174bd7224051530b7496b7eda02c0fcb62ea872c382c90d11adcfc5`,
DTB `feac218a905a496df0e0fde945b3416cd58f5ee82b851cab2d4d38abcb212e76`,
rootfs.tar.zst `a4cb9f6f252c55068e21c5db1a25d35beeacaf4e4ee9917921ac4350a4c7423f`.

Shim `58b5e58a7537cf621254a75902aff6a14eb6672f54faafd75e966cfbeb7d5818`;
OMR1 ramdisk `64f028790c7abe42ba485ba4e2f0a022e4347603c88c894e623b3882dc29f46b`;
заводской SoC DTB `2a1ec87b98bf1c63f6f0a0fc3c5755b5503a701fb3b69184613069bb06d58db4`;
SoC DTB с board-id `7af5f3c5804fcf912c25abbff08f4b82ee013174b44d7baf9916b3a55209665e`.
Все остальные хеши и размеры — в `configs/stage6.json`.
