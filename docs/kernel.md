# Ядро и Device Tree raphael

Дата проверки: 2026-12-22 (дополнено 2026-12-23). Статус этапа 4: критерий выхода для сборки
выполнен. Это результат сборки, а не доказательство загрузки на телефоне.
На устройстве собранные ядро и DTB ещё не запускались.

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
`DEBUG_INFO_NONE`, выключены Goodix update/tools и legacy `USB_ETH`,
включены configfs ACM/ECM. Полный вариант — для модулей, UFS и будущей
RPM-упаковки.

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
(дубли unit-address и лишние address-cells/size-cells); новых
предупреждений оверлей не добавил.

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
retry 6 с backoff 200–1000 мс, опрос PID 10×50 мс). В
`kernel/raphael-p0.dts` добавлен оверлей
`&tp_active { pins = "gpio122", "gpio54", "gpio98", "gpio100"; };`
(DTB `798f59e3…`; ядра `Image-goodix`/`goodix2`/`goodix3`). Результат
смешанный: test10 A (0006 + DTB `tp_active`) поднял touch, но test8 A,
test9 A, test10 B и test11 A падают на холодном старте (`IC not ready`,
`r:-11`, doze disable FAILED, `gpio122` low); причина не установлена,
патчи локальные (в upstream не отправлялись) и оставлены как
диагностический вклад. Подробности — в
[reports/stage-8.md](reports/stage-8.md).

Компиляция дала 16 предупреждений, все в downstream-коде Goodix и
`drivers/power/supply/qcom_fg.c` (missing prototypes, VLA); `WARNING:
modpost` не было. Дополнительно Kconfig сообщил о 9 переопределениях
опций из фрагмента — это ожидаемое слияние.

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

- Это не доказательство загрузки: ядро и DTB ещё не передавались телефону.
  Для следующего запуска нужно отдельное явное согласие по ADR-0005.
- UFS, модули и обычный (не RAM) DTB собраны, но на устройстве не
  проверялись; RAM-вариант также не запускался.
- Заготовка RPM-пакетов ядра ALT остаётся отдельной задачей этапа 11:
  текущие артефакты пригодны как вход для SPEC.
- Дальше — этап 5: минимальный консольный rootfs и проверка systemd в
  QEMU; нативный Linux aarch64 для приёмки по ADR-0002 всё ещё нужен.
