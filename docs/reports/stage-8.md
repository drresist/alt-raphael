# Отчёт по этапу 8 — P0 bring-up (закрыт)

Дата проверки — 2026-12-23. Этап 8 **закрыт 2026-12-23 по критериям
выхода**; фиксация статуса — после подтверждения пользователем,
следующий этап — 9 (UI). На образе `layout_variant=p0` выполнены
временные загрузки в ОЗУ через `fastboot boot` (test1–test12,
test5b; запись в разделы не выполнялась), холодные старты и
30-минутный smoke. test1 — исходный P0; test2 — фикс
`monitored-battery`/`power-supplies` в DTS; test3 — initramfs с cfg
Goodix из стокового `boot.img`; test4 — DTS с Type-C/VBUS; test5–test7 —
backport upstream SMB5 v4 (`0003`) и локальный `0004` (`USBIN_LOAD_CFG`
`0x365`, явный сброс `SUSPEND_ON_COLLAPSE_USBIN_BIT`); test8–test11 —
локальные патчи Goodix `0005`–`0007` и DTS `&tp_active`; test12 —
включён штатный путь Goodix firmware update
(`CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y`, стоковый
`goodix_gt9886_fw_f11.bin` VID `03 04 02 27`), `&tp_active` откачен к
стоковому DTB `915e0824…`. На test12 выполнены холодные старты A/B/C
(3/3 до SSH, touch `input3` 3/3) и дополнительный холодный старт с
физическим касанием (`touch-warm`: 6813 событий `event3`, 4 слота).
Все P0-пункты — `pass`: загрузка (RAM), UFS (чтение), экран (`pass` P0;
регулировка яркости — P1 и не проверялась; `fb0` warn косметический),
touchscreen, USB, SSH, зарядка, thermal control. 30-минутный smoke
выполнен на test7 (до Goodix fw-update конфигурации); это проверка
платформы/термики, для закрытия этапа засчитана с этой оговоркой.
После test1–test12, холодных стартов и smoke устройство возвращалось в
OrangeFox R11.1_4, сверка 4/4 SHA256 успешна
(`artifacts/stage8/reboot-return-*.log`, `recovery-after-*.json`,
`artifacts/stage8/test12/`, `artifacts/stage8/test12/B|C|touch-warm/`);
в test12 A — +57 с, B/C — +56 с, touch-warm — +24 с. В test12 C первая
попытка ожидания fastboot не дождалась (телефон остался в recovery,
300 с опроса без fastboot) — цикл повторён. Патчи лежат в
`kernel/patches/0003-qcom-smbx-backport-smb5-upstream.patch`,
`kernel/patches/0004-qcom-smbx-smb5-usbin-fixes.patch`,
`kernel/patches/0005-goodix-ts-stability.patch`,
`0006-goodix-ts-power-sequence.patch`,
`0007-goodix-ts-robust-init.patch`. Данные взяты из read-only логов в
`artifacts/stage8/` (вне Git); для `pass` указан файл и строка лога.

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
- Результаты P0 на test1: загрузка `pass` (RAM), чтение внутренней памяти
  `pass`, USB `pass`, SSH `pass`, экран `partial`, touchscreen `fail`,
  зарядка `partial`, thermal control `partial`. Матрица обновлена в
  [hardware-support.md](../hardware-support.md).
- Разобран root cause отказа touchscreen по локальным исходникам
  (`artifacts/nura-refs/`), см. раздел 6.
- Закрыт цикл возврата после test1: 2026-12-23 01:36:38 MSK из
  работающей ALT (P0 RAM-образ test1) выполнен обычный `reboot` через
  serial-консоль `/dev/cu.usbmodemaltraphael1` (SSH по `en7` был
  недоступен — интерфейс `inactive` на Mac при живом USB-гаджете).
  USB исчез в 01:36:41, а в 01:37:35 MSK (~57 с) устройство появилось
  в adb сразу в OrangeFox R11.1_4 (`ro.product.device=raphael`,
  `unlocked`, `verifiedbootstate=orange`, `hwc=GLOBAL`), без fastboot.
  Записей в разделы, wipe, flash/erase и выбора System не было.
  Сверка `(cd ~/Backups/AltRaphael/20261222T175328Z && shasum -a 256 -c
  SHA256SUMS)` и `scripts/device-info.sh adb --verify-backup "$BACKUP"` —
  exit 0, все 4 SHA256 совпали, live-разделы равны эталону, разметка
  и DT соответствуют, `slot_or_super_nodes=absent`. Логи:
  `artifacts/stage8/reboot-return-test1.log`,
  `artifacts/stage8/recovery-after-test1.json`,
  `artifacts/stage8/diagnostics-2026-12-23/18-pre-reboot-snapshot.txt`.

### test2: фикс probe зарядки в DTS

- В `kernel/raphael-p0.dts` добавлены `&pm8150b_charger {
  monitored-battery = <&battery>; }` и `&pm8150b_fg {
  power-supplies = <&pm8150b_charger>; }`.
- Собран DTB `c257997d2b6102ba4344a66d3536a46941a5f248888fcbf7dcd1343f897eec14`,
  образ `artifacts/stage8/test2/boot.img` SHA256
  `fd54ca1324f5fa707c17172f3900e9f57c67945bbd816f5e28630b5e0a4348e8`
  (85753856 байт, ядро `dc59d3f2…`, initramfs slim3
  `32e5362d…`).
- Оба power_supply появились: `pm8150b-charger` и `qcom-battery`
  (`diagnostics-test2/06-power-trend.txt:7-8`). Ошибки test1
  `Failed to get battery info` и `Failed to get charger supply: -19`
  в dmesg test2 отсутствуют. `Generation SMB5` осталась
  (`diagnostics-test2/04-dmesg.txt:512`).
- Зарядка **не идёт**: `pm8150b-charger` `ONLINE=0`,
  `STATUS=Discharging`; `qcom-battery` `STATUS=Discharging`,
  `CURRENT_NOW` −178710→−176757 мкА, `CAPACITY=86` не растёт
  (`diagnostics-test2/06-power-trend.txt:17-22,35-44,68-73,86-95`).
- Touchscreen без изменений: `goodix_gt9886_cfg_f11.bin ... error -2`
  (`diagnostics-test2/04-dmesg.txt:593,697`), `Unable to get pinctrl`
  (`:488`). Сессия шла через serial-консоль; SSH не использовался.

### test3: DTB + cfg Goodix из стокового boot.img

- Собран `artifacts/stage8/initramfs-slim3-cfg.cpio.zst` SHA256
  `dfddd757e6960339118032bda0fcf02aaabb43bf559782e95e1375b72e817a6b`:
  slim3 плюс `/usr/lib/firmware/goodix_gt9886_cfg_f11.bin` (1730 байт,
  SHA256 `fb574709bfab642c134bcaa9c76edd3b01b91a5daeef90f04a5c730d09f057c7`,
  доступен также через `/lib/firmware`).
- Образ `artifacts/stage8/test3/boot.img` SHA256
  `174d2af91c4a10eb178ab72a292b345da7ea7c699af252d1e4ab6f92ffd797be`
  (85753856 байт, DTB `c257997d…`, ядро `dc59d3f2…`).
- Ошибка `Direct firmware load for goodix_gt9886_cfg_f11.bin failed with
  error -2` исчезла. Драйвер прочитал cfg: `panel_vendor=1`,
  `panel_color=2`, `panel_display=8`
  (`diagnostics-test3/serial-extra2.txt:5-7`). Появились
  `input: goodix_ts as /devices/platform/goodix_ts.0/input/input3`
  (`diagnostics-test3/04-dmesg.txt:614`), `/dev/input/event3` и
  `EV=b`, `ABS` (`diagnostics-test3/07-input.txt:37-46`), IRQ
  `goodix_ts` `msmgpio 122 Edge` со счётчиком 3
  (`diagnostics-test3/serial-extra.txt:6`), i2c `0-005d` с драйвером
  `goodix_i2c` и именем `gt9889`
  (`diagnostics-test3/08-input-sysfs.txt:2`,
  `serial-extra.txt:8`). Warning `Unable to get pinctrl` остался
  (`04-dmesg.txt:484`) и probe не блокирует.
- Физическое касание не проверялось: события/жест с `event3` не
  снимались. Статус touchscreen — `partial`.
- Зарядка по-прежнему не идёт: `pm8150b-charger` `ONLINE=0`,
  `STATUS=Discharging`; `qcom-battery` `CURRENT_NOW`
  −181152→−175781 мкА, `CAPACITY=85`
  (`diagnostics-test3/09-power.txt:13-18,31-40,58-63,76-85`).
- Thermal: максимум 31.9 °C (`cluster0`/`cluster1`/`cpu6-top`),
  `diagnostics-test3/11-thermal.txt`. Возврат в OrangeFox: 4/4 SHA
  (`artifacts/stage8/recovery-after-test3.log`,
  `recovery-after-test3.json`); в логе `test3_rc=1` из-за отсутствия
  `initramfs.cpio.zst` в каталоге test3, при этом `backup_rc=0`.

### test4: DTS Type-C/VBUS

- В `kernel/raphael-p0.dts` добавлены `#include <dt-bindings/usb/pd.h>`,
  `&pm8150b_vbus { status = "okay"; }`, `&pm8150b_typec {
  vdd-pdphy-supply = <&vreg_l2a_3p1>; status = "okay"; connector {
  compatible = "usb-c-connector"; power-role = "sink";
  data-role = "device"; self-powered;
  op-sink-microwatt = <10000000>;
  sink-pdos = <PDO_FIXED(5000, 3000, PDO_FIXED_USB_COMM)>; }; }`.
  `usb_1_dwc3` не трогали.
- Собран DTB `915e082493c16c9fe761605b9c8e3eab5d39fe37ae0ebff614cec33496f9bdb7`,
  образ `artifacts/stage8/test4/boot.img` SHA256
  `ed3b1a4078228b2db63edc43314749f2046978d5917bfff0d62b9fb24e21d6a2`
  (85753856 байт, ядро `dc59d3f2…`, initramfs `dfddd757…`).
- Type-C/PD поднялись: `tcpm-source-psy-...typec@1500` `ONLINE=1`,
  `VOLTAGE_NOW=5000000`, `USB_TYPE=[C] PD PD_PPS`
  (`diagnostics-test4/07-power.txt:54-63`); `/sys/class/typec/port0`:
  `data_role=[device]`, `power_role=[sink]`, `orientation=normal`
  (`diagnostics-test4/08-typec-sysfs.txt:5-7`). Ошибок probe typec нет.
  USB gadget жив: `usb0` UP, `/dev/ttyGS0`
  (`diagnostics-test4/04-dmesg.txt:606-607`,
  `11-misc.txt:112`).
- Зарядка **всё ещё не идёт**: `pm8150b-charger` `ONLINE=0`,
  `STATUS=Discharging`, `VOLTAGE_NOW=0`, `CURRENT_MAX=0`,
  `CURRENT_NOW=0` (`diagnostics-test4/07-power.txt:14-21`);
  `qcom-battery` `CURRENT_NOW` −173339→−178222 мкА, `CAPACITY=82`
  (`diagnostics-test4/07-power-trend.txt:12,14,33,35`).
  В dmesg `qcom,pmic-typec ... isr: tx_sig` ×2
  (`06-typec-dmesg.txt:28,30`) и `invalid property: 67` у
  `qcom-smbx-charger` и `qcom-fg` (`04-dmesg.txt:696-705`).
- Touch: `input3`/`event3` есть (`diagnostics-test4/09-touch.txt:42-51`),
  warning `Unable to get pinctrl` остался (`:2`). Физическое касание не
  проверялось.
- Thermal: максимум 31.9 °C (`diagnostics-test4/10-thermal.txt`).
  Возврат в OrangeFox: 4/4 SHA (`artifacts/stage8/recovery-after-test4.json`).
  Сессия шла через serial-консоль; SSH не использовался.

### test5: backport upstream SMB5 v4 (патч 0003)

- В дерево ядра применён backport upstream SMB5 v4 (Robin Snyders / Casey
  Connolly, август 2026) — новый патч
  `kernel/patches/0003-qcom-smbx-backport-smb5-upstream.patch`: убраны
  записи Type-C/VBUS из SMB5 init, исправлен порядок USBIN probe, ICL
  500 мА, `ICL_STATUS` SMB5 `0x108`, без `*16`, шаги float/fast и
  charge status. Ядро собрано в QEMU/HVF госте aarch64:
  `artifacts/stage8/kernel/Image-smb5` SHA256
  `d3d5ccaec109ff50f8d7dfbec9975f415bc204b763bea6b08ee8b0bfe7030aba`
  (`artifacts/stage8/kernel/build-smb5*.log`, `RC=0`).
- Образ `artifacts/stage8/test5/boot.img` SHA256
  `3ba98abf6756ca059ad249966dc25a105d6f15e0df7a668191ab23411185d8bc`
  (85753856 байт, ядро `d3d5ccae…`, DTB `915e0824…`, initramfs
  `dfddd757…`); `fastboot boot` 00:31:49Z, `Sending`/`Booting OKAY`
  (`artifacts/stage8/fastboot-test5.log`).
- Зарядки нет: `pm8150b-charger` `ONLINE=0`, `STATUS=Discharging`,
  `CURRENT_MAX=50000`, `CURRENT_NOW=0`, `VOLTAGE_NOW=0`
  (`diagnostics-test5/07-power-trend.txt:15-20,66-71`); `qcom-battery`
  `CURRENT_NOW` −197753 мкА, `CAPACITY=81`
  (`diagnostics-test5/07-power-trend.txt:39-43,74-76`).
- Regdump (`/sys/kernel/debug/regmap/0-02/registers`,
  `diagnostics-test5/09-regdump-after.txt:6-35`): `110b=52`
  (bit6 `USBIN_SUSPEND_STS=1`, bit4=1, bit0=0), `1108=01` (AICL 50 мА),
  `1307=01`, `1308=04` (APSD CDP), `1310=10` (`PLUGIN_RT_STS=1`),
  `1380=d4`, `1365=b5`, `1065=07`, `1370=0a`, `1661=01`, `1070=50`,
  `1061=1e`.
- Touch: `goodix_ts` на `input3`/`event3`
  (`diagnostics-test5b/07-touch.txt:10,12-13,45-54`). Thermal: максимум
  32.3 °C (`diagnostics-test5/11-thermal.txt`).
- **Аномалия:** после снапшота пропал serial (~00:35:02Z), устройство само
  оказалось в OrangeFox к 00:36:12Z; команда `reboot` не отправлялась.
  Причина не установлена. Возврат сверен: 4/4 SHA256
  (`artifacts/stage8/recovery-after-test5.json`).

### test5b: повторные read-only измерения на test5

- Тот же образ test5, загружен повторно 04:36:06Z
  (`artifacts/stage8/fastboot-test5b.log`).
- IIO `pmic@2` (`iio:device1`): `usbin_v=4675424` мкВ,
  `usbin_i=137089→116457` мкА (`diagnostics-test5b/03-iio.txt:25-28`).
  `tcpm-source-psy` `ONLINE=1`, `VOLTAGE_NOW=5000000`, `[C] PD PD_PPS`
  (`diagnostics-test5b/04-typec.txt:13-20`); `port0` — `device`/`sink`/`normal`
  (`:26-29`).
- Регистры стабильны `t0=t1`: `1310=10`, `110b=52`, `1108=01`,
  `1365=b5`, `1065=07`, `1380=d4` (`diagnostics-test5b/02-regs-core.txt:33,43,54,57`,
  `10-regs-repeat.txt:33,43,54,57`).
- Вручную отправлен `reboot` 04:40:41Z → OrangeFox через 24 с
  (`artifacts/stage8/reboot-return-test5b.log`), 4/4 SHA256
  (`recovery-after-test5b.json`).
- Вывод: VBUS на USBIN есть (4.675 В, 116–137 мА), но USBIN находится в
  suspended после AICL-коллапса на слабом источнике (Mac USB, CDP 500 мА).

### test6: 0003 + первая версия 0004 (0x365)

- Ядро `artifacts/stage8/kernel/Image-smb6` SHA256
  `b100f154a621035b2621cd51f02a4ceb5ad935fdf48e432c2c96d7b6a5c58429`
  (патчи `0003` + первая версия локального `0004`: только
  `USBIN_LOAD_CFG 0x65→0x365`); образ `test6/boot.img` SHA256
  `d8328c56a941f09ca61f3d82ec9cbac09691df2b55c4451a63cfc5b0141186ec`.
- `1365=a5` — фикс `0x365` сработал (запись больше не уходит в `0x1065`);
  но `1380=d4` — bit7 остался, потому что маска `0004` ещё не включала
  `SUSPEND_ON_COLLAPSE_USBIN_BIT`
  (`diagnostics-test6/02-regs-t0.txt:29,32`, `02-regs-t1.txt:29,32`).
- Зарядки нет: charger `ONLINE=0`, `Discharging`; `qcom-battery`
  `CURRENT_NOW` −187011→−262695 мкА, `CAPACITY=66`
  (`diagnostics-test6/04-power-trend.txt:41,44,52-57`, t1). Touch —
  `event3`; thermal — максимум 31.9 °C (`diagnostics-test6/09-thermal.txt`).
- Возврат в OrangeFox ~25 с, 4/4 SHA256
  (`artifacts/stage8/recovery-after-test6.json`).

### test7: 0004 с явным сбросом bit7 (маска `SUSPEND_ON_COLLAPSE_USBIN_BIT`)

- Ядро `artifacts/stage8/kernel/Image-smb7` SHA256
  `7eb1ce985b5f9f865cc9f8e41c69c8a16df913c37a3160954f23afee77081cca`
  (`0004`: `USBIN_LOAD_CFG 0x65→0x365` и
  `SUSPEND_ON_COLLAPSE_USBIN_BIT` в mask, отсутствует в val — явный сброс
  bit7); образ `test7/boot.img` SHA256
  `b159d80fe34bb8bb2353e1612fddfbebf7910387224dd757cfb45c60528ddac7`,
  `fastboot boot` 05:07:14Z (`artifacts/stage8/fastboot-test7.log`).
- **Зарядка пошла:** `pm8150b-charger` t0 `ONLINE=1`,
  `STATUS=Charging`, `CURRENT_MAX=50000`, `CURRENT_NOW=53845`,
  `VOLTAGE_NOW=4570576`, `USB_TYPE=Unknown SDP DCP [CDP]`; t1 `ONLINE=1`,
  `STATUS=Charging`, `CURRENT_MAX=150000`, `CURRENT_NOW=153435`,
  `VOLTAGE_NOW=4387888` (`diagnostics-test7/04-power-trend.txt:52-57,83-88`).
  `qcom-battery` t0 `STATUS=Not charging`, `CURRENT_NOW=-195800`,
  `CAPACITY=65`; t1 `STATUS=Charging`, `CURRENT_NOW=-66894`,
  `CAPACITY=65` (`:35,41,44,59-61`, t1).
- Регистры: `110b=95` (bit4=1, bit0=1, bit6=0), `1380=54` (bit7=0),
  `1108` `01→03`, `1107` `01→03`, `1370=1e`, `1310=10`, `1365=a5`,
  `1065=07`, `1340=00`, `1042=01`
  (`diagnostics-test7/02-regs-t0.txt:12,14,29,31,32`, `02-regs-t1.txt:12,14,29,31,32`).
- IIO: `usbin_v` 4572656→4383728 мкВ, `usbin_i` 10769→30817 мкА
  (`diagnostics-test7/03-iio.txt:13,15,38,40`). Touch — `event3`
  (`diagnostics-test7/08-touch.txt:10,12-13,47-56`); thermal — максимум
  32.6 °C (`diagnostics-test7/09-thermal.txt:29`).
- Возврат: `reboot` 05:09:10Z → recovery 05:09:33Z (23 с; в логе
  `recovery_after=21s`), 4/4 SHA256
  (`artifacts/stage8/reboot-return-test7.log`,
  `recovery-after-test7.json`).
- `CAPACITY=65` **не выросла** за 30 с наблюдения — требуется более
  длительное подтверждение роста ёмкости.

### test8–test11: Goodix 0005–0007 и DTS `tp_active`

- **test8 (0005-goodix-ts-stability).** Патч: выбор `pmx_ts_active` вместо
  `default` в pinctrl, `msleep(300)` в `power_on`, 3 повтора чтения
  cfg/hw init с `goodix_hw_reset`, `ts_err` → `pr_err`. Ядро
  `artifacts/stage8/kernel/Image-goodix` SHA256
  `99e2e85d57c4e927242e1c55e0fbb1dfff9f299ad970bf9d3c4404b49cb927ad`
  (лог `build-goodix.log`, `RC=0`); образ `test8/boot.img` SHA256
  `39b6ff67b3c56cd55e6f052b0f71bbe104bc0b4fa404b9cc618855af4a5b03ba`,
  DTB `915e0824…`. Холодный старт `coldstart8/A`: SSH OK, boot_id
  `bf7fb1a1-48e6-4d6f-b3e2-3291fcdb4234`; touch **fail** — `goodix_ts`
  не зарегистрирован, `event3`/`input3` нет; в dmesg `doze mode disable
  FAILED`, `pkg:0 pid contrast FAILED`, `pkg:1 sensor id contrast FAILED`,
  `ERROR, none suitable normal_pkg exist in cfg_bin`,
  `get reg and cfg from cfg_bin FAILED, r:-22, try:1..3`, `update fw then
  retry` и ошибка записи `0x6f68` (`coldstart8/A/08-touch.txt:11-51`);
  `panel_*` пустые. Возврат 25 с, 4/4 SHA256.
- **test9 (0005 + 0006-goodix-ts-power-sequence).** Патч: `devm_gpio_request`
  для 54/98/100/122 до `direction_output`, удержание reset low при
  включении rail, `vdd` → `avdd` с паузами 10/5 мс, DTS `power-on-delay-us`
  (300 мс), reset pulse 10 мс low → 100 мс high, power-off settle и
  retry через power-cycle, проверка rc при отключении doze. Ядро
  `artifacts/stage8/kernel/Image-goodix2` SHA256
  `b175fd34d20e78c99dfc43606c5504208f4086ecad211208797899d271226187`
  (`build-goodix2.log`, `RC=0`); образ `test9/boot.img` SHA256
  `f3a25cc9c3611289b03d241f9ad9a2b4b5f5457e65ba9e57c5fe30cce6e1a3ab`,
  DTB старый `915e0824…` (без `tp_active` для 98/100). Холодный старт
  `coldstart9/A`: SSH OK, boot_id `eacef686-943a-40e4-9fd6-005881b7ca6d`;
  touch **fail**, `input3`/`event3` нет; `pkg:0 pid contrast FAILED`
  (мусор `\x7f\x8c\xcap`), `pkg:1 sensor id contrast FAILED`, `r:-22`
  try 1..3, `doze mode disable FAILED` (`coldstart9/A/08-touch.txt:11-44`);
  pinmux: 54/122 у `0-005d`, 98/100 `MUX UNCLAIMED`
  (`:99-105`); `panel_*` пустые, `gpio122 in low`. Возврат 26 с, 4/4 SHA256.
- **test10 (0006 + DTS `tp_active`).** В `kernel/raphael-p0.dts` добавлен
  оверлей `&tp_active { pins = "gpio122", "gpio54", "gpio98", "gpio100"; };`
  — DTB `798f59e3a71c96259351ef4a26b6bd870b2f442dc1c263d40a283596a4f4d3e6`.
  Образ `test10/boot.img` SHA256
  `1f396bbcd4ccf7370978680bb0244f985089315d0f017ee94ac6ef7c19496e48`
  (ядро `b175fd34…`, DTB `798f59e3…`). Холодный старт A: SSH OK (только
  после поиска link-local), boot_id `c4df1f26-f6a7-4585-a48e-5337149de07b`;
  touch **ok**: `input: goodix_ts as .../input3` на 1.150548 с, `event3`
  присутствует, `panel_vendor=1`, `panel_color=2`, `panel_display=8`,
  pinmux 54/98/100/122 → `0-005d`, gpio54/98/100 out high, gpio122 in high
  (`coldstart10/A/08-touch.txt`, `06-timing.txt:18-23,47-51`); в dmesg
  остаётся `pkg:1 sensor id contrast FAILED (i2c:1 vs cfg:0)` и
  `pkg:0 fw_mask ... NULL, Skip!!`, probe завершается. Холодный старт B
  того же образа: touch **fail** — `doze mode disable FAILED`, `pid
  contrast FAILED`, `r:-22` try 1..3, `input3`/`event3` нет
  (`coldstart10/B/08-touch.txt:11-44`, `06-timing.txt:17-21,45-51`),
  boot_id `e52869c1-4737-4980-8f23-0fcd99369bd1`. Оба возврата 40/41 с,
  4/4 SHA256.
- **test11 (0007-goodix-ts-robust-init).** Патч: паузы 50/20/50 мс,
  reset 20 мс low → 300 мс high, retry 6 с линейным backoff 200–1000 мс,
  опрос PID 10×50 мс. Ядро `artifacts/stage8/kernel/Image-goodix3` SHA256
  `4c68e883bda2a20706d1697dfce2aa429bf3e0453e4eea4031b6163995da4b03`
  (`build-goodix3.log`); образ `test11/boot.img` SHA256
  `6fd68742c9797c0e1806d93694e6a19d67a301d05b36a114300f98c30aee913d`,
  DTB `798f59e3…`. Холодный старт `coldstart11/A`: SSH OK, boot_id
  `e29df0c5-cba7-4423-ad84-1e6390be69c7`; touch **fail**: `IC not ready
  after 10 polls (500 ms), reg:0x4535` ×6, `r:-11` try 1..6, `doze mode
  disable FAILED`, `input3`/`event3` нет, `panel_*` пустые (`\0`),
  gpio54/98/100 out high, `gpio122 in low` (`coldstart11/A/08-touch.txt:
  9-27,91-101`). Возврат 56 с, 4/4 SHA256.

### test12: Goodix firmware update, холодные старты A–C и физическое касание

- **Причина холодной нестабильности и штатный путь.** В `recovery-dmesg/`
  стоковый recovery в том же случае (IC не готов после полного выключения,
  doze/PID/sensor недоступны) запускает Goodix firmware update:
  `get reg and cfg from cfg_bin FAILED, update fw then retry`
  (`artifacts/stage8/recovery-dmesg/dmesg.txt:1368`),
  `Request firmware image [goodix_gt9886_fw_f11.bin]` (`:1379`),
  `Firmware needs to be updated` (`:1457`), `goodix_load_isp`
  (`:1477,1507`), flash subsystem 1…10 (`:1508`…`:1679`),
  `Firmware update successfully` (`:1685`), затем
  `PID:9886, VID:0x03 0x04 0x02 0x27` (`:1768,1770`). Повторная проверка
  конфигурации: `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y` в
  `kernel/config/full.config` (SHA256
  `37dae74bcbc0fd255d60e959f1e36ffdf9dbdbf37d596b47190aff2acef9b819`,
  `configs/stage4.json` обновлён; `olddefconfig` в госте даёт `UPDATE=y`,
  в логе сборки собирается `goodix_gtx8_update.o`,
  `artifacts/stage8/kernel/build-goodix4.log:57,153`, `RC=0`). В
  `0007-goodix-ts-robust-init.patch` при `UPDATE=y`
  `GOODIX_CFG_RETRY_TIMES=1` — одна попытка cfg, затем update fw, затем
  retry; SHA256 патча `55fa0ce30303726e2ccfddc35b5a0751f4c4ea1cafd54040cda7d8c4fe3c61ca`.
- **Сырьё firmware.** Стоковый `goodix_gt9886_fw_f11.bin` (88320 байт,
  SHA256 `aa09641ea29d090d4a726eced20d0c206ae5f5a13ef98335353bbf50c6744d36`,
  VID `03 04 02 27`, checksum `0x2c5c`, PID 9886) извлечён из `.rodata`
  kernel OrangeFox recovery (`recovery.img` из backup, kernel offset
  21732340; проверено чтением backup: байты и SHA совпадают). Хранится
  вне Git: `artifacts/stage8/firmware/goodix_gt9886_fw_f11.stock.bin`.
  Альтернативы **не использованы**: MiCode/Xiaomi_Kernel_OpenSource
  `raphael-p-oss` commit `663db50e…` ihex (VID 13, SHA
  `06c5188e…`; локальная копия `firmware/goodix_gt9886_fw_f11.bin`) и
  MIUI stock TGZ (VID 23, SHA `e33a660d…`).
- **initramfs и образ test12.** `artifacts/stage8/initramfs-slim3-cfg-fw.cpio.zst`
  SHA256 `ea6e8b3fa7887cfe2339b3a918ec0acf4c72e25d073dc64ad6efbcbfeb9dcda7`
  содержит `usr/lib/firmware/goodix_gt9886_cfg_f11.bin` (`fb5747…`) и
  `goodix_gt9886_fw_f11.bin` (`aa0964…`). В `kernel/raphael-p0.dts`
  оверлей `&tp_active` **откачен** к стоковому (только
  `gpio122`/`gpio54`), DTB снова
  `915e082493c16c9fe761605b9c8e3eab5d39fe37ae0ebff614cec33496f9bdb7`
  (старый `798f59e3…` — `raphael-p0.dtb.prev4`). Ядро
  `artifacts/stage8/kernel/Image-goodix4` SHA256
  `5c0cbcb5e7ba48fd045fdf730fb24f125a6c4346ca43a86a048042e2dcbdf54d`.
  Образ `artifacts/stage8/test12/boot.img` SHA256
  `ce4f284ca858c82b5d6468edfef390b87b6e3c024580100d05acc106887eb8b7`,
  85889024 байта (`manifest.json`).
- **Cold A (test12/, первый запуск fw-update).** boot_id
  `6a71f6b7-720d-46fd-b29c-f2aef63c0dfd`. `goodix: IC not ready after 10
  polls (500 ms), reg:0x4535` → `update fw then retry` на kernel +1.770 с
  (`08-touch.txt:38-41`) → `IC ready after 1 poll(s) (0 ms)` на +21.091 с
  (≈19.3 с update) → `input: goodix_ts ... input3` на +21.310 с
  (`08-touch.txt:43-49`, `06-timing.txt`). `fwupdate`: `fwversion
  PID:9886 VID:03 04 02 27 SENSOR_ID:1`, `progress: 100`,
  `result: success` (`08-touch.txt:121-123`); pose/chip `PID:9886`,
  `VID:03 04 02 27` (`:126-129`); panel 1/2/8 (`:82-86`); gpio122 in high
  (`:137`). Startup 8.853 с (`01-boot.txt:12`); SSH OK
  (`05-ssh.txt`; ранний wait-loop стучался по старому link-local, реальный
  адрес — link-local из `06-timing.txt`); charger
  `online=1 Charging 81%`, thermal max 33.8 °C (`04-checks.txt:167-187`);
  panic/oops нет (`04-checks.txt`). Возврат `reboot` → recovery +57 с
  (`T_reboot_sent` 1798020870 → `T_recovery_adb` 1798020927; в
  `06-timing.txt` `T_reboot_sent` 1798020846 и +81 с — известное
  расхождение, верны epoch-файлы), 4/4 SHA (`06-timing.txt`,
  `07-backup-sha.txt`, `recovery.json`).
- **Cold B (test12/B/).** boot_id `19f7f9e2-6b3e-493e-ac00-599b30b0447f`.
  fw update **не потребовался**: `IC ready after 1 poll(s)` на +1.142 с
  (`B/08-touch.txt:10`), `input3` на +1.319 с (`B/08-touch.txt:14`,
  `B/06-timing.txt:28-33`); Startup 7.680 с (`B/01-boot.txt:11`), SSH OK
  (`B/05-ssh.txt`), charger Charging 82%, thermal max 34.9 °C
  (`B/06-timing.txt:24-25`), panic/oops нет (`B/04-checks.txt`). Возврат
  +56 с (epoch `T_reboot_sent`/`T_recovery_adb`), 4/4 SHA
  (`B/07-backup-sha.txt`, `B/recovery.json`).
- **Cold C (test12/C/).** boot_id `b88996a5-91c9-4b86-bba8-dad1ae9f9bf5`;
  после неудачной attempt1 (ждали fastboot 300 с, телефон остался в
  recovery, `C/attempt1/wait-fastboot.txt`) повторён с ручного входа в
  fastboot. fw update снова сработал: `IC not ready` → update → `IC ready
  after 1 poll(s)` на +21.091 с (`C/08-touch.txt:10-17`) → `input3` на
  +21.296 с (`C/08-touch.txt:21`, `C/06-timing.txt:28-39`); `fwupdate`
  success, VID 03 04 02 27 (`C/08-touch.txt:83-90`), panel 1/2/8
  (`C/06-timing.txt:45`), gpio122 in high (`:44`). Startup 7.684 с
  (`C/01-boot.txt:12`), SSH OK (`C/05-ssh.txt`), charger Charging 82%,
  thermal max 34.9 °C (`C/06-timing.txt:23-24`), panic/oops нет. Возврат
  +56 с, 4/4 SHA (`C/07-backup-sha.txt`, `C/recovery.json`).
- **Холодный старт №4 и физическое касание (test12/touch-warm/).**
  boot_id `f195cf16-197d-44bd-83de-6222289b1e2a`; fw update был
  (`IC ready` +21.061 с, `input3` +21.256 с, `touch-warm/03-dmesg-goodix.txt`);
  SSH link-local не ответил (ping6 нашёл только Mac, `ping6.txt`), съём
  выполнен через serial-консоль. Захват `/dev/input/event3` 30 с →
  163512 байт, 6813 событий, span 29.797 с; `BTN_TOUCH` 58 down / 58 up,
  `ABS_MT_SLOT` 1080 (слоты 0..3), X 5..1075, Y 4..2339, `TRACKING_ID`
  -1..126 (`touch-warm/touch-summary.txt`; проверено пересчётом
  `touch12.bin`); panel 1/2/8, IRQ `msmgpio 122 Edge`, gpio122 in high,
  `EV=b`, `event3`. Возврат +24 с, 4/4 SHA (`touch-warm/07-backup-sha.txt`,
  `touch-warm/recovery.json`).

Итог по Goodix: холодная нестабильность решена штатным firmware update
(стоковый fw, `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y`, retry=1).
Ранние наблюдения test8–test11 (ниже) — история диагностики: без
update-пути IC после полного выключения оставался в doze; test12
показал 3/3 холодных старта с `input3` и физические события на 4-м
старте. Warning `pkg:1 sensor id contrast FAILED` и `pkg:0, fw_mask ...
NULL` остаются, но не блокируют probe. Статус touchscreen — `pass`.

### Холодные старты и smoke-тест

- **Три холодных старта на образе test7** (`b159d80f…`,
  `coldstart/cycle1..3`): все 3/3 дошли до SSH, boot_id каждый раз новые
  (`4bcb2624…`, `c3f1b552…`, `c7e6d932…`), после каждого возврат в
  OrangeFox и 4/4 SHA256 (`coldstart/cycleN/07-backup-sha.txt`).
  Формально критерий «3/3 доходят до SSH» выполнен, но touch: cycle1 —
  `goodix_ts` на `input3` (1.144875 с), cycle2 и cycle3 — только
  `Unable to get pinctrl`, `input3`/`event3` нет
  (`coldstart/cycle3/06-timing.txt:25-28`). То есть 2/3 холодных старта
  без touch; физическое касание на холодном старте не снималось.
- **Холодные старты test12** (`artifacts/stage8/test12/`, `B/`, `C/`):
  3/3 дошли до SSH, новые boot_id (`6a71f6b7…`, `19f7f9e2…`,
  `b88996a5…`), Startup 8.853/7.680/7.684 с, touch `input3` 3/3
  (A/C — после fw update ≈19.3 с, B — без update, +1.319 с), возвраты
  +57/+56/+56 с и 4/4 SHA256. Дополнительный холодный старт
  `touch-warm` (boot_id `f195cf16…`, fw update, физическое касание,
  возврат +24 с, 4/4 SHA) — см. test12 выше.
- **Холодные старты test8–test11**: каждый цикл доходил до SSH и
  возвращался с 4/4 SHA256; touch после фиксов поднимался только в 1 из 5
  циклов (test10 A), в test8 A, test9 A, test10 B, test11 A — fail.
  Это история до включения fw-update пути; в test12 проблема решена.
- **Smoke-тест** (`diagnostics-smoke7`, `fastboot-smoke7.log`,
  `reboot-return-smoke7.log`, `recovery-after-smoke7.json`): на образе
  test7 запущена 30-минутная нагрузка 8 CPU-циклов + memory-цикл
  (`smoke-pids.txt`, `smoke-load.log`). `samples=61`, длительность
  `1817.06 с` (~30.3 мин, `summary.txt:1-2`). Максимумы: CPU
  `cpu6-top-thermal` 85.7 °C (< passive 90), GPU 58.8 °C (< passive 85),
  cluster 77.6 °C (< hot 90), PMIC `pm8150` 61.852 °C (< passive 95),
  battery 41.0 °C; `stop_threshold_violations=none`, passive/hot/critical
  не достигнуты (`summary.txt:36-42`). Panic/oops/watchdog/reboot нет,
  `pids-alive` пуст после остановки, система осталась в multi-user
  (`08-final.txt`). Возврат: `reboot` 06:01:30Z → OrangeFox 06:01:54Z,
  `recovery_after=23s`, 4/4 SHA256 (`reboot-return-smoke7.log`,
  `recovery-after-smoke7.json`). Thermal control — `pass`.
  **Оговорка:** smoke выполнялся на test7, до конфигурации Goodix
  fw-update (test12); он проверял платформу и термику, поэтому для
  закрытия этапа 8 засчитан с этой оговоркой.

### Зарядка: хаб, длительное окно и финализация

- Root cause и патчи `0003`+`0004` описаны в разделах ниже; на test7
  зарядка пошла. Дополнительно снято 10-минутное окно на test7
  (`diagnostics-test7-long/power-trend-10min.txt`): `Charging`,
  charger `CURRENT_NOW` ~202–204 мА при `CURRENT_MAX=200000`, capacity 66
  (без роста за 10 мин), `qcom-battery CURRENT_NOW` отрицательный (знак FG);
  возврат/сверка 4/4 SHA (`backup-shasum-check.txt`).
- Окно с питанием хаба (`diagnostics-charge-hub/`): `charge-window-final.log`
  содержит 90 сэмплов с шагом 10 с (U=120.77…1017.15 с), `Charging` на
  обоих psy; charger `CURRENT_NOW` вырос с 302660 до 652030 мкА
  (строка 53), `CURRENT_MAX` — до 550000 мкА; battery `CURRENT_NOW`
  положительный (до 356445 мкА), capacity 53 → 54 (строка 40) → 55
  (строка 75). `state-before.txt` — capacity 53, `state-final.txt` —
  capacity 55, charger `CURRENT_NOW=553415`, `CURRENT_MAX=550000`,
  battery `CURRENT_NOW=280273`. В `08-final.txt` smoke-теста (после
  30-минутной нагрузки) снова `capacity=53` при `status=Charging`,
  battery `current_now=56152`, charger `current_now=302660` — требуется
  отдельное наблюдение FG/ёмкости, но штатная зарядка идёт.
- Статус зарядки — **`pass`** по `docs/test-methods.md` §5: положительный
  ток через штатный psy, отдельные логи состояния, рост capacity в окне
  хаба; запись/управление током не выполнялись.

### Физическое касание (test7, warm)

- На test7 снят `/dev/input/event3` (`diagnostics-touch/touch-summary.txt`):
  52032 байт, 2168 событий `struct input_event` за 11.05 с. Подсчёт:
  `BTN_TOUCH` value0=21 / value1=20, `ABS_MT_SLOT` 396, `POSITION_X` 578
  (19..1066), `POSITION_Y` 642 (12..2331), `TRACKING_ID` 53 (−1..36),
  слоты 0..2 (3 слота), `EV_SYN` 458; `ABS_X/ABS_Y` и давления нет.
  Координаты в пределах панели 1080×2340, multi-touch до 3 слотов,
  `BTN_TOUCH` down/up сбалансирован.
- На test12 (`touch-warm`, холодный старт с fw update) снят
  `/dev/input/event3` за 30 с: 163512 байт, 6813 событий, span 29.797 с,
  `BTN_TOUCH` 58 down/58 up, `ABS_MT_SLOT` 0..3 (4 слота), X 5..1075,
  Y 4..2339, `TRACKING_ID` −1..126 (`touch-warm/touch-summary.txt`).
  Оба съёма подтверждают драйвер, evdev и координаты физически; статус
  touchscreen — `pass`.

### Разбор `fb0: framebuffer is not in virtual address space`

- В логах test1 и холодных стартов есть только предупреждения
  `fb0: sys_imageblit/fillrect: framebuffer is not in virtual address space`
  (`diagnostics-2026-12-23/11-dmesg.txt:579-580`; `coldstart/cycle1/02-dmesg.txt:580,586`).
  Причина — `msm_fbdev.c` не выставляет `FBINFO_VIRTFB`, поэтому
  generic fbcon использует vmalloc-путь для `sys_imageblit/fillrect` и
  печатает warn; при этом DRM DSI-1 connected/enabled, `msmdrmfb`
  1080×2340, fbcon рисует и владелец видит консоль (test1, test7).
  Предупреждение косметическое; фикс — одна строка `FBINFO_VIRTFB` в
  `msm_fbdev.c`, но пересборка не делалась.

### Возвраты test2–test12, coldstart и smoke

- test2: `reboot` 2026-12-22T23:24:46Z → recovery через 24 с
  (`artifacts/stage8/reboot-return-test2.log`), 4/4 SHA
  (`recovery-after-test2.log`, `recovery-after-test2.json`).
- test3: 4/4 SHA (`recovery-after-test3.log`,
  `recovery-after-test3.json`).
- test4: 4/4 SHA (`recovery-after-test4.json`); отдельного лога
  времени возврата нет.
- test5: 4/4 SHA (`recovery-after-test5.json`); устройство само перешло
  в OrangeFox без команды `reboot` (аномалия, см. выше).
- test5b: `reboot` 04:40:41Z → recovery через 24 с
  (`reboot-return-test5b.log`), 4/4 SHA (`recovery-after-test5b.json`).
- test6: ~25 с, 4/4 SHA (`recovery-after-test6.json`).
- test7: `reboot` 05:09:10Z → recovery 05:09:33Z (`recovery_after=21s`),
  4/4 SHA (`reboot-return-test7.log`, `recovery-after-test7.json`).
- test7-long: 4/4 SHA (`diagnostics-test7-long/backup-shasum-check.txt`).
- test8–test11: возвраты 25/26/40–41/56 с, во всех 4/4 SHA256
  (`coldstart8/A/06-timing.txt:36-39`, `coldstart9/A/06-timing.txt:44-50`,
  `coldstart10/A/06-timing.txt:26-32`, `coldstart10/B/06-timing.txt:24-30`,
  `coldstart11/A/06-timing.txt:24-30`).
- coldstart cycle1–3: 4/4 SHA256 (`coldstart/cycle1..3/07-backup-sha.txt`,
  `recovery.json`), `slot_or_super_nodes=absent`.
- smoke7: `reboot` 06:01:30Z → recovery 06:01:54Z (`recovery_after=23s`),
  4/4 SHA (`reboot-return-smoke7.log`, `recovery-after-smoke7.json`).
- test12 A/B/C, touch-warm: возвраты +57/+56/+56/+24 с, во всех 4/4
  SHA256 (`test12/06-timing.txt`, `test12/B/T_reboot_sent.epoch`,
  `test12/B/T_recovery_adb.epoch`, `test12/C/06-timing.txt`,
  `test12/touch-warm/T_reboot_sent.epoch`,
  `test12/touch-warm/T_recovery_adb.epoch`,
  `test12/*/07-backup-sha.txt`, `test12/*/recovery.json`).
  test12 C attempt1: `C/attempt1/wait-fastboot.txt` — 300 с опроса без
  fastboot, телефон остался в recovery; цикл повторён.
- Записей в разделы, wipe, flash/erase и выбора System не было.

**Этап 8 закрыт 2026-12-23 по критериям выхода** (фиксация — после
подтверждения пользователем): 3/3 холодных старта test12 A/B/C дошли до
SSH (`touch` 3/3 `input3`, физическое касание на `touch-warm`); все P0
имеют `pass` с логами (экран — `pass` P0, регулировка яркости остаётся
P1/`untested`; UFS — чтение, запись не проверялась); smoke 30 мин на
test7 без critical trip/аварий/reboot; зарядка штатным путём; возвраты
4/4 SHA256. Оговорки: smoke выполнен на test7 (до Goodix fw-update);
долговременное наблюдение FG/capacity и P1-яркость — отдельные задачи.

## 2. Какие исходники изучены

- Downstream-ядро `6.16.9` (`qaz6750/linux-downstream`, commit
  `1c2fe67fb1618b04732a1811c7a21d8ad3fabd31`) и конфигурация
  `kernel/config/full.config`, `artifacts/stage4/full/config` — по
  [kernel.md](../kernel.md).
- Локальные копии архивных исходников Nura в `artifacts/nura-refs/`
  (вне Git): `goodix_ts_core.c`, `goodix_cfg_bin.c`, `goodix_ts_i2c.c`,
  `goodix_gtx8_update.c`, `dts`, `config`, `kgoodix`, `mm_goodix`.
- Стоковый `images/boot.img` из Fastboot TGZ V12.5.6.0.RFKCNXM
  (источник S24): SHA256
  `a7577d1df492027894a96c27c03331d0d8b73b20c518709f1fead0023c396ca6`,
  boot v1, page 4096, `kernel_size=43958745`, `ramdisk_size=0`,
  kernel-блоб `UNCOMPRESSED_IMG`. В `/vendor/firmware` стока файла
  `goodix_gt9886_cfg_f11.bin` нет (там только
  `goodix_gt9886_limit_f11_first.tporder` и `_second.tporder`;
  проверено по `vendor.raw.img` и `system/cust/persist`). Файл встроен
  в kernel-блоб стокового boot.img: offset 25629332 (file offset
  25633428), 1730 байт, checksum `0xc7` валиден, 2 пакета `normandy`
  `cfg_type=1` `pid=9886` `sensor_id=1/0` по 855 байт, SHA256
  `fb574709bfab642c134bcaa9c76edd3b01b91a5daeef90f04a5c730d09f057c7`.
  Извлечение:
  `artifacts/stage8/tools/extract_stock_cfg.py` (детерминировано 2×,
  проверяет SHA стокового boot, структуру и SHA cfg) →
  `artifacts/stage8/firmware/goodix_gt9886_cfg_f11.bin`.
- Стоковый recovery OrangeFox R11.1_4 (локальный backup `recovery.img`):
  dmesg (`artifacts/stage8/recovery-dmesg/dmesg.txt:1368,1379,1457,1477,1507,1508-1679,1685,1768`
  и `06-dmesg-goodix.txt`) фиксирует в том же случае `Firmware needs to
  be updated`, `goodix_load_isp`, flash subsystem 1…10,
  `Firmware update successfully`, `PID:9886, VID:0x03 0x04 0x02 0x27`.
  Стоковый `goodix_gt9886_fw_f11.bin` извлечён из `.rodata` kernel
  OrangeFox recovery (`recovery.img` backup, kernel offset 21732340;
  проверено чтением backup): 88320 байт, SHA256
  `aa09641ea29d090d4a726eced20d0c206ae5f5a13ef98335353bbf50c6744d36`,
  VID `03 04 02 27`, checksum `0x2c5c`; хранится вне Git в
  `artifacts/stage8/firmware/goodix_gt9886_fw_f11.stock.bin`.
  `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y` (`kernel/config/full.config`,
  SHA256 `37dae74b…`, `configs/stage4.json`); в `0007` при `UPDATE=y`
  `GOODIX_CFG_RETRY_TIMES=1` (SHA256 патча `55fa0ce3…`). Финальный
  initramfs — `artifacts/stage8/initramfs-slim3-cfg-fw.cpio.zst` SHA256
  `ea6e8b3f…` (cfg `fb5747…` + fw `aa0964…`).
- Тот же стоковый boot.img содержит appended FDT #0 (499823 байта,
  SHA256 `2a1ec87b98bf1c63f6f0a0fc3c5755b5503a701fb3b69184613069bb06d58db4`)
  — factory `base-0.dtb` восстановлен оттуда в
  `artifacts/stage8/firmware/base-0.dtb` (ранее в Git/на диске не
  хранился).
- Публичные альтернативы (для сравнения, **не использованы**):
  официальный Xiaomi OSS `MiCode/Xiaomi_Kernel_OpenSource`, ветка
  `raphael-p-oss`, commit
  `663db50e195a8a54c8565ac4ab0c6d9ba7d80db0`,
  `firmware/goodix_gt9886_cfg_f11.bin.ihex` декодируется в 1730 байт
  SHA256 `35f340a82045519f58372bb3d441173c496128e01b7d43faea753d6a53602992`
  (совпадает с `GengWei1997/firmware-xiaomi-raphael` @ `137fd064…`),
  отличается от стокового 33 байтами значений;
  `dabao1955/pmos_firmware_xiaomi_raphael` @ `cf9d303a…` — 1830 байт
  SHA256 `a5d7ab4a4e732aa643a6abc8c2d6735ee632d89caf0f5d75f7951c635bedc6a6`
  (происхождение не подтверждено; `pmaports` `firmware-xiaomi-raphael`
  тянет именно его). Используется стоковый `fb5747…`.
- Публичные альтернативы firmware **не использованы**: MiCode/Xiaomi
  OSS `raphael-p-oss` (commit `663db50e…`) ihex даёт fw с VID 13
  (локально `firmware/goodix_gt9886_fw_f11.bin`, SHA256
  `06c5188ed7acbc2daf672e701832de6eda5fce8f0eb651ae80bb83af75677e09`);
  MIUI stock TGZ — VID 23 (SHA `e33a660d…`). Используется стоковый
  `aa0964…` (VID `03 04 02 27`).
- Исходники `drivers/power/supply/qcom_smbx.c` и
  `include/dt-bindings/usb/pd.h` из дерева S23 — для разбора ONLINE и
  сборки test4 DTB.
- Upstream-серия SMB5 v2–v4 (Robin Snyders / Casey Connolly, август 2026):
  [v4 1/2](https://lkml.iu.edu/2608.2/07900.html),
  [v4 2/2](https://lkml.iu.edu/2608.2/07902.html); v3 — 2026-08-13,
  v2 — 2026-08-12. Проверено 2026-12-23: в mainline `linux` master SMB5
  ещё нет. Взяты правки: убраны записи Type-C/VBUS из SMB5 init,
  правильный порядок USBIN probe, ICL 500 мА, `ICL_STATUS` SMB5 `0x108`,
  без `*16`, шаги float/fast, charge status. Применены локально как
  `kernel/patches/0003-qcom-smbx-backport-smb5-upstream.patch`.
- Локальный патч `kernel/patches/0004-qcom-smbx-smb5-usbin-fixes.patch`
  поверх `0003`: `USBIN_LOAD_CFG 0x65→0x365` (запись шла в `0x1065`) и
  явный сброс `SUSPEND_ON_COLLAPSE_USBIN_BIT` (bit7) в маске AICL-опций
  SMB5. Обоснован регистрами test5/test6, в upstream не входит; патчи
  применяются последовательно, применение проверено `cmp`.
- Локальные патчи Goodix (`kernel/patches/0005-goodix-ts-stability.patch`,
  `0006-goodix-ts-power-sequence.patch`, `0007-goodix-ts-robust-init.patch`)
  и оверлей `&tp_active` в `kernel/raphael-p0.dts`
  (`pins = "gpio122","gpio54","gpio98","gpio100"`). Источник — локальный
  разбор кода downstream `goodix_driver_gt9886` и логов test8–test11;
  в upstream не отправлялись. Результаты: test10 A (0006 + DTB
  `tp_active`) — touch работает; test8, test9, test10 B, test11 —
  холодный отказ IC/doze. SHA256 патчей и ядер — в разделе 3.
- Логи новых циклов: `artifacts/stage8/coldstart/cycle1..3/`,
  `coldstart8/A/`, `coldstart9/A/`, `coldstart10/A|B/`,
  `coldstart11/A/`, `diagnostics-smoke7/`, `diagnostics-test7-long/`,
  `diagnostics-charge-hub/`, `diagnostics-touch/` (вне Git).
- Методика испытаний — [test-methods.md](../test-methods.md) (§5 для
  зарядки); критерии и статусы — [ROADMAP.md](../../ROADMAP.md) и
  [hardware-support.md](../hardware-support.md); предыдущие результаты —
  [stage-7.md](stage-7.md).

## 3. Какие файлы созданы или изменены

- Создан `docs/reports/stage-8.md` (этот отчёт).
- Обновлены `docs/hardware-support.md` (таблица «Наши измерения»),
  `docs/sources.md` (provenance cfg/fw и factory DTB), `docs/kernel.md`,
  `docs/recovery.md`, `CHANGELOG.md` и заголовок статуса в `ROADMAP.md`.
- В рабочем дереве изменён `kernel/raphael-p0.dts` (не закоммичен):
  фикс probe зарядки (`monitored-battery`, `power-supplies`), узлы
  Type-C/VBUS (`pm8150b_vbus`, `pm8150b_typec`, `connector`
  sink/device, `#include <dt-bindings/usb/pd.h>`); оверлей `&tp_active`
  (gpio122/54/98/100) для test10/test11 добавлялся, затем **откачен** к
  стоковому (остались только gpio122/gpio54) — DTB снова `915e0824…`;
  `usb_1_dwc3` не тронут.
- `kernel/config/full.config`: `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y`
  (SHA256 `37dae74bcbc0fd255d60e959f1e36ffdf9dbdbf37d596b47190aff2acef9b819`);
  `configs/stage4.json` обновлён на этот SHA (рабочее дерево, не закоммичено).
- Ранее в рамках этапа 8 добавлены `boot/shim-p0.S`,
  `kernel/raphael-p0.dts`,
  `kernel/patches/0002-arm64-dts-qcom-add-raphael-p0-dtb.patch`,
  `scripts/stage8/build_p0.py`, `tests/shim_host_p0.c`, а также
  `docs/test-methods.md` (коммиты `7aaa292`, `08bf093`).
- Добавлены новые патчи ядра (untracked, содержимое не менялось):
  `kernel/patches/0003-qcom-smbx-backport-smb5-upstream.patch` (backport
  upstream SMB5 v4) и `kernel/patches/0004-qcom-smbx-smb5-usbin-fixes.patch`
  (локальные фиксы `0x365` и сброс bit7); применяются последовательно,
  проверено `cmp`.
- Добавлены локальные патчи Goodix (untracked, поверх `0003`/`0004`):
  `0005-goodix-ts-stability.patch` (SHA256 `1515395928842b90db6aedff91ab46cc7b2125982982cbe974d218c53e94ebb1`),
  `0006-goodix-ts-power-sequence.patch` (`bea0193620db14d215d63d95bf7ff8aa425bfcccd2959c12aefbf2b864364157`),
  `0007-goodix-ts-robust-init.patch` (`55fa0ce30303726e2ccfddc35b5a0751f4c4ea1cafd54040cda7d8c4fe3c61ca`;
  при `UPDATE=y` retry=1).
- Артефакты в `artifacts/stage8/` вне Git:
  - DTB: `raphael-p0.dtb` (`915e0824…`, стоковый `tp_active`, test12),
    `raphael-p0.dtb.prev` (test1, `995de64d…`), `raphael-p0.dtb.prev2`
    (test2/test3, `c257997d…`), `raphael-p0.dtb.prev3` (test4–test9,
    `915e0824…`), `raphael-p0.dtb.prev4` (test10/test11 с `tp_active`,
    `798f59e3…`);
  - ядра SMB5: `kernel/Image-smb5` (`d3d5ccae…`), `Image-smb6`
    (`b100f154…`), `Image-smb7` (`7eb1ce98…`), логи сборки в QEMU/HVF
    госте `kernel/build-smb5.log`, `build-smb5-2.log`, `build-smb7.log`;
  - ядра Goodix: `kernel/Image-goodix` (`99e2e85d…`, 0005),
    `Image-goodix2` (`b175fd34…`, 0005+0006), `Image-goodix3`
    (`4c68e883…`, 0005–0007), `Image-goodix4` (`5c0cbcb5…`, 0005–0007 +
    UPDATE=y), логи `build-goodix.log`, `build-goodix2.log`,
    `build-goodix3.log`, `build-goodix4.log`;
  - образы и манифесты: `test1/` … `test11/` (`boot.img` и
    `manifest.json`; `hardware_boot_tested=false`), `test12/` (A),
    `test12/B/`, `test12/C/`, `test12/touch-warm/` (логи и recovery,
    образ `test12/boot.img` SHA256 `ce4f284c…`, `test12/manifest.json`);
  - initramfs: `initramfs-slim3-cfg.cpio.zst` (`dfddd757…`),
    `initramfs-slim3-cfg-fw.cpio.zst` (`ea6e8b3f…`, cfg+fw);
  - firmware: `firmware/goodix_gt9886_cfg_f11.bin` (`fb5747…`),
    `firmware/goodix_gt9886_fw_f11.stock.bin` (`aa0964…`, не в Git),
    `firmware/base-0.dtb` (`2a1ec87b…`); альтернативный OSS fw
    `firmware/goodix_gt9886_fw_f11.bin` (`06c5188e…`, не использован);
  - инструмент: `tools/extract_stock_cfg.py`;
  - логи: `diagnostics-test2/` … `diagnostics-test7/`, включая
    `diagnostics-test5b/`, `fastboot-test1..7.log` (включая
    `fastboot-test5b.log`), `reboot-return-test1..2.log`,
    `reboot-return-test5b.log`, `reboot-return-test7.log`,
    `recovery-after-test1..7.json` (включая `recovery-after-test5b.json`),
    `recovery-after-test2..3.log`; `coldstart/cycle1..3/`,
    `coldstart8/A/`, `coldstart9/A/`, `coldstart10/A|B/`,
    `coldstart11/A/`, `diagnostics-smoke7/`, `fastboot-smoke7.log`,
    `reboot-return-smoke7.log`, `recovery-after-smoke7.json`,
    `diagnostics-test7-long/`, `recovery-after-test7-long.json`,
    `diagnostics-charge-hub/`, `diagnostics-touch/`,
    `recovery-dmesg/`; новые — `test12/`, `test12/B|C|touch-warm/`.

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

```sh
# DTB: clang cpp + dtc (пересборка старого DTS даёт старый DTB бит-в-бит)
clang -E -nostdinc -undef -x assembler-with-cpp \
  -I ~/raphael/src/arch/arm64/boot/dts/qcom \
  -I ~/raphael/src/include kernel/raphael-p0.dts \
  | /opt/homebrew/bin/dtc -I dts -O dtb -o artifacts/stage8/raphael-p0.dtb -

# извлечение cfg из проверенного стокового boot.img
python3 artifacts/stage8/tools/extract_stock_cfg.py \
  "$STOCK/images/boot.img" \
  --out artifacts/stage8/firmware/goodix_gt9886_cfg_f11.bin

# сборка P0-образа
python3 scripts/stage8/build_p0.py \
  --soc-dtb artifacts/stage8/firmware/base-0.dtb \
  --dtb artifacts/stage8/raphael-p0.dtb \
  --initramfs artifacts/stage8/initramfs-slim3-cfg.cpio.zst \
  --out artifacts/stage8/test3

# загрузка test2…test7 (RAM), логи artifacts/stage8/fastboot-testN.log
fastboot boot artifacts/stage8/testN/boot.img

# сборка ядра в QEMU/HVF госте aarch64 (логи artifacts/stage8/kernel/build-smb5*.log,
# build-smb7.log; make в /home/builder/raphael/kbuild/full, RC=0)
# → arch/arm64/boot/Image, затем сборка образа:
python3 scripts/stage8/build_p0.py \
  --soc-dtb artifacts/stage8/firmware/base-0.dtb \
  --dtb artifacts/stage8/raphael-p0.dtb \
  --initramfs artifacts/stage8/initramfs-slim3-cfg.cpio.zst \
  --kernel artifacts/stage8/kernel/Image-smb7 \
  --out artifacts/stage8/test7

# regmap и IIO pmic@2 (test5/test5b/test6/test7, read-only):
cat /sys/kernel/debug/regmap/0-02/registers | \
  grep -iE '^(110b|1108|1107|1310|1340|1365|1370|1380|1042|1065):'
for dev in /sys/bus/iio/devices/iio:device*; do
  n=$(cat "$dev/name" 2>/dev/null)
  case "$n" in *pmic@2*) cat "$dev"/in_voltage_usbin_*_input ;;
  esac
done

# возврат через serial-консоль и сверка
reboot
shasum -a 256 -c SHA256SUMS
scripts/device-info.sh adb --verify-backup "$BACKUP"
```

```sh
# DTB с tp_active (test10/test11) → откат tp_active для test12:
#   в kernel/raphael-p0.dts удалён оверлей &tp_active (остались gpio122/gpio54);
#   пересборка DTB даёт 915e0824… (было 798f59e3… в prev4)
clang -E -nostdinc -undef -x assembler-with-cpp \
  -I ~/raphael/src/arch/arm64/boot/dts/qcom \
  -I ~/raphael/src/include kernel/raphael-p0.dts \
  | /opt/homebrew/bin/dtc -I dts -O dtb -o artifacts/stage8/raphael-p0.dtb -
# 0005 → Image-goodix; +0006 → Image-goodix2; +0007 → Image-goodix3;
# 0007 + full.config UPDATE=y → Image-goodix4 (QEMU/HVF гость, build-goodix4.log, RC=0;
# olddefconfig даёт CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y, собирается goodix_gtx8_update.o)

# initramfs с cfg и стоковым fw (в /usr/lib/firmware):
#   goodix_gt9886_cfg_f11.bin (fb5747…) + goodix_gt9886_fw_f11.bin (aa0964…)
#   → artifacts/stage8/initramfs-slim3-cfg-fw.cpio.zst (ea6e8b3f…)
python3 scripts/stage8/build_p0.py \
  --soc-dtb artifacts/stage8/firmware/base-0.dtb \
  --dtb artifacts/stage8/raphael-p0.dtb \
  --initramfs artifacts/stage8/initramfs-slim3-cfg-fw.cpio.zst \
  --kernel artifacts/stage8/kernel/Image-goodix4 \
  --out artifacts/stage8/test12

# холодный старт test12: fastboot boot закреплённого образа, затем read-only
fastboot boot artifacts/stage8/test12/boot.img
ssh -i artifacts/stage7/id_stage7 root@<link-local>%en7   # uname, boot_id, dmesg
cat /dev/input/event3 > /tmp/touch.bin                    # 30 с (test12 touch-warm)
# возврат: reboot; сверка 4 SHA256 и recovery.json
# (touch-warm: SSH link-local не ответил, съём через serial-консоль)
```

# smoke-тест (30 мин, 8 CPU + memory; лог artifacts/stage8/diagnostics-smoke7/)
# thermal-30m.log, smoke-load.log, start/08-final.txt, reboot-return-smoke7.log

# зарядка: диагностика в diagnostics-test7-long/ и diagnostics-charge-hub/
# (charge-window.log, state-before/after/final.txt, charge-window-final.log)
```

## 5. Какие тесты пройдены и их результат

Результаты — по логам в `artifacts/stage8/diagnostics-2026-12-23/`,
`artifacts/stage8/diagnostics-test2|test3|test4|test5|test5b|test6|test7/`,
`artifacts/stage8/test12/` и `artifacts/stage8/` (вне Git).

| Проверка | Результат | Основание |
|---|---|---|
| Загрузка | `pass` (RAM) | `fastboot-test1.log:2-3`; `01-uname.txt:5` — `6.16.9-alt-raphael #1 SMP ... aarch64`; `02-cmdline-uptime.txt:9` — `Xiaomi Mi 9T Pro`; `12-journal.txt:846,851` — `multi-user.target`, `Startup finished ... 8.074s`; `03-systemd.txt:5,9` — `degraded` только из-за `systemd-vconsole-setup` |
| Внутренняя память | `pass` (только чтение) | `05-block.txt:6,38-50` — `sda 53.5G`, `sdb`–`sde`; `11-dmesg.txt:585` — `[sda] Attached SCSI disk`; `14-ufs-read.txt:9-15` — 64 МиБ ×2, `dd rc=0`, 432 и 594 МБ/с. Запись не проверялась; тип контроллера требует уточнения (см. проблемы) |
| Экран | `pass` (P0; регулировка яркости — P1/`untested`) | `08-display.txt:11-22` — `card0-DSI-1` connected/enabled, `fb0` `msmdrmfb` 1080×2340, backlight `ae94000.dsi.0`; `11-dmesg.txt:536,542,583` — msm bound/Initialized/msmdrmfb; `16-backlight.txt:5-9` — brightness 1024/2047, type `raw`. Владелец визуально подтвердил консоль на test1 и test7 (наблюдение, не лог). `fb0: sys_imageblit/fillrect: framebuffer is not in virtual address space` (`11-dmesg.txt:579-580`; test12 `02-dmesg.txt:587-588`) — косметический warn (`msm_fbdev.c` не ставит `FBINFO_VIRTFB`), fbcon рисует; фикс не делался. Решение: P0-экран считается рабочим; изменение яркости — задача P1 и не блокирует P0 |
| Touchscreen | `pass` | Физические тесты: test7 warm (`diagnostics-touch/touch-summary.txt`: 52032 байта, 2168 событий `event3`, `BTN_TOUCH` 20/21, слоты 0..2, X 19..1066, Y 12..2331) и test12 `touch-warm` (163512 байт, 6813 событий, span 29.797 с, `BTN_TOUCH` 58/58, слоты 0..3, X 5..1075, Y 4..2339, `TRACKING_ID` −1..126; `test12/touch-warm/touch-summary.txt`). Драйвер/evdev/координаты: `input3`/`event3`, IRQ `msmgpio 122 Edge`, `panel_*` 1/2/8. Холодные старты test12: A/C — fw update (~19.3 с) → `IC ready` на +21.091 с → `input3` (+21.310/+21.296 с), B — без update, `input3` +1.319 с; 3/3 `input3`, fwupdate `result=success` VID `03 04 02 27` (`test12/08-touch.txt:38-49,121-123`, `test12/B/08-touch.txt:10-14`, `test12/C/08-touch.txt:10-21`); test12 `touch-warm` — fw update был, физические события сняты. История холодных отказов до fw-update (test7 cycle2/3, test8–test11) — в разделах 1 и 6 |
| USB | `pass` | `04-network.txt:7` — `usb0 UP 169.254.42.1/24`; `11-dmesg.txt:611-613` — gadget bound `a600000.usb`, `usb0`, CDC ACM `/dev/ttyGS0`; в test4 и test7 gadget также жив (`diagnostics-test4/04-dmesg.txt:606-607`, `11-misc.txt:112`; `diagnostics-test7/08-touch.txt:15`); coldstart cycle1–3 и test8–11: SSH/USB-сеть доступны; `11-dmesg.txt:707` — однократное `dwc3 ... request ... was not queued to ep1in` (аномалия) |
| SSH | `pass` | `03-systemd.txt:13-36` — `sshd` active; `12-journal.txt:852-853,881` — `0.0.0.0:22`, `[::]:22`, `Accepted publickey`. Холодные старты: test7 cycle1–3 — SSH 3/3, новые boot_id (`coldstart/cycleN/06-timing.txt`); test8–test11 — SSH OK в каждом цикле (`coldstart8/A/06-timing.txt:26-27`, `coldstart9/A:14`, `coldstart10/A:16`, `coldstart10/B:15`, `coldstart11/A:16`) |
| Зарядка | `pass` | test1–test6: см. историю ниже; test7 (0004): `ONLINE=1`, `Charging`, `CURRENT_NOW` 53845→153435, `USB_TYPE=CDP` (`diagnostics-test7/04-power-trend.txt`). `diagnostics-test7-long/power-trend-10min.txt`: `Charging`, charger ~202–204 мА, capacity 66 (без роста за 10 мин), возврат 4/4 SHA. `diagnostics-charge-hub/charge-window-final.log`: 90 сэмплов, `Charging`, charger ток до 652030 мкА (`:53`), `CURRENT_MAX=550000`, battery ток положительный до 356445 мкА, capacity 53→54 (`:40`)→55 (`:75`); `state-before.txt:47` — 53, `state-final.txt:47` — 55, charger `CURRENT_NOW=553415`, battery `CURRENT_NOW=280273`. В `diagnostics-smoke7/08-final.txt:15-23` после 30-мин нагрузки снова `capacity=53` при `Charging` и положительном токе (FG/ёмкость требует отдельного наблюдения). Штатный путь, ток не менялся → `pass` по `docs/test-methods.md` §5 |
| Thermal control | `pass` | 30-минутный smoke (`diagnostics-smoke7/summary.txt`): 61 сэмпл, `duration_s=1817.06` (~30.3 мин), CPU max 85.7 °C (`cpu6-top-thermal`, `< passive 90`), GPU 58.8 °C (`< passive 85`), cluster 77.6 °C (`< hot 90`), PMIC 61.852 °C (`< passive 95`), battery 41.0 °C; `stop_threshold_violations=none`, passive/hot/critical не достигнуты (`summary.txt:36-42`). Panic/oops/watchdog/reboot нет, multi-user сохраняется (`summary.txt`, `08-final.txt`), возврат 23 с и 4/4 SHA (`reboot-return-smoke7.log`, `recovery-after-smoke7.json`). Ранее: 28 зон читаются, trip points из DTB, максимумы 31.9–33.8 °C на test1–test7 |
| test2: DTS `monitored-battery` | probe исправлен, зарядка не идёт | `diagnostics-test2/06-power-trend.txt:7-8` — оба PSY; `04-dmesg.txt:512` — `Generation SMB5`, ошибок `Failed to get battery info`/`charger supply` нет; `06-power-trend.txt:19,35,41,44` — `ONLINE=0`, `Discharging`, −178.7→−176.8 мА, `CAPACITY=86`; touch fail как прежде (`04-dmesg.txt:488,593,697`) |
| test3: DTB + cfg Goodix | touch `partial` | `diagnostics-test3/04-dmesg.txt:614` — `input: goodix_ts ... input3`; `07-input.txt:37-46` — `EV=b`, `ABS`; `serial-extra.txt:6,8,12` — IRQ `msmgpio 122 Edge`, `gt9889`, SHA cfg; `serial-extra2.txt:5-7` — `panel_vendor=1`, `panel_color=2`, `panel_display=8`; физическое касание не проверялось |
| test4: DTS Type-C/VBUS | typec видит 5 В, зарядка не идёт | `diagnostics-test4/07-power.txt:56,59,63` — `tcpm-source-psy` `ONLINE=1`, 5000000, `[C] PD PD_PPS`; `08-typec-sysfs.txt:5-7` — sink/device/normal; `07-power.txt:16,32,38` — charger `ONLINE=0`, battery −180663 мкА; `06-typec-dmesg.txt:27-32` — `invalid property: 67`, `tx_sig` ×2 |
| test5: backport SMB5 v4 (0003) | зарядка не идёт, USBIN suspended | `diagnostics-test5/07-power-trend.txt:15-20,66-71` — `ONLINE=0`, `CURRENT_NOW=0`; `09-regdump-after.txt:12-13,24-27` — `110b=52` (bit6 `USBIN_SUSPEND_STS=1`), `1108=01` (AICL 50 мА), `1365=b5`, `1380=d4`, `1065=07`; аномалия: serial пропал ~00:35:02Z, устройство само в OrangeFox к 00:36:12Z, `reboot` не отправлялся |
| test5b: IIO/power/regs повтор | VBUS 4.675 В/116–137 мА, USBIN suspended; возврат 24 с | `diagnostics-test5b/03-iio.txt:25-28` — `usbin_v=4675424`, `usbin_i=137089→116457`; `04-typec.txt:13-17` — `ONLINE=1`, 5000000; `02-regs-core.txt:33,43,54,57` = `10-regs-repeat.txt` — `110b=52`, `1108=01`, `1365=b5`, `1380=d4`; `reboot-return-test5b.log` — 24 с |
| test6: 0003+0004 v1 (0x365) | `0x365` исправлен, bit7 остался, зарядки нет | `diagnostics-test6/02-regs-t0.txt:29,32` — `1365=a5`, `1380=d4`; `04-power-trend.txt:41,44,52-57` — `ONLINE=0`, −187011 мкА, `CAPACITY=66` (t0); возврат ~25 с, `recovery-after-test6.json` |
| test7: 0004 с bit7 в mask | зарядка пошла, capacity не выросла | `diagnostics-test7/04-power-trend.txt:52-57,83-88` — charger `ONLINE=1`, `Charging`, `CURRENT_NOW` 53845→153435, `USB_TYPE=[CDP]`; battery `Not charging`/`Charging`, −195800→−66894, `CAPACITY=65`; `02-regs-t0.txt:14,32` — `110b=95`, `1380=54`; возврат 23 с, `reboot-return-test7.log` |
| test8: 0005 Goodix | холодный touch fail | `coldstart8/A/08-touch.txt:11-51` — doze disable FAILED, PID/sensor contrast FAILED, `none suitable normal_pkg`, `r:-22` try 1..3, `update fw then retry` (запись `0x6f68` ERROR), `input3`/`event3` нет; SSH OK, возврат 4/4 SHA (`coldstart8/A/06-timing.txt:26-39`) |
| test9: 0005+0006 | холодный touch fail | `coldstart9/A/08-touch.txt:11-44,99-105` — `doze mode disable FAILED`, `r:-22`, pinmux 98/100 `UNCLAIMED`, `gpio122 in low`, `panel_*` пустые; SSH OK, возврат 4/4 SHA (`coldstart9/A/06-timing.txt:14,44-50`) |
| test10: 0006 + DTB `tp_active` | A touch ok, B fail | `coldstart10/A/08-touch.txt` — `input3` 1.150548 с, `event3`, `panel_vendor=1/color=2/display=8`, pin 54/98/100/122 → `0-005d`, gpio122 in high; `coldstart10/B/08-touch.txt:11-44` — doze/PID FAILED, `r:-22`, `input3`/`event3` нет; оба SSH OK, 4/4 SHA (`coldstart10/A/06-timing.txt:16-32`, `coldstart10/B/06-timing.txt:15-30`) |
| test11: 0007 | холодный touch fail (до fw-update) | `coldstart11/A/08-touch.txt:9-27,91-101` — `IC not ready after 10 polls (500 ms)` ×6, `r:-11`, doze disable FAILED, `panel_*` пустые, `gpio122 in low`, `input3`/`event3` нет; SSH OK, возврат 56 с, 4/4 SHA (`coldstart11/A/06-timing.txt:16-30`) |
| test12 A (cold #1, fw update) | `pass` | boot_id `6a71f6b7…`; IC not ready → fw update (~19.3 с) → `IC ready` +21.091 с → `input3` +21.310 с; `fwupdate` success VID 03 04 02 27; panel 1/2/8; gpio122 in high; Startup 8.853 с; SSH OK; charger Charging 81%; thermal 33.8 °C; panic нет; возврат +57 с, 4/4 SHA (`test12/06-timing.txt`, `01-boot.txt`, `04-checks.txt`, `07-backup-sha.txt`, `08-touch.txt`) |
| test12 B (cold #2) | `pass` | boot_id `19f7f9e2…`; fw update не потребовался (`IC ready` +1.142 с, `input3` +1.319 с); Startup 7.680 с; SSH OK; Charging 82%; thermal 34.9 °C; panic нет; возврат +56 с, 4/4 SHA (`test12/B/06-timing.txt`, `B/08-touch.txt`, `B/recovery.json`) |
| test12 C (cold #3) | `pass` | boot_id `b88996a5…`; fw update снова (~19.32 с) → `IC ready` +21.091 с → `input3` +21.296 с; Startup 7.684 с; SSH OK; Charging 82%; thermal 34.9 °C; panic нет; возврат +56 с, 4/4 SHA; attempt1 — 300 с ожидания fastboot без результата (телефон в recovery), цикл повторён (`test12/C/attempt1/wait-fastboot.txt`, `C/06-timing.txt`) |
| Cold start #4 + touch (test12/touch-warm) | `pass` | boot_id `f195cf16…`; fw update → `IC ready` +21.061 с → `input3` +21.256 с; 30-с съём `event3`: 163512 Б, 6813 событий, 58/58 `BTN_TOUCH`, 4 слота, X 5..1075, Y 4..2339; SSH link-local не ответил, съём через serial; возврат +24 с, 4/4 SHA (`touch-warm/touch-summary.txt`, `touch-warm/recovery.json`) |
| Cold starts test12 A/B/C | `pass` | SSH 3/3, новые boot_id, `input3` 3/3, возвраты +57/+56/+56 с и 4/4 SHA (`test12/06-timing.txt`, `B/06-timing.txt`, `C/06-timing.txt`, `*/recovery.json`) |
| Cold starts test7 (cycle1–3) | `pass` (SSH 3/3), touch fail 2/3 | `coldstart/cycleN/06-timing.txt` — новые boot_id, SSH OK, возврат 4/4 SHA; cycle1 `input3` (1.144875 с), cycle2/3 `input3`/`event3` нет (`cycle3/06-timing.txt:25-28`) |
| Cold starts test8–test11 | SSH 5/5, touch 1/5 | `coldstart8/A`, `coldstart9/A`, `coldstart10/A`, `coldstart10/B`, `coldstart11/A`: во всех SSH OK и 4/4 SHA; touch ok только `coldstart10/A` |
| Physical touch capture (test7 warm) | `pass` (события) | `diagnostics-touch/touch-summary.txt:5-24` — 2168 событий, `BTN_TOUCH` 20/21, слоты 0..2, X 19..1066, Y 12..2331, `TRACKING_ID` 53, координаты в пределах 1080×2340 |
| Smoke 30 мин (test7) | `pass` (thermal/load) | `diagnostics-smoke7/summary.txt:1-42` — 61 сэмпл, 1817.06 с, CPU 85.7 °C, GPU 58.8 °C, cluster 77.6 °C, PMIC 61.852 °C, battery 41.0 °C, порогов нет; `08-final.txt` — multi-user, panic/oops/watchdog нет; `reboot-return-smoke7.log` — возврат 23 с, `recovery-after-smoke7.json` — 4/4 SHA |
| Зарядка (хаб, длительное окно) | `pass` | `diagnostics-charge-hub/charge-window-final.log` — capacity 53→55 (`:40,:75`), charger ток до 652030 мкА (`:53`), `CURRENT_MAX=550000`, battery положительный до 356445 мкА; `diagnostics-test7-long/power-trend-10min.txt` — `Charging`, charger ~203 мА, capacity 66; `state-final.txt:24-25,44,47` — 550000/553415/280273/55; замечание: в `diagnostics-smoke7/08-final.txt:15` после нагрузки снова capacity 53 при `Charging` |
| Возврат в OrangeFox | `pass` (test1–test12) | test1: `reboot-return-test1.log` (~57 с, `fastboot_count=0`), `recovery-after-test1.json`; test2: `reboot-return-test2.log` (24 с), `recovery-after-test2.json`; test3: `recovery-after-test3.json`, `recovery-after-test3.log`; test4: `recovery-after-test4.json`; test5: `recovery-after-test5.json` (самопроизвольный возврат, см. аномалию); test5b: 24 с (`reboot-return-test5b.log`), `recovery-after-test5b.json`; test6: ~25 с, `recovery-after-test6.json`; test7: 23 с (`recovery_after=21s`), `reboot-return-test7.log`, `recovery-after-test7.json`; test12: A +57 с, B/C +56 с, touch-warm +24 с (`test12/06-timing.txt`, `B/06-timing.txt`, `C/06-timing.txt`, `test12/*/07-backup-sha.txt`, `test12/*/recovery.json`); во всех — `sha256_verified` 4 раздела, разметка и DT совпали, `slot_or_super_nodes=absent` |

## 6. Какие проблемы обнаружены

### Touchscreen: root cause и результат test3–test7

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
   устройства и создания input (`180-184` до `231,236`). В логе test1:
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
5. **Статус после test3–test7:** cfg взят из стокового boot.img (см.
   раздел 7), драйвер инициализирован, `input3`/`event3` созданы, IRQ
   зарегистрирован. Warning `Unable to get pinctrl` остался и не
   блокирует. Физическое касание и снятие событий с `event3` не
   проводились, поэтому статус — `partial`, не `pass`. Физический тест
   выполнен позже на test7 (см. раздел 1, 2168 событий `event3`).

### Touchscreen: холодная нестабильность — история до fw-update (решено в test12)

1. **Симптом на холодном старте.** На test7 cycle2/3, test8 A, test9 A,
   test10 B и test11 A `goodix_ts` не регистрируется: `input3`/`event3`
   нет, `panel_*` пустые, в dmesg `doze mode disable FAILED`; на test8/9/10B
   — `pkg:0 pid contrast FAILED` (мусор вместо PID), `pkg:1 sensor id
   contrast FAILED`, `none suitable normal_pkg exist in cfg_bin`, `r:-22`
   try 1..3 (`coldstart8/A/08-touch.txt:11-51`,
   `coldstart9/A/08-touch.txt:11-44`, `coldstart10/B/08-touch.txt:11-44`);
   на test11 — `IC not ready after 10 polls (500 ms), reg:0x4535` ×6,
   `r:-11` (`coldstart11/A/08-touch.txt:9-27`). `gpio122` при отказе
   низкий (`coldstart9/A/08-touch.txt:99-105`,
   `coldstart11/A/08-touch.txt:101`).
2. **Что исправляли.** `0005` — pinctrl `pmx_ts_active` вместо
   `default`, `msleep(300)` в power_on, 3 retry cfg/hw init, `ts_err` →
   `pr_err`; `0006` — `devm_gpio_request` для 54/98/100/122, reset low
   при включении rail, `vdd`→`avdd` с 10/5 мс, 300 мс power-on, reset
   10 мс low → 100 мс high, power-off settle, retry через power-cycle,
   проверка rc doze; `0007` — паузы 50/20/50 мс, reset 20/300 мс, retry 6
   с backoff 200–1000 мс, опрос PID 10×50 мс. В DTS добавлен
   `&tp_active { pins = "gpio122","gpio54","gpio98","gpio100"; };`
   (DTB `798f59e3…`).
3. **Что получилось.** test10 A (0006 + DTB `tp_active`) — touch
   поднялся: `input3` на 1.150548 с, `panel_*` 1/2/8, pin 54/98/100/122
   в `0-005d`, `gpio122 in high` (`coldstart10/A/08-touch.txt`); остаётся
   `pkg:1 sensor id contrast FAILED (i2c:1 vs cfg:0)` и
   `pkg:0 fw_mask NULL`. Но тот же образ в test10 B и test11 A снова
   отказ, а `0007` не вылечил проблему.
4. **Вывод (до fw-update).** IC не отвечает/находится в doze (PID/sensor
   garbage, `doze mode disable FAILED`, `gpio122 low`), rails
   выставляются; reset/задержки/retry/опрос PID сами по себе проблему
   не лечат. Сравнение с recovery (раздел 1, test12) показало, что
   стоковый recovery в этом же случае запускает Goodix firmware update;
   включение `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y` и стокового fw
   решило проблему: test12 A/C/`touch-warm` прошли fw update и подняли
   `input3`, B — без update; 3/3 холодных старта с `input3`. Патчи
   `0005`–`0007` остаются локальным вкладом (pinctrl/power/retry), DTS
   `&tp_active` откачен к стоковому; `0007` при `UPDATE=y` использует
   retry=1 для немедленного перехода к update.

### Goodix firmware update: root cause и решение

1. **Механизм.** После полного выключения IC может оставаться в
   doze/не готов: `IC not ready after 10 polls (500 ms), reg:0x4535`,
   `doze mode disable FAILED`, PID/VID `0x0000`. cfg-попытка падает
   (`r:-11`), и драйвер уходит в `update fw then retry`.
2. **Что делает стоковый recovery** (`artifacts/stage8/recovery-dmesg/`):
   `Firmware needs to be updated`, `goodix_load_isp`, flash subsystem
   1…10, `Firmware update successfully`, после чего IC читается как
   `PID:9886, VID:03 04 02 27` (`dmesg.txt:1368,1457,1477,1507,1508-1679,1685,1768`;
   `06-dmesg-goodix.txt`).
3. **Что включено у нас.** `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y`
   (`kernel/config/full.config`, `configs/stage4.json`); в `0007` при
   `UPDATE=y` `GOODIX_CFG_RETRY_TIMES=1`; в initramfs —
   `goodix_gt9886_cfg_f11.bin` (`fb5747…`) и стоковый
   `goodix_gt9886_fw_f11.bin` (`aa0964…`, 88320 байт, VID `03 04 02 27`,
   checksum `0x2c5c`, из `.rodata` kernel OrangeFox recovery, offset
   21732340). В `test12/08-touch.txt:121-123` и `B/08-touch.txt:322-324`,
   `C/08-touch.txt:83-85`: `fwversion PID:9886 VID:03 04 02 27
   SENSOR_ID:1`, `progress: 100`, `result: success`.
4. **Результат.** Cold A — update ~19.3 с → `input3` +21.310 с; cold B —
   update не нужен, `input3` +1.319 с; cold C — update ~19.32 с →
   `input3` +21.296 с; `touch-warm` — update + физические события.
   3/3 холодных старта до SSH с `input3`; статус touchscreen — `pass`.
5. **Ограничения.** Предупреждения `pkg:1 sensor id contrast FAILED
   (i2c:1 vs cfg:0)` и `pkg:0, fw_mask of cfg bin is NULL, Skip!!`
   остались (не блокируют). Альтернативные fw (MiCode OSS VID 13,
   MIUI TGZ VID 23) не использованы — используется стоковый
   `aa0964…`.

### Зарядка: root cause установлен, test7 заряжается

1. **test1:** `qcom-fg ... Failed to get charger supply: -19`,
   `qcom-smbx-charger ... -ENODEV: Failed to get battery info`,
   отдельного charger psy нет; `CURRENT_NOW` отрицательный.
2. **test2:** после `monitored-battery = <&battery>` и
   `power-supplies = <&pm8150b_charger>` оба PSY появились, ошибки
   probe исчезли, но `pm8150b-charger` `ONLINE=0`,
   `STATUS=Discharging`, `CURRENT_NOW=0`; `qcom-battery`
   `STATUS=Discharging`, ток отрицательный, `CAPACITY` не растёт.
3. **test3:** без изменений по зарядке: `ONLINE=0`, `Discharging`,
   ток −181→−176 мА, `CAPACITY=85`.
4. **test4:** Type-C/tcpm видит подключение: `tcpm-source-psy` `ONLINE=1`,
   `5000000` мкВ, `[C] PD PD_PPS`, `port0` — `sink`/`device`/`normal`,
   USB gadget работает. Но `pm8150b-charger` по-прежнему `ONLINE=0`,
   `STATUS=Discharging`; `qcom-battery` −173→−178 мА, `CAPACITY=82`;
   в dmesg `invalid property: 67` и `typec isr: tx_sig` ×2.
5. **test5 / test5b (0003, backport SMB5 v4):** Type-C/VBUS записи из
   SMB5 init убраны, но зарядки нет: `ONLINE=0`, `110b=52`
   (`USBIN_SUSPEND_STS=1`, bit4=1, bit0=0), `1108=01` (AICL 50 мА),
   `1380=d4`. IIO показывает VBUS на USBIN 4.675 В и 116–137 мА, однако
   USBIN suspended после AICL-коллапса на слабом источнике (Mac USB,
   CDP 500 мА).
6. **test6 (0003 + 0004 v1):** `1365` стал `a5` — фикс
   `USBIN_LOAD_CFG 0x65→0x365` сработал (раньше запись уходила в
   `0x1065`); `1380` остался `d4`, потому что маска ещё не включала
   `SUSPEND_ON_COLLAPSE_USBIN_BIT` (bit7).
7. **test7 (0004 с bit7 в mask):** `1380=54` (bit7=0), `110b=95`
   (bit4=1, bit0=1, bit6=0), `1108` 01→03; `pm8150b-charger`
   `ONLINE=1`, `Charging`, ток 53845→153435 мкА, `usb_type=CDP`;
   `qcom-battery` `Not charging`→`Charging`, −195800→−66894 мкА.
8. **Цепочка root cause:** (а) выключенный Type-C/VBUS (test4: TCPM 5 В,
   но `ONLINE=0`); (б) `0003` убрал конфликт Type-C регистров; (в)
   AICL-коллапс и USBIN-залипание из-за `SUSPEND_ON_COLLAPSE` (по
   умолчанию `d4`) лечатся `0004` (явный сброс bit7 в маске AICL-опций).
   Попутно исправлена запись `USBIN_LOAD_CFG` (`0x65→0x365`).
9. **Финализация:** длительное окно с хабом показало рост capacity
   53 → 55 и положительный ток battery до 356 мА, charger до 652 мА
   (`diagnostics-charge-hub/`); статус переведён в `pass`. Остаётся
   наблюдение FG: в `diagnostics-test7-long` за 10 мин capacity 66 не
   менялась, а в `diagnostics-smoke7/08-final.txt` после 30-мин нагрузки
   снова `capacity=53` при `Charging` и положительном токе — это
   отдельное наблюдение, не отменяющее штатную зарядку.

### Остальные проблемы и аномалии

- **Экран:** `11-dmesg.txt:579-580` — `fb0: sys_imageblit/sys_fillrect:
  framebuffer is not in virtual address space`. Разбор: `msm_fbdev.c` не
  выставляет `FBINFO_VIRTFB`, fbcon использует vmalloc-путь и печатает
  warn; при этом DSI-1 connected/enabled, `msmdrmfb` 1080×2340, консоль
  видна владельцу (test1, test7). Предупреждение косметическое; фикс —
  одна строка в `msm_fbdev.c`, пересборка не делалась. Яркость не
  проверялась/не менялась — это P1 (`untested`); P0-экран — `pass`.
- **smbx invalid property 67:** `qcom-smbx-charger ... invalid
  property: 67` периодически печатается в dmesg (test4; test12 A
  `02-dmesg.txt:704+`, B/C `04-checks.txt`), зарядке не мешает —
  `Charging`, `online=1`; остаётся мелким замечанием.
- **vconsole / degraded:** `systemd-vconsole-setup.service` failed
  (`/bin/loadkeys failed with exit status 1`) — `state=degraded` на
  test12 A/B/C (`test12/01-boot.txt:14-15`, `B/01-boot.txt`,
  `C/01-boot.txt`); на P0/SSH не влияет, остаётся мелким замечанием.
- **dm ioctl:** `device-mapper: ioctl: 4.50.0-ioctl ... initialised`
  (`test12/02-dmesg.txt:429`) — информационное сообщение, не ошибка.
- **UFS:** проба идёт по `ufshcd`, но inquiry-модель `SDINDDH4-64G` —
  парт-номер SanDisk eMMC; тип контроллера требует уточнения, выдавать
  чтение за доказанный UFS нельзя.
- **Thermal:** нагрузочный тест выполнен (smoke 30 мин), trip points не
  достигнуты; статус `pass`. Митигация cooling-device не проверялась
  отдельно (не требуется критерием smoke).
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
- **Возврат test3:** `recovery-after-test3.log` содержит `test3_rc=1`
  из-за отсутствия `initramfs.cpio.zst` в каталоге `test3`; сверка
  `backup_rc=0`, все 4 SHA256 совпали.
- **Аномалия test5:** после снапшота serial пропал (~00:35:02Z),
  устройство само оказалось в OrangeFox к 00:36:12Z; команда `reboot` не
  отправлялась. Причина не установлена; сверка 4/4 SHA256 выполнена.
- **FG `CURRENT_NOW`/capacity:** на test7 после начала зарядки
  `pm8150b-charger` показывает положительный ток (153435 мкА), а
  `qcom-battery` — отрицательный (−66894 мкА); в окне с хабом battery ток
  положительный (до 356 мА) и capacity 53→55, но после smoke снова 53;
  в test7-long за 10 мин capacity 66 не росла. Требуется отдельное
  наблюдение FG (знак/калибровка capacity), не блокирующее `pass` по
  зарядке.

## 7. Какие решения приняты

- **Этап 8 закрыт 2026-12-23 по критериям выхода** (фиксация — после
  подтверждения пользователем); следующий этап — 9 (UI). Новых ADR не
  требуется.
- Запись в разделы не выполнялась; все проверки — read-only. Возвраты в
  OrangeFox после test1–test12, холодных стартов и smoke выполнены и
  сверены по четырём SHA256 (test12: A +57 с, B/C +56 с, touch-warm +24 с,
  4/4 SHA) — [recovery.md](../recovery.md).
- **Goodix fw update включён как штатный путь:** причина холодной
  нестабильности — IC после полного выключения в doze/не готов; стоковый
  recovery в этом же случае запускает Goodix firmware update. Приняты:
  `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y` (`kernel/config/full.config`,
  SHA `37dae74b…`, `configs/stage4.json`); в `0007` при `UPDATE=y`
  `GOODIX_CFG_RETRY_TIMES=1` (cfg → fail → update → retry); стоковый
  `goodix_gt9886_fw_f11.bin` (88320 Б, SHA `aa0964…`, VID `03 04 02 27`,
  checksum `0x2c5c`, из `.rodata` kernel OrangeFox recovery, offset
  21732340) в initramfs `ea6e8b3f…` вместе с cfg `fb5747…`. Прошивка
  выполняется штатным драйвером Goodix, не вручную; альтернативы fw
  (MiCode OSS VID 13, MIUI TGZ VID 23) не использованы.
- Публичные альтернативы cfg (Xiaomi OSS, GengWei1997, dabao1955)
  не использованы: стоковый файл проверяем и отличается от них.
- **DTS `&tp_active` откачен** к стоковому (только `gpio122`/`gpio54`):
  расширение на 98/100 не требовалось после перехода на fw-update; DTB
  снова `915e0824…` (старый `798f59e3…` — `prev4`). Фиксы
  `monitored-battery`/`power-supplies` и Type-C/VBUS оставлены;
  `usb_1_dwc3` не менялся.
- Factory `base-0.dtb` восстановлен из appended FDT #0 стокового
  `boot.img`; SHA `2a1ec87b…` совпадает с используемым в сборке.
- Для зарядки принят backport upstream SMB5 v4 (`0003`) и локальный
  `0004` (`USBIN_LOAD_CFG 0x365`; явный сброс `SUSPEND_ON_COLLAPSE_USBIN_BIT`);
  на test7 зарядка пошла, окно с хабом подтвердило штатную зарядку
  (capacity 53→55, ток до 652 мА) — статус `pass`.
- Патчи Goodix `0005`–`0007` оставлены как локальный вклад
  (pinctrl/power/retry/PID poll); `0007` дополнен retry=1 при `UPDATE=y`.
  Предупреждения `pkg:1 sensor id contrast FAILED` и `pkg:0, fw_mask ...
  NULL` не блокируют probe.
- **Статус экрана — `pass` (P0)** с оговоркой: DSI-1/fb0/backlight и
  визуальная консоль есть, `fb0` warn косметический (`msm_fbdev.c` не
  ставит `FBINFO_VIRTFB`); регулировка яркости не проверялась и вынесена
  в P1 (`untested`), P0 не блокирует.
- **Статус touchscreen — `pass`:** драйвер/evdev/координаты, физические
  события на test7 и test12, холодные старты test12 A/B/C 3/3 с `input3`
  (fw update штатный); `touch-warm` — дополнительный холодный старт с
  физическим касанием.
- **Статусы P0:** загрузка (RAM) `pass`; UFS `pass` (чтение; запись не
  проверялась); экран `pass` (P0; яркость — P1/`untested`); touch `pass`;
  USB `pass`; SSH `pass`; зарядка `pass`; thermal control `pass`.
- **Smoke и оговорка:** 30-минутный smoke (`diagnostics-smoke7/`) и
  физическое касание test7 выполнены на test7 (до Goodix fw-update
  конфигурации); для закрытия этапа 8 smoke засчитан как проверка
  платформы/термики с явной оговоркой. Повторный smoke на финальном
  образе — P1/последующая проверка, не блокер P0.
- `artifacts/stage8/testN/manifest.json` и `test12/manifest.json`
  оставлены с `hardware_boot_tested=false`; изменение манифестов —
  отдельное решение координатора.

## 8. Что требуется от пользователя

- Подтвердить закрытие этапа 8 (2026-12-23) и переход к этапу 9 (UI).
- P1/P2/P3: проверка регулировки яркости (P1) и при желании косметический
  фикс `FBINFO_VIRTFB`; долговременное наблюдение FG/capacity; Wi-Fi,
  звук, GPU/3D, батарея/датчики, камера и прочие P1–P3 — `untested`, не
  путать с P0.
- Решить, нужен ли повторный 30-минутный smoke на финальном образе
  test12 (сейчас smoke был на test7) — не блокирует закрытие этапа 8,
  рекомендуется для этапа 9.
- Мелкие замечания на будущее: `invalid property: 67` (smbx),
  `systemd-vconsole-setup` (`degraded`), косметический `fb0` warn,
  информационный dm ioctl; аномалия test5 (самопроизвольный переход в
  OrangeFox без `reboot`) и test12 C attempt1 (не дождались fastboot,
  телефон остался в recovery) — причина test5 не установлена.
- Для каждого следующего цикла: возврат в OrangeFox и сверка SHA256
  `boot`, `dtbo`, `vbmeta`, `recovery` (процедура — [recovery.md](../recovery.md)).
  Запись в разделы по-прежнему не требуется.

## 9. Следующий этап и его критерий выхода

Следующий этап — **9. Графический интерфейс ALT Mobile** (зависимость —
этап 8). Задачи по [ROADMAP.md](../../ROADMAP.md): установить актуальные
компоненты ALT Mobile/p11 (Phosh, Phoc, Wayland, Mesa, Freedreno,
libinput, PipeWire, WirePlumber, NetworkManager, экранная клавиатура);
проверить DRM/KMS, разрешение, масштабирование, touch, яркость,
ориентацию, экранную клавиатуру и запуск сессии; GPU-ускорение — P1 и не
обязательно для приёмки UI (допускается software rendering с фиксацией);
провести сессию и убедиться, что P0 не деградировал.

Критерий выхода этапа 9: Phosh-сессия запускается 3/3; touch корректен во
всех четырёх углах и в основных жестах; клавиатура, яркость и ориентация
работают; P0 не деградировал; приложены скриншоты/логи. Критерий этапа 8
(3/3 холодных старта до SSH; все P0 `pass` с логами; smoke ≥30 мин без
critical trip/аварий/reboot; штатная зарядка с записью тока/напряжения/
статуса) выполнен на 2026-12-23; фиксация закрытия — после подтверждения
пользователем.
