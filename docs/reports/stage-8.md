# Отчёт по этапу 8 — первая P0-диагностика (промежуточный)

Дата проверки — 2026-12-23. Это **промежуточная диагностика этапа 8**:
этап **не закрыт**. Образ `artifacts/stage8/test1/boot.img`
(`layout_variant=p0`, SHA256
`9938078384d0cd812f3ea8086dca65ac07037d40076a5f42b865da48a774a2a6`)
загружен в ОЗУ через `fastboot boot`; запись в разделы не выполнялась,
возврат в OrangeFox после этого запуска ещё не делался. Все данные ниже
взяты из read-only логов в `artifacts/stage8/diagnostics-2026-12-23/`
вне Git; для `pass` указан файл и строка лога.

## 1. Что сделано

- Собран и проверен загрузочный образ этапа 8 (`layout_variant=p0`,
  85839872 байта): ядро `6.16.9-alt-raphael`, shim `boot/shim-p0.S`,
  OMR1 и заголовок boot v1. Перед загрузкой сверены SHA256 `boot`,
  `dtbo`, `vbmeta`, `recovery` (`artifacts/stage8/recovery-before-test1.json`:
  `sha256_verified`, `unlocked`, `raphael`).
- Выполнена временная загрузка в ОЗУ: `Sending 'boot.img' (83828 KB) OKAY`,
  `Booting OKAY` (`artifacts/stage8/fastboot-test1.log:2-3`).
- По SSH над `usb0` снят набор read-only диагностических логов:
  ядро и cmdline, systemd/sshd, сеть, блочные устройства, питание и тренд
  зарядки за 30 с, thermal zones, display/backlight, input, lsmod, dmesg,
  journalctl, чтение UFS `dd if=/dev/sda of=/dev/null` 64 МиБ ×2.
  Записей в разделы, mount и перезагрузок не было.
- Владелец визуально подтвердил текстовую консоль на экране.
- Результаты P0: загрузка `pass` (RAM), чтение внутренней памяти `pass`,
  USB `pass`, SSH `pass`, экран `partial`, touchscreen `fail`, зарядка
  `partial`, thermal control `partial`. Матрица обновлена в
  [hardware-support.md](../hardware-support.md).
- Разобран root cause отказа touchscreen по локальным исходникам
  (`artifacts/nura-refs/`), см. раздел 6.

Этап 8 не закрыт: нет трёх холодных стартов, 30-минутного smoke-теста,
подтверждённой зарядки, исправления touchscreen и возврата в OrangeFox
со сверкой SHA256 после этой загрузки.

## 2. Какие исходники изучены

- Downstream-ядро `6.16.9` (`qaz6750/linux-downstream`, commit
  `1c2fe67fb1618b04732a1811c7a21d8ad3fabd31`) и конфигурация
  `kernel/config/full.config`, `artifacts/stage4/full/config` — по
  [kernel.md](../kernel.md).
- Локальные копии архивных исходников Nura в `artifacts/nura-refs/`
  (вне Git): `goodix_ts_core.c`, `goodix_cfg_bin.c`, `goodix_ts_i2c.c`,
  `goodix_gtx8_update.c`, `dts`, `config`, `kgoodix`, `mm_goodix`.
- Методика испытаний — [test-methods.md](../test-methods.md) (§5 для
  зарядки); критерии и статусы — [ROADMAP.md](../../ROADMAP.md) и
  [hardware-support.md](../hardware-support.md); предыдущие результаты —
  [stage-7.md](stage-7.md).

## 3. Какие файлы созданы или изменены

- Создан `docs/reports/stage-8.md` (этот отчёт).
- Обновлены `docs/hardware-support.md` (таблица «Наши измерения»),
  `CHANGELOG.md` и заголовок статуса в `ROADMAP.md`.
- Ранее в рамках этапа 8 добавлены `boot/shim-p0.S`,
  `kernel/raphael-p0.dts`,
  `kernel/patches/0002-arm64-dts-qcom-add-raphael-p0-dtb.patch`,
  `scripts/stage8/build_p0.py`, `tests/shim_host_p0.c`, а также
  `docs/test-methods.md` (коммиты `7aaa292`, `08bf093`).
- Логи и образы лежат в `artifacts/stage8/` вне Git; манифест
  `artifacts/stage8/test1/manifest.json` оставлен с
  `hardware_boot_tested=false`.

## 4. Какие команды выполнены

```sh
# временная загрузка (RAM), лог artifacts/stage8/fastboot-test1.log
fastboot boot artifacts/stage8/test1/boot.img

# read-only диагностика по SSH через usb0 (ключ этапа 7, без записи):
uname -a; id
cat /proc/cmdline; uptime
systemctl is-system-running
systemctl --failed --no-legend
systemctl status sshd --no-pager
ip -br a; ip -br l
lsblk -o NAME,SIZE,TYPE,TRAN,MODEL
ls /sys/class/power_supply/
cat /sys/class/power_supply/qcom-battery/uevent
# repeat after 30 s
sleep 30; cat /sys/class/power_supply/qcom-battery/uevent
for d in /sys/class/thermal/thermal_zone*; do cat "$d/type" "$d/temp"; done
cat /sys/class/drm/card0-*/status /sys/class/drm/card0-*/enabled
cat /sys/class/graphics/fb0/name /sys/class/graphics/fb0/virtual_size
cat /sys/class/backlight/*/type /sys/class/backlight/*/brightness \
    /sys/class/backlight/*/max_brightness
cat /proc/bus/input/devices; ls -l /dev/input/
lsmod
dmesg
journalctl -b --no-pager
dd if=/dev/sda of=/dev/null bs=1M count=64   # два раза
```

## 5. Какие тесты пройдены и их результат

Результаты — только по логам в `artifacts/stage8/diagnostics-2026-12-23/`.

| Проверка | Результат | Основание |
|---|---|---|
| Загрузка | `pass` (RAM) | `fastboot-test1.log:2-3`; `01-uname.txt:5` — `6.16.9-alt-raphael #1 SMP ... aarch64`; `02-cmdline-uptime.txt:9` — `Xiaomi Mi 9T Pro`; `12-journal.txt:846,851` — `multi-user.target`, `Startup finished ... 8.074s`; `03-systemd.txt:5,9` — `degraded` только из-за `systemd-vconsole-setup` |
| Внутренняя память | `pass` (только чтение) | `05-block.txt:6,38-50` — `sda 53.5G`, `sdb`–`sde`; `11-dmesg.txt:585` — `[sda] Attached SCSI disk`; `14-ufs-read.txt:9-15` — 64 МиБ ×2, `dd rc=0`, 432 и 594 МБ/с. Запись не проверялась; тип контроллера требует уточнения (см. проблемы) |
| Экран | `partial` | `08-display.txt:11-22` — `card0-DSI-1` connected/enabled, `fb0` `msmdrmfb` 1080×2340, backlight `ae94000.dsi.0`; `11-dmesg.txt:536,542,583`; `16-backlight.txt:5-9` — 1024/2047, `raw`; консоль видна владельцу. Не проверены полный визуальный контроль и яркость; в `11-dmesg.txt:579-580` ошибки `framebuffer is not in virtual address space` |
| Touchscreen | `fail` | `09-input.txt:5-30` — только `pm8941_pwrkey`, `pm8941_resin`, `gpio_keys`; `11-dmesg.txt:489` — `goodix_i2c 0-005d: Unable to get pinctrl`; `11-dmesg.txt:595,703` — `goodix_gt9886_cfg_f11.bin ... error -2` |
| USB | `pass` | `04-network.txt:7` — `usb0 UP 169.254.42.1/24`; `11-dmesg.txt:611-613` — gadget bound `a600000.usb`, `usb0`, `/dev/ttyGS0` |
| SSH | `pass` | `03-systemd.txt:15` — `sshd` active; `12-journal.txt:852-853` — `0.0.0.0:22` и `[::]:22`; `12-journal.txt:881` — `Accepted publickey` |
| Зарядка | `partial` | `06-power.txt:14,23,24`; `15-charging-trend.txt:18,23,24,44,49,50` — `STATUS=Charging`, `CAPACITY=92` (не растёт за 30 с), `VOLTAGE_NOW` ~4.256 В, `TEMP=260`, `CURRENT_NOW` −190429→−171386 мкА; отдельного charger psy нет; `11-dmesg.txt:432,513-514`. Критерий `docs/test-methods.md` §5 (положительный ток) не выполнен |
| Thermal control | `partial` | `07-thermal.txt` — 28 зон, максимум ~33.8 °C (`cluster0`), trip points hot/passive/critical присутствуют; нагрузочного теста и митигации не было |

## 6. Какие проблемы обнаружены

### Touchscreen: root cause

1. **Ошибка pinctrl не останавливает probe.** `goodix_ts_core.c:1060-1063`
   печатает `Unable to get pinctrl` и возвращает ошибку, но вызывающий
   `goodix_ts_probe` (`goodix_ts_core.c:2387-2392`) не проверяет `r` до
   перезаписи на `goodix_ts_gpio_setup` (`2396`). Расхождение с DTS:
   `pinctrl-names` содержит `"pmx_ts_active","pmx_ts_suspend"`
   (`artifacts/nura-refs/dts:520`), а `devm_pinctrl_get_select_default`
   (`goodix_ts_core.c:1060`) ищет состояние `default`.
2. **Реальная причина — отсутствие cfg-бинарника.** `goodix_read_cfg_bin`
   (`goodix_cfg_bin.c:486`) вызывает `request_firmware` для
   `goodix_gt9886_cfg_f11.bin` (`518`); после неудач цикл выходит с ошибкой
   (`527-530`), и `goodix_cfg_bin_proc` завершается до инициализации
   устройства и создания input (`180-184` до `231,236`). В логе:
   `11-dmesg.txt:595,703` (`error -2`), `09-input.txt` — Goodix input нет.
3. **Запись firmware в чип на cfg-пути не выполняется.**
   `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE` и `..._TOOLS` выключены
   (`kernel/config/full.config:7-8`,
   `artifacts/stage4/full/config:2751,2753`), хотя `GTX8=y`
   (`2750`). `goodix_gtx8_update.o` собирается только при
   `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE`
   (`artifacts/nura-refs/mm_goodix:4`, `kgoodix:15`); функции прошивки —
   `goodix_flash_subsystem`/`goodix_flash_firmware`
   (`goodix_gtx8_update.c:684-785`) и `goodix_fw_update_proc` (`832+`,
   вызов `879`). Активный cfg-путь пишет только I2C-регистры конфигурации:
   `goodix_send_config` (`goodix_ts_i2c.c:1095-1144`),
   `goodix_send_small_config` (`916-932`),
   `goodix_send_large_config` (`975-1003`). В цитируемом ранее диапазоне
   `goodix_ts_i2c.c:1155-1180` находится неактивная копия внутри `#if 0`
   (`1148`) — ссылка на неё была неточной.
4. **IRQ/reset в DTS уже описаны:** `artifacts/nura-refs/dts:513-524` —
   `interrupt-parent = <&tlmm>` (`517`), `interrupts = <122 0x2800>`
   (`518`), `goodix,reset-gpio = <&tlmm 54 0x0>` (`523`),
   `goodix,irq-gpio = <&tlmm 122 0x2800>` (`524`).

**Безопасный фикс (на согласование, не выполнялся):** добавить
`goodix_gt9886_cfg_f11.bin` из проверенного стока в `/lib/firmware`
initramfs/rootfs при **выключенных** `GOODIX_GTX8_UPDATE`/`_TOOLS`;
опционально добавить `"default"` в `pinctrl-names`. **Запрещено**
включать `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE` и добавлять
`goodix_gt9886_fw_f11.bin` — это открывает путь прошивки
(`goodix_flash_firmware`, `goodix_gtx8_update.c:747-785`, `832-894`).
Источник cfg-бинарника — открытый вопрос: в репозитории его нет, нужен
проверенный сток.

### Остальные проблемы и аномалии

- **Экран:** `11-dmesg.txt:579-580` — `fb0: sys_imageblit/sys_fillrect:
  framebuffer is not in virtual address space`; требует разбора. Яркость
  и полный визуальный контроль не проверялись.
- **Зарядка:** `CURRENT_NOW` отрицательный при `STATUS=Charging`,
  `CAPACITY=92` не растёт за 30 с, отдельного charger psy нет;
  `11-dmesg.txt:432` — `qcom-fg ... Failed to get charger supply: -19`,
  `513-514` — `qcom-smbx-charger ... -ENODEV: Failed to get battery info`.
  По `docs/test-methods.md` §5 это `partial`, не `pass`.
- **UFS:** проба идёт по `ufshcd`, но inquiry-модель `SDINDDH4-64G` —
  парт-номер SanDisk eMMC; тип контроллера требует уточнения, выдавать
  чтение за доказанный UFS нельзя.
- **Thermal:** нагрузочный тест и проверка митигации не проводились.
- **vconsole:** `12-journal.txt:736` (`/bin/loadkeys failed with exit
  status 1`), `746-748` (unit failed); отсюда `degraded`
  (`03-systemd.txt:5,9`).
- **CPUidle PSCI:** `11-dmesg.txt:68` (`psci: [Firmware Bug]: failed to
  set PC mode: -3`), `178` (топология OSI инициализирована),
  `434-435` (`failed to register cpuidle driver`, `Failed to create
  psci-cpuidle device`); в cmdline `cpuidle.off=1`
  (`02-cmdline-uptime.txt:5`, `11-dmesg.txt:76`).
- **rpmhpd:** `11-dmesg.txt:705` — `sync_state() pending due to
  ad00000.clock-controller`; ошибки `-95` в этом dmesg нет (в отличие от
  этапа 7).
- **mss:** ошибок `mss`/OPP в `11-dmesg.txt` нет (только информационные
  `cpu ... EM: OPP ... is inefficient`).
- **dwc3:** `11-dmesg.txt:707` — однократное `request ... was not queued
  to ep1in` в момент SSH-сессии.
- **NetworkManager:** `12-journal.txt:786-788` — `prestart` не находит
  `/etc/net/sysctl.conf` (`[FAILED]`).
- **Модули:** `10-modules.txt:3-4` — `lsmod` пуст, модули не загружены.

## 7. Какие решения приняты

- Диагностика считается промежуточной: этап 8 остаётся в работе до
  выполнения всех критериев выхода. Новых ADR не требуется.
- Запись в разделы не выполнялась; все проверки — read-only. Возврат в
  OrangeFox после этого запуска ещё не делался и обязателен до следующих
  операций.
- Для touchscreen выбран безопасный путь без включения прошивки:
  недостающий cfg-бинарник из проверенного стока при выключенных
  `GOODIX_GTX8_UPDATE`/`_TOOLS`; включение update-пути запрещено.
- `artifacts/stage8/test1/manifest.json` оставлен с
  `hardware_boot_tested=false`; изменение манифеста — отдельное решение
  координатора.

## 8. Что требуется от пользователя

- Вернуть устройство в OrangeFox и сверить SHA256 `boot`, `dtbo`,
  `vbmeta`, `recovery` после этой загрузки (возврат ещё не выполнялся).
- Подтвердить получение и проверку стокового
  `goodix_gt9886_cfg_f11.bin` (в репозитории его нет) и правку
  `pinctrl-names` в DTS; согласовать пересборку образа с фиксом touch.
- Согласовать дальнейшие аппаратные пробы: три холодных старта,
  проверку экрана/яркости, зарядку по штатному пути, 30-минутный
  smoke-тест и возврат со сверкой SHA256 после каждого цикла.

## 9. Следующий этап и его критерий выхода

Следующий шаг — продолжение этапа 8 (переход к этапу 9 преждевременен).
Критерий выхода этапа 8 по [ROADMAP.md](../../ROADMAP.md): 3/3 холодных
старта доходят до SSH; все P0 имеют `pass` с логами; в smoke-тесте не
менее 30 минут под нагрузкой по методике нет достижения critical thermal
trip, аварийных выключений и самопроизвольных перезагрузок; зарядка идёт
штатным путём без ручных экспериментов, с записью тока, напряжения и
статуса через штатные интерфейсы.
