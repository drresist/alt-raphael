# Ядро и Device Tree raphael

Дата проверки: 2026-12-22 (дополнено 2026-12-23). Статус этапа 4: критерий выхода для сборки
выполнен. Это результат сборки, а не доказательство загрузки на телефоне;
на этапе 8 собранные ядро и DTB проверялись на устройстве (RAM-загрузка),
см. [reports/stage-8.md](reports/stage-8.md).

## Источник

Использован downstream 6.16.9 из
[qaz6750/linux-downstream](https://github.com/qaz6750/linux-downstream),
ветка `linux-xiaomi-6.16.y`, commit
`1c2fe67fb1618b04732a1811c7a21d8ad3fabd31` (ADR-0001).

Архив:
[linux-downstream-1c2fe67…tar.gz](https://github.com/qaz6750/linux-downstream/archive/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31.tar.gz),
253153531 байт. SHA512
`41c217b823d4403440e9e850525c27d3d1be91ac2e42b536de8abd3f0ba882210e2668a95c3dc99fd4d79447262838bcc73abd4c13d1deb5c2cfff23043fdb1d`
взят из APKBUILD архивного порта (источник S04); SHA256 архива —
`6d8990cb138ce9d0e9da1c2c390aef24ec7628a5e829beebf8c2d2e84f627fa8`.
После распаковки `make kernelversion` печатает `6.16.9`, а SHA256
`sm8150-xiaomi-raphael.dts` и `sm8150.dtsi` совпадают с
[configs/nura-baseline.json](../configs/nura-baseline.json).

Сессия загрузки 2026-12-22 шла с закреплённого зеркала (прямой GitHub был
слишком медленным); содержимое прошло проверку SHA512. Полные хеши и размеры
входов — в [configs/stage4.json](../configs/stage4.json).

## Конфигурация

База полного варианта — `config-xiaomi-raphael.aarch64` из
[архивного APKBUILD](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/linux-xiaomi-raphael/config-xiaomi-raphael.aarch64),
SHA256
`8eff6d86c6909418485d90614e25c8873d9e84c56effbc5a945ee859ddf4d788`.
Поверх неё через `merge`/`olddefconfig` применён
[full.config](../kernel/config/full.config): `LOCALVERSION=-alt-raphael`,
`DEBUG_INFO_NONE`, включён `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y`
(для штатного обновления firmware Goodix на этапе 8; tools выключены),
выключены legacy `USB_ETH`, включены configfs ACM/ECM. Полный вариант —
для модулей, UFS и будущей RPM-упаковки.

[ram.config](../kernel/config/ram.config) — самостоятельная минимальная
конфигурация для первой пробы ALT в ОЗУ: без `BLOCK`, UFS, модулей,
удалённых процессоров, Wi-Fi, звука и тача; оставлены systemd/udev,
рамбуфер и USB CDC ACM. Она проходит `olddefconfig` и даёт
`6.16.9-alt-ram`.

[qemu-test.config](../kernel/config/qemu-test.config) применяется только
к копии полного `.config` для QEMU-проверки rootfs на этапе 5: PL011,
`PCI_HOST_GENERIC`, virtio-blk/pci и `LOCALVERSION=-qemu-raphael`.
В образы для телефона он не входит.

## Device Tree

[raphael-ram.dts](../kernel/raphael-ram.dts) — оверлей поверх
`sm8150-xiaomi-raphael.dts` из закреплённого источника. Он фиксирует
банки памяти, прочитанные из recovery (`[0x80000000,0xbcc00000)` и
`[0xc0000000,0x200000000)`), расширяет резерв XBL до AOP, добавляет
`no-map` для vendor ramdump/ramoops (0xaf000000 и 0xb0000000) и
оставляет зарезервированный `ramoops@a1600000` без драйвера.

Для первой пробы выключены UFS, удалённые процессоры, Wi-Fi, UART13,
GPU/MDSS, тач, звук, зарядка и flash; `simple-framebuffer` включён без
ссылок на тактовые генераторы, а `bootargs` повторяют проверенные на
этапе 3 параметры экрана/USB. В дереве 91 узел со статусом `disabled`.

Оверлей добавляется в сборочное дерево копией файла и одной строкой в
`arch/arm64/boot/dts/qcom/Makefile`; патч —
[0001-arm64-dts-qcom-add-raphael-ram-dtb.patch](../kernel/patches/0001-arm64-dts-qcom-add-raphael-ram-dtb.patch).
Проверка: `dtc -I dtb -O dts` для собранного `raphael-ram.dtb` и
исходного board DTB даёт одинаковые 27 предупреждений upstream DTS
(stage4, kernel dtc 1.7.0; дубли unit-address и лишние
address-cells/size-cells); новых предупреждений оверлей не добавил.

## Сборка

Стенд — ALT p11 cloud aarch64 в QEMU/HVF на Apple M1, как на этапе 1.
Компилятор: `aarch64-alt-linux-gcc (GCC) 13.2.1 20240128 (ALT Sisyphus
13.2.1-alt3)`, 4 задания. Сборка ведётся штатным `make`:

```sh
STAGE4_SRC=~/raphael/src \
STAGE4_NURA_CONFIG=~/raphael/ports/artifacts/nura-refs/config \
STAGE4_OUT=~/raphael/kbuild JOBS=4 \
  bash scripts/stage4/build_kernel.sh
```

Скрипт [build_kernel.sh](../scripts/stage4/build_kernel.sh) проверяет
версию источника, готовит `.config` для обоих вариантов, собирает
`Image.gz` и DTB, устанавливает полные модули в отдельное дерево.
Для воспроизводимости закреплены `KBUILD_BUILD_TIMESTAMP="Tue Dec 22
00:00:00 UTC 2026"`, `KBUILD_BUILD_USER=altraphael`,
`KBUILD_BUILD_HOST=raphael-builder`, `KBUILD_BUILD_VERSION=1` и
`SOURCE_DATE_EPOCH=1797897600`.

Две чистые сборки из распакованного архива дали одинаковые SHA256 всех
`Image`, `Image.gz`, DTB и `.config`, а также совпадающие по содержанию
143 `.ko` (архив модулей нормализован по времени и владельцу). Хеши
первой сборки — в
`artifacts/stage4/logs/reproducibility-pass1.sha256`.
Полный лог — `artifacts/stage4/logs/build.log`.
`make validate` и `make stage4-verify` проходят.

Для этапа 8 в `kernel/patches/` добавлены локальные патчи SMB5:
`0003-qcom-smbx-backport-smb5-upstream.patch` (backport upstream SMB5 v4)
и `0004-qcom-smbx-smb5-usbin-fixes.patch` (`USBIN_LOAD_CFG 0x65→0x365` и
явный сброс `SUSPEND_ON_COLLAPSE_USBIN_BIT` в маске AICL-опций); они
применяются последовательно, проверено `cmp`. Собранное с ними ядро
`Image-smb7` получило зарядку на устройстве (`ONLINE=1`, `Charging`,
ток ~153 мА). Подробности и логи — в
[reports/stage-8.md](reports/stage-8.md).

Для холодного старта Goodix добавлены локальные патчи
`0005-goodix-ts-stability.patch` (pinctrl `pmx_ts_active`, `msleep(300)`
в power-on, 3 retry cfg/hw init, `ts_err` → `pr_err`),
`0006-goodix-ts-power-sequence.patch` (request GPIO 54/98/100/122 через
`devm_gpio_request`, последовательность reset/rail с паузами 10/5 мс и
300 мс, power-off settle, retry через power-cycle, проверка rc doze) и
`0007-goodix-ts-robust-init.patch` (паузы 50/20/50 мс, reset 20/300 мс,
retry 6 с backoff 200–1000 мс, опрос PID 10×50 мс; при
`CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y` —
`GOODIX_CFG_RETRY_TIMES=1`, чтобы после отказа cfg сразу запускался
firmware update; SHA256 патча `55fa0ce3…`). В `kernel/raphael-p0.dts`
оверлей `&tp_active { pins = "gpio122", "gpio54", "gpio98", "gpio100";
};` добавлялся для test10/test11, но **откачен** к стоковому (только
`gpio122`/`gpio54`), DTB снова `915e0824…` (старый `798f59e3…` —
`artifacts/stage8/raphael-p0.dtb.prev4`).

Итог этапа 8: холодная нестабильность Goodix решена штатным firmware
update. Стоковый recovery в том же случае (IC не готов/doze) печатает
`Firmware needs to be updated`, `goodix_load_isp`, flash subsystem 1…10,
`Firmware update successfully` (`artifacts/stage8/recovery-dmesg/`).
Включены `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y`
(`kernel/config/full.config` SHA256 `37dae74b…`,
`configs/stage4.json` обновлён; `olddefconfig` даёт `UPDATE=y`, в логе
сборки собирается `goodix_gtx8_update.o`,
`artifacts/stage8/kernel/build-goodix4.log:57,153`, `RC=0`) и стоковый
`goodix_gt9886_fw_f11.bin` (88320 Б, SHA256
`aa09641ea29d090d4a726eced20d0c206ae5f5a13ef98335353bbf50c6744d36`,
VID `03 04 02 27`, checksum `0x2c5c`, из `.rodata` kernel OrangeFox
recovery offset 21732340) в initramfs `ea6e8b3f…` вместе с cfg
`fb5747…`. На test12 cold A/C прошли fw update (~19.3 с) и подняли
`input3`, cold B — без update; 3/3 холодных старта с `input3`,
физическое касание снято на `touch-warm` (6813 событий `event3`).
Прежние результаты test8–test11 (IC не отвечает/doze без update-пути)
остаются историей. Подробности — в [reports/stage-8.md](reports/stage-8.md).

Компиляция дала 16 предупреждений, все в downstream-коде Goodix и
`drivers/power/supply/qcom_fg.c` (missing prototypes, VLA); `WARNING:
modpost` не было. Дополнительно Kconfig сообщил о 9 переопределениях
опций из фрагмента — это ожидаемое слияние.

## Этап 10: P1 (DTS, btqca, firmware)

Для P1 добавлено дерево [raphael-p1.dts](../kernel/raphael-p1.dts) —
оверлей поверх `sm8150-xiaomi-raphael.dts` на базе p0. Включены
`remoteproc_adsp`, `remoteproc_mpss`, `wifi` (с
`vdd-3.3-ch1-supply = <&vreg_l10c_3p3>` и
`qcom,calibration-variant = "Xiaomi_raphael"`), `uart13` и `bluetooth`
(с локально-администрируемым placeholder `local-bd-address`, LAA),
`gmu`, `gpu`, `i2c1`, `sound`; `remoteproc_cdsp`, `remoteproc_slpi`,
`i2c9` и `pm8150l_flash` оставлены `disabled`. В отличие от p0/ram, в
p1 не удаляется `compatible` у `&rmtfs_mem`: узел сохраняет base
`compatible`/`client-id`/`vmid` для `rmtfs`. DTB по итерациям: stage10
`447c52cf…`, stage11 `8a706c48…` (mpss+rmtfs), stage12 `6a4333ee…`
(bdaddr), stage13 `0ef87aa1…` (variant+ch1). Текущий прогон с
`clang+dtc 1.8.1` даёт 35 предупреждений upstream DTS (25
`unique_unit_address` + 8 `interrupt_map` + 2
`avoid_unnecessary_addr_size`); 27 — историческое значение stage4
при kernel dtc 1.7.0 (без `interrupt_map`). `dtb-warn1/2.log`
совпадают, `dtb-diff.txt` — только phandle и добавленные свойства.

Bluetooth WCN3998: локальный патч
[0008-bluetooth-btqca-fix-wcn3998-rom-version.patch](../kernel/patches/0008-bluetooth-btqca-fix-wcn3998-rom-version.patch)
— бэкпорт upstream-коммита `99b2c531e0e797119ae1b9195a8764ee98b00e65`
(в mainline на 2026-12-23 нет): для `QCA_WCN3998`
`rom_ver = ((soc_ver & 0x0000f000) >> 7) | (soc_ver & 0xf)` →
`crbtfw21.tlv` вместо `crbtfw01.tlv`. `btqca.ko` пересобран в
QEMU-госте (`make O=.../kbuild/full modules`, 41192 Б, SHA256
`4db305b3…`, vermagic `6.16.9-alt-raphael SMP mod_unload aarch64`);
`Image` (`Image-goodix4` `5c0cbcb5…`) не менялся.

Firmware P1 (из стокового V12.5.6.0.RFKCNXM; локально, вне Git):
`qcom/a640_gmu.bin`, `qcom/sm8150/xiaomi/raphael/a640_zap.*` (GPU),
`adsp.mbn` + `adsp.b00..b13`, `modem.mbn` + `modem.b00..b31` без
отсутствующих в FAT `b16`/`b21` (BSS-сегменты не запрашиваются),
`wlanmdsp.mbn`, `qca/crbtfw21.tlv`, `qca/raphael/crnv21.bin`,
`ath10k/WCN3990/hw1.0/board-2.bin` из linux-firmware (запись
`Xiaomi_raphael` побайтно совпадает со стоковым `BD_F11GL.BIN`).
Подробности, SHA256 и результаты — в [reports/stage-10.md](reports/stage-10.md).

## Артефакты

Пути указаны относительно репозитория; сами бинарники лежат вне Git в
`artifacts/stage4/`. SHA256:

| Артефакт | SHA256 |
|---|---|
| `full/Image` | `dc59d3f24eba24373cecd1e46b4eba26b5f0d85a2415ec0d1c3de9f4902556e9` |
| `full/Image.gz` | `4ef289e49eb29d74c35720b206cbc0cdb7e3565040bb719ca4937ce69f48b490` |
| `full/config` | `dd9a054d19044fcc203722e7a3d8ed25def67e74b6452a879e4ba652753710d8` |
| `full/board.dtb` | `dfe1e1c1b3561741831fdc72b4b7c79c14097e8fa88e4d76ebec1c14b944fe4c` |
| `full/ram.dtb` | `feac218a905a496df0e0fde945b3416cd58f5ee82b851cab2d4d38abcb212e76` |
| `full-modules.tar.zst` | `3ce629f51f56a90cd7f383f37579c112991a2ccf672de433564665b01e1468f5` |
| `ram/Image` | `a59433dc8174bd7224051530b7496b7eda02c0fcb62ea872c382c90d11adcfc5` |
| `ram/Image.gz` | `31c4a513d040447f4ed003bce6d3b11e927ce5795a864e0bb5c77d85e9dd061f` |
| `ram/config` | `ec8aacf6fed878d204347598d4d077983dd7e59697f0937d5cd07a3b4f43b943` |
| `ram/board.dtb` | `dfe1e1c1b3561741831fdc72b4b7c79c14097e8fa88e4d76ebec1c14b944fe4c` |
| `ram/ram.dtb` | `feac218a905a496df0e0fde945b3416cd58f5ee82b851cab2d4d38abcb212e76` |

Логи: `build.log` — `c98b11f3dcb54daf31bdcc83e1c946393539e2771b0b70f510fdcf88577ae432`;
`dtb-warnings.log` — `3d9fe88d8f60a92c6d99cdf32bbb98f4b5b07ac160fbd6b759d69f67b3ef5ee4`;
`reproducibility-pass1.sha256` —
`0a5a1bb4807901ce77adac09f735241b44b3b7a61a33c8496c8df8dba9073432`.

`make kernelrelease`: `6.16.9-alt-raphael` для полного и `6.16.9-alt-ram`
для RAM-варианта. В полном дереве 143 модуля; все имеют vermagic
`6.16.9-alt-raphael SMP mod_unload aarch64`, `depmod -b` завершился без
ошибок. `readelf -h vmlinux` — ELF64 AArch64.

## Ограничения и далее

- Сборка проверена воспроизводимостью; на устройстве ядро и DTB
  проверялись на этапе 8 (RAM-загрузки, `fastboot boot`), запись в
  разделы не выполнялась. Для записи нужно отдельное явное согласие по
  ADR-0005.
- UFS, модули и обычный (не RAM) DTB собраны; на устройстве проверялось
  чтение UFS (запись не проверялась).
- Заготовка RPM-пакетов ядра ALT остаётся отдельной задачей этапа 11:
  текущие артефакты пригодны как вход для SPEC.
- Этап 9 (Phosh, rootfs на UFS) закрыт 2026-12-23 с оговорками; см.
  [reports/stage-9.md](reports/stage-9.md). Этап 10 в работе (`partial`):
  P1 частично (Wi‑Fi/BT/GPU/battery `pass`; звук/яркость/кнопки
  `partial`), P2/P3 не начаты; см. [reports/stage-10.md](reports/stage-10.md)
  и [ROADMAP.md](../ROADMAP.md).
