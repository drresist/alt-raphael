# Отчёт по этапу 8 — P0-диагностика, циклы test1–test11, холодные старты и smoke (промежуточный)

Дата проверки — 2026-12-23. Это **промежуточная диагностика этапа 8**:
этап **не закрыт**. На образе `layout_variant=p0` выполнены восемь циклов
временной загрузки в ОЗУ через `fastboot boot`: test1 (исходный P0),
test2 (фикс `monitored-battery`/`power-supplies` в DTS), test3 (тот же
DTB и initramfs с cfg Goodix), test4 (DTS с Type-C/VBUS), test5 (ядро с
backport upstream SMB5 v4 — патч `0003`), test5b (повторные read-only
измерения на том же test5), test6 (ядро `0003` + первая версия
локального `0004`) и test7 (ядро с `0004`, где `SUSPEND_ON_COLLAPSE_USBIN_BIT`
явно сброшен). Дополнительно выполнены циклы test8–test11 с локальными
патчами Goodix `0005`–`0007` и DTS `tp_active`, холодные старты
(`artifacts/stage8/coldstart/cycle1..3`, `coldstart8..11`), 30-минутный
smoke-тест (`diagnostics-smoke7`), длительное окно зарядки
(`diagnostics-test7-long`, `diagnostics-charge-hub`) и съём реальных
событий касания (`diagnostics-touch`). Патчи лежат в `kernel/patches/0003-qcom-smbx-backport-smb5-upstream.patch`,
`kernel/patches/0004-qcom-smbx-smb5-usbin-fixes.patch` и
`kernel/patches/0005-goodix-ts-stability.patch`,
`0006-goodix-ts-power-sequence.patch`, `0007-goodix-ts-robust-init.patch`. Запись в разделы
не выполнялась. После test1 устройство вернулось в OrangeFox R11.1_4 за
~57 с, после test2 — за 24 с, после test5b — за 24 с, после test7
`reboot` 05:09:10Z → recovery 05:09:33Z (в логе `recovery_after=21s`);
после test3–test7 сверка дала 4/4 SHA256 (`artifacts/stage8/reboot-return-test1.log`,
`reboot-return-test2.log`, `reboot-return-test5b.log`,
`reboot-return-test7.log`, `recovery-after-test1.json` …
`recovery-after-test7.json`). В test5 после снапшота пропал serial и
устройство само оказалось в OrangeFox без команды `reboot` — аномалия,
причина не установлена. Все данные ниже взяты из read-only логов в
`artifacts/stage8/diagnostics-2026-12-23/` и
`artifacts/stage8/diagnostics-test2|test3|test4|test5|test5b|test6|test7/`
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

Вывод по Goodix: драйвер/evdev/координаты рабочие (тёплый старт и test10 A),
но **холодный старт нестабилен**. Во всех отказах IC не отвечает/находится
в doze: PID/sensor ID — мусор, `doze mode disable FAILED`, `gpio122` низкий
(test8/9/11). Rails выставляются (54/98/100 high), DTS `tp_active` и
`devm_gpio_request` исправили mux 98/100 (test10 A), но reset/задержки/retry
и опрос PID не помогли. Причина не установлена; гипотеза — реальные
rail/reset или состояние IC после power-off (doze), нужна отдельная
диагностика питания/doze-протокола и сравнение с recovery.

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
- **Холодные старты test8–test11**: каждый цикл доходил до SSH и
  возвращался с 4/4 SHA256; touch после фиксов поднялся только в 1 из 5
  циклов (test10 A), в test8 A, test9 A, test10 B, test11 A — fail.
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
  `BTN_TOUCH` down/up сбалансирован. Это подтверждает драйвер и
  координаты физически, но только на тёплом старте; холодные старты
  нестабильны (см. выше).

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

### Возвраты test2–test11, coldstart и smoke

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
- Записей в разделы, wipe, flash/erase и выбора System не было.

Этап 8 не закрыт: формально три холодных старта дошли до SSH (test7
cycle1–3), но touch отказал в 2 из 3; после фиксов `0005`–`0007` touch
на холодном старте поднялся только в 1 из 5 циклов. Для выхода нужны:
стабильный touch на холодном старте и 3/3 холодных старта с `pass` по
всем P0, подтверждение яркости/полного экрана, долговременная проверка
зарядки/FG и повторный smoke на финальном образе.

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
  `docs/sources.md` (provenance cfg и factory DTB),
  `docs/recovery.md`, `CHANGELOG.md` и заголовок статуса в `ROADMAP.md`.
- В рабочем дереве изменён `kernel/raphael-p0.dts` (не закоммичен):
  фикс probe зарядки (`monitored-battery`, `power-supplies`), узлы
  Type-C/VBUS (`pm8150b_vbus`, `pm8150b_typec`, `connector`
  sink/device, `#include <dt-bindings/usb/pd.h>`) и оверлей
  `&tp_active { pins = "gpio122", "gpio54", "gpio98", "gpio100"; };`;
  `usb_1_dwc3` не тронут.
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
  `0007-goodix-ts-robust-init.patch` (`4a272c0fcdb749f7f9b284abd2bd6a3d1101d930da18a91c74bdfa2841555f89`).
- Артефакты в `artifacts/stage8/` вне Git:
  - DTB: `raphael-p0.dtb` (`798f59e3…`, с `tp_active`), `raphael-p0.dtb.prev`
    (test1, `995de64d…`), `raphael-p0.dtb.prev2` (test2/test3,
    `c257997d…`), `raphael-p0.dtb.prev3` (test4–test9, `915e0824…`);
  - ядра SMB5: `kernel/Image-smb5` (`d3d5ccae…`), `Image-smb6`
    (`b100f154…`), `Image-smb7` (`7eb1ce98…`), логи сборки в QEMU/HVF
    госте `kernel/build-smb5.log`, `build-smb5-2.log`, `build-smb7.log`;
  - ядра Goodix: `kernel/Image-goodix` (`99e2e85d…`, 0005),
    `Image-goodix2` (`b175fd34…`, 0005+0006), `Image-goodix3`
    (`4c68e883…`, 0005–0007), логи `build-goodix.log`,
    `build-goodix2.log`, `build-goodix3.log`;
  - образы и манифесты: `test1/` … `test11/`
    (`boot.img` и `manifest.json`; `hardware_boot_tested=false`);
  - initramfs: `initramfs-slim3-cfg.cpio.zst` (`dfddd757…`);
  - firmware: `firmware/goodix_gt9886_cfg_f11.bin` (`fb5747…`),
    `firmware/base-0.dtb` (`2a1ec87b…`);
  - инструмент: `tools/extract_stock_cfg.py`;
  - логи: `diagnostics-test2/` … `diagnostics-test7/`, включая
    `diagnostics-test5b/`, `fastboot-test1..7.log` (включая
    `fastboot-test5b.log`), `reboot-return-test1..2.log`,
    `reboot-return-test5b.log`, `reboot-return-test7.log`,
    `recovery-after-test1..7.json` (включая `recovery-after-test5b.json`),
    `recovery-after-test2..3.log`; новые — `coldstart/cycle1..3/`,
    `coldstart8/A/`, `coldstart9/A/`, `coldstart10/A|B/`,
    `coldstart11/A/`, `diagnostics-smoke7/`, `fastboot-smoke7.log`,
    `reboot-return-smoke7.log`, `recovery-after-smoke7.json`,
    `diagnostics-test7-long/`, `recovery-after-test7-long.json`,
    `diagnostics-charge-hub/`, `diagnostics-touch/`.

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
# DTB с tp_active (test10/test11), ядра Goodix (QEMU/HVF гость, RC=0):
clang -E -nostdinc -undef -x assembler-with-cpp \
  -I ~/raphael/src/arch/arm64/boot/dts/qcom \
  -I ~/raphael/src/include kernel/raphael-p0.dts \
  | /opt/homebrew/bin/dtc -I dts -O dtb -o artifacts/stage8/raphael-p0.dtb -
# 0005 → Image-goodix; +0006 → Image-goodix2; +0007 → Image-goodix3

# холодный старт: fastboot boot закреплённого образа, затем read-only
fastboot boot artifacts/stage8/testN/boot.img
ssh -i artifacts/stage7/id_stage7 root@<link-local>%en7   # uname, boot_id, dmesg
cat /dev/input/event3 > /tmp/touch.bin                    # 30 с (test7 warm)
# возврат: reboot; сверка 4 SHA256 и recovery.json

# smoke-тест (30 мин, 8 CPU + memory; лог artifacts/stage8/diagnostics-smoke7/)
# thermal-30m.log, smoke-load.log, start/08-final.txt, reboot-return-smoke7.log

# зарядка: диагностика в diagnostics-test7-long/ и diagnostics-charge-hub/
# (charge-window.log, state-before/after/final.txt, charge-window-final.log)
```

## 5. Какие тесты пройдены и их результат

Результаты — по логам в `artifacts/stage8/diagnostics-2026-12-23/`,
`artifacts/stage8/diagnostics-test2|test3|test4|test5|test5b|test6|test7/`
и `artifacts/stage8/` (вне Git).

| Проверка | Результат | Основание |
|---|---|---|
| Загрузка | `pass` (RAM) | `fastboot-test1.log:2-3`; `01-uname.txt:5` — `6.16.9-alt-raphael #1 SMP ... aarch64`; `02-cmdline-uptime.txt:9` — `Xiaomi Mi 9T Pro`; `12-journal.txt:846,851` — `multi-user.target`, `Startup finished ... 8.074s`; `03-systemd.txt:5,9` — `degraded` только из-за `systemd-vconsole-setup` |
| Внутренняя память | `pass` (только чтение) | `05-block.txt:6,38-50` — `sda 53.5G`, `sdb`–`sde`; `11-dmesg.txt:585` — `[sda] Attached SCSI disk`; `14-ufs-read.txt:9-15` — 64 МиБ ×2, `dd rc=0`, 432 и 594 МБ/с. Запись не проверялась; тип контроллера требует уточнения (см. проблемы) |
| Экран | `partial` (изображение/консоль работают, яркость не проверялась) | `08-display.txt:11-22` — `card0-DSI-1` connected/enabled, `fb0` `msmdrmfb` 1080×2340, backlight `ae94000.dsi.0`; `11-dmesg.txt:536,542,583` — msm bound/Initialized/msmdrmfb; `16-backlight.txt:5-9` — brightness 1024/2047, type `raw`. Владелец визуально подтвердил консоль на test1 и test7 (наблюдение, не лог). `11-dmesg.txt:579-580` — `fb0: sys_imageblit/fillrect: framebuffer is not in virtual address space`: косметический warn, `msm_fbdev.c` не ставит `FBINFO_VIRTFB`, fbcon рисует (разбор в разделе 1); фикс не делался. Яркость не тестировалась/не менялась; визуальное подтверждение без лога пикселей → `partial` |
| Touchscreen | `partial` (тёплый старт работает, холодный нестабилен) | Физический тест test7 (warm): `diagnostics-touch/touch-summary.txt` — 52032 байта, 2168 событий `event3`: `BTN_TOUCH` 20/21, `ABS_MT_SLOT` 396 (слоты 0..2), `X` 19..1066, `Y` 12..2331, `TRACKING_ID` 53, координаты в пределах 1080×2340, multi-touch до 3 слотов. Драйвер/evdev/координаты подтверждены (`input3`/`event3`, IRQ, `panel_*` на test10 A). Холодные старты: test7 cycle1 — `input3` (1.144875 с), cycle2/3 — `input3`/`event3` нет (`coldstart/cycle3/06-timing.txt:25-28`); после фиксов `0005`–`0007`: test8 A fail (r:-22, doze disable FAILED), test9 A fail (pin 98/100 UNCLAIMED, r:-22), test10 A ok (input3 1.150548 с, `panel_vendor=1/color=2/display=8`), test10 B fail (r:-22), test11 A fail (`IC not ready after 10 polls (500 ms)` ×6, r:-11). Вывод: IC не отвечает/в doze, rails выставляются, reset/задержки/retry не помогают; причина не установлена — `partial` |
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
| test11: 0007 | холодный touch fail | `coldstart11/A/08-touch.txt:9-27,91-101` — `IC not ready after 10 polls (500 ms)` ×6, `r:-11`, doze disable FAILED, `panel_*` пустые, `gpio122 in low`, `input3`/`event3` нет; SSH OK, возврат 56 с, 4/4 SHA (`coldstart11/A/06-timing.txt:16-30`) |
| Cold starts test7 (cycle1–3) | `pass` (SSH 3/3), touch fail 2/3 | `coldstart/cycleN/06-timing.txt` — новые boot_id, SSH OK, возврат 4/4 SHA; cycle1 `input3` (1.144875 с), cycle2/3 `input3`/`event3` нет (`cycle3/06-timing.txt:25-28`) |
| Cold starts test8–test11 | SSH 5/5, touch 1/5 | `coldstart8/A`, `coldstart9/A`, `coldstart10/A`, `coldstart10/B`, `coldstart11/A`: во всех SSH OK и 4/4 SHA; touch ok только `coldstart10/A` |
| Physical touch capture (test7 warm) | `pass` (события) | `diagnostics-touch/touch-summary.txt:5-24` — 2168 событий, `BTN_TOUCH` 20/21, слоты 0..2, X 19..1066, Y 12..2331, `TRACKING_ID` 53, координаты в пределах 1080×2340 |
| Smoke 30 мин (test7) | `pass` (thermal/load) | `diagnostics-smoke7/summary.txt:1-42` — 61 сэмпл, 1817.06 с, CPU 85.7 °C, GPU 58.8 °C, cluster 77.6 °C, PMIC 61.852 °C, battery 41.0 °C, порогов нет; `08-final.txt` — multi-user, panic/oops/watchdog нет; `reboot-return-smoke7.log` — возврат 23 с, `recovery-after-smoke7.json` — 4/4 SHA |
| Зарядка (хаб, длительное окно) | `pass` | `diagnostics-charge-hub/charge-window-final.log` — capacity 53→55 (`:40,:75`), charger ток до 652030 мкА (`:53`), `CURRENT_MAX=550000`, battery положительный до 356445 мкА; `diagnostics-test7-long/power-trend-10min.txt` — `Charging`, charger ~203 мА, capacity 66; `state-final.txt:24-25,44,47` — 550000/553415/280273/55; замечание: в `diagnostics-smoke7/08-final.txt:15` после нагрузки снова capacity 53 при `Charging` |
| Возврат в OrangeFox | `pass` (test1–test7) | test1: `reboot-return-test1.log` (~57 с, `fastboot_count=0`), `recovery-after-test1.json`; test2: `reboot-return-test2.log` (24 с), `recovery-after-test2.json`; test3: `recovery-after-test3.json`, `recovery-after-test3.log`; test4: `recovery-after-test4.json`; test5: `recovery-after-test5.json` (самопроизвольный возврат, см. аномалию); test5b: 24 с (`reboot-return-test5b.log`), `recovery-after-test5b.json`; test6: ~25 с, `recovery-after-test6.json`; test7: 23 с (`recovery_after=21s`), `reboot-return-test7.log`, `recovery-after-test7.json`; во всех — `sha256_verified` 4 раздела, разметка и DT совпали, `slot_or_super_nodes=absent` |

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

### Touchscreen: холодная нестабильность и патчи 0005–0007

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
4. **Вывод.** IC не отвечает/находится в doze (PID/sensor garbage,
   `doze mode disable FAILED`, `gpio122 low`), rails выставляются;
   reset/задержки/retry/опрос PID не помогают. Причина не установлена;
   гипотеза — реальные rail/reset или состояние IC после power-off
   (doze). В наблюдавшихся тёплых стартах (test3–7 и др.) touch
   поднимался; предполагаемая причина — IC уже инициализирован
   предыдущей загрузкой/recovery (гипотеза, не доказано).
   Дальнейшая диагностика требует следующего шага: проверка питания/
   doze-протокола, power-cycle через regulator, сравнение с recovery.
   Этап 8 из-за этого не закрыт.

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
  проверялась/не менялась.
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

- Диагностика считается промежуточной: этап 8 остаётся в работе до
  выполнения всех критериев выхода. Новых ADR не требуется.
- Запись в разделы не выполнялась; все проверки — read-only. Возвраты в
  OrangeFox после test1–test7 выполнены и сверены по четырём SHA256; для
  следующих циклов сверка обязательна ([recovery.md](../recovery.md)).
- Для touchscreen выбран безопасный путь без включения прошивки:
  `goodix_gt9886_cfg_f11.bin` извлечён детерминированным инструментом
  из стокового `images/boot.img` V12.5.6.0.RFKCNXM (SHA cfg
  `fb5747…`), положен в `/usr/lib/firmware` initramfs при выключенных
  `GOODIX_GTX8_UPDATE`/`_TOOLS`. Включение update-пути и
  `goodix_gt9886_fw_f11.bin` запрещено — это прошивка чипа.
- Публичные альтернативы cfg (Xiaomi OSS, GengWei1997, dabao1955)
  не использованы: стоковый файл проверяем и отличается от них.
- Factory `base-0.dtb` восстановлен из appended FDT #0 стокового
  `boot.img`; SHA `2a1ec87b…` совпадает с используемым в сборке.
- Приняты DTS-фиксы: `monitored-battery`/`power-supplies` (probe
  зарядки) и Type-C/VBUS с `connector` sink/device; `usb_1_dwc3` не
  менялся.
- Для зарядки принят backport upstream SMB5 v4 как
  `kernel/patches/0003-qcom-smbx-backport-smb5-upstream.patch`; локальный
  `kernel/patches/0004-qcom-smbx-smb5-usbin-fixes.patch` обоснован
  регистрами (`USBIN_LOAD_CFG` писал в `0x1065`; `SUSPEND_ON_COLLAPSE`
  оставлял `1380=d4`) и в upstream не входит. Патчи применяются
  последовательно, применение проверено `cmp`. На test7 зарядка пошла;
  после длительного окна с хабом (capacity 53→55, положительный ток,
  652 мА) статус зарядки — `pass`.
- Для Goodix выбраны локальные исправления без прошивки чипа: `0005`
  (pinctrl/stability), `0006` (power/reset sequence и `devm_gpio_request`),
  `0007` (robust init, retry 6, PID poll); в DTS добавлен `&tp_active`
  с пинами 122/54/98/100. `0005`–`0007` не лечат холодный отказ IC;
  test10 A показал рабочий warm/no-doze путь, но test10 B/test11 A снова
  fail. Патчи оставлены как диагностический вклад, не как закрытие touch.
- Статус экрана — `partial`: лог подтверждает DSI-1/fb0/backlight и
  консоль визуально видна, но яркость не проверялась, а `fb0`
  предупреждение не устранено; `pass` без лога и проверки яркости не
  ставится (строгая шкала `docs/test-methods.md` §1, §7 и `ROADMAP.md` §7).
- Статус touchscreen — `partial`: физическое касание подтверждено
  (2168 событий), но холодный старт нестабилен; этап 8 остаётся
  открытым до стабильного 3/3 холодного touch.
- Статус thermal control — `pass` по 30-мин smoke; зарядка — `pass`;
  экран — `partial`; загрузка/память/USB/SSH — `pass`.
- Smoke-тест и физическое касание выполнены на образе test7 (без патчей
  Goodix `0005`–`0007`); повторный smoke на финальном образе — после
  решения проблемы touch.
- `artifacts/stage8/testN/manifest.json` оставлены с
  `hardware_boot_tested=false`; изменение манифестов — отдельное решение
  координатора.

## 8. Что требуется от пользователя

- Решение по дальнейшей диагностике touchscreen: согласовать следующий
  безопасный шаг (проверка питания/reset/doze-протокола Goodix,
  power-cycle через regulator, сравнение с поведением recovery) или
  принять `partial` по touch как ограничение.
- Для каждого следующего цикла: возврат в OrangeFox и сверка SHA256
  `boot`, `dtbo`, `vbmeta`, `recovery` (процедура — [recovery.md](../recovery.md)).
- Проверить яркость/полный экран (чтение и изменение brightness) и при
  желании согласовать пересборку с косметическим фиксом `FBINFO_VIRTFB`.
- Долговременное наблюдение FG/ёмкости при зарядке (capacity после
  нагрузки) — отдельно от уже подтверждённой штатной зарядки.
- Повторный 30-минутный smoke и 3/3 холодных старта на финальном образе
  после стабилизации touch.
- Проверить/объяснить аномалию test5 (самопроизвольный переход в
  OrangeFox без `reboot`). Запись в разделы по-прежнему не требуется.

## 9. Следующий этап и его критерий выхода

Следующий шаг — продолжение этапа 8 (переход к этапу 9 преждевременен):
диагностика холодного отказа Goodix (IC не отвечает/doze, `gpio122` low;
гипотеза — питание/reset/doze после power-off), стабилизация touch на
холодном старте, затем 3/3 холодных старта с `pass` по всем P0,
физическое касание на холодном старте и повторный 30-минутный smoke на
финальном образе. Критерий выхода этапа 8 по [ROADMAP.md](../../ROADMAP.md):
3/3 холодных старта доходят до SSH; все P0 имеют `pass` с логами; в
smoke-тесте не менее 30 минут под нагрузкой по методике нет достижения
critical thermal trip, аварийных выключений и самопроизвольных
перезагрузок; зарядка идёт штатным путём без ручных экспериментов, с
записью тока, напряжения и статуса через штатные интерфейсы. Сейчас
загрузка (RAM), UFS/чтение, USB, SSH, зарядка и thermal — `pass`;
экран и touchscreen — `partial`; холодные старты формально 3/3 до SSH,
но touch 2/3 fail. Этап 8 не закрыт.
