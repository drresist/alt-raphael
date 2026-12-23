# Матрица поддержки железа: предварительный снимок

Это **не результат наших тестов**. Статусы перенесены со страницы
[Nura Wiki](<https://wiki.nura.eco/wiki/Xiaomi_Mi_9T_Pro_/_Redmi_K20_Pro_(xiaomi-raphael)>)
(WIP, oldid 112036, 2026-11-24). Перед использованием проверить на устройстве.
Пересказ wiki — не итоговый статус: `pass` ставится только после нашей
проверки с логом.

## Наши измерения

На [этапе 3](reports/stage-3.md) подтверждены временная загрузка,
консоль CDC ACM и выход в OrangeFox для контрольного образа на Linux
7.0.0-raphael-ram.

На [этапе 7](reports/stage-7.md) ALT Mobile 11.0 впервые загружен на
raphael через slim-вариант RAM-образа этапа 6. Это только диагностическая
загрузка с rootfs в памяти; постоянной установки нет. Получены:
`systemd` до `multi-user.target` за 8.87 с, `usb0` с
`169.254.42.1/24`, USB-консоль `/dev/ttyGS0` с root autologin и SSH по
IPv6 link-local с публичным ключом. `systemctl is-system-running` —
`degraded` из-за `systemd-vconsole-setup`. После возврата в OrangeFox
совпали SHA256 четырёх разделов.

На [этапе 8](reports/stage-8.md) снята промежуточная P0-диагностика
на образе с `layout_variant=p0`: циклы test1–test7 (RAM-загрузка через
`fastboot boot`, запись в разделы не выполнялась; test5b — повторные
read-only измерения на test5). test2 добавил `monitored-battery`/`power-supplies`
в DTS, test3 — initramfs с `goodix_gt9886_cfg_f11.bin` из стокового
`boot.img`, test4 — узлы Type-C/VBUS, test5 — backport upstream SMB5 v4
(`kernel/patches/0003`), test6 — `0003` + первая версия `0004`
(`0x365`), test7 — `0004` с явным сбросом bit7 (зарядка пошла).
Возврат в OrangeFox после test1 выполнен 2026-12-23 (~57 с), после
test2 — за 24 с, после test5b — за 24 с, после test7 — за 23 с, после
test3–test7 — со сверкой 4/4 SHA256 (`artifacts/stage8/reboot-return-test1..2.log`,
`reboot-return-test5b.log`, `reboot-return-test7.log`,
`recovery-after-test1..7.json`). Read-only логи лежат в
`artifacts/stage8/diagnostics-2026-12-23/` и
`artifacts/stage8/diagnostics-test2|test3|test4|test5|test5b|test6|test7/`
вне Git. Этап не закрыт.

| P0-компонент | Наш статус ALT | Основание и ограничение |
|---|---|---|
| Загрузка | `pass` (RAM, `layout_variant=p0`) | `artifacts/stage8/fastboot-test1.log:2-3` — `Sending`/`Booting OKAY`; test2–test7 — `fastboot-test2..7.log`; `01-uname.txt:5` — `6.16.9-alt-raphael #1 SMP ... aarch64`; `12-journal.txt:846,851` — `multi-user.target` за 8.074 с; `03-systemd.txt:5,9` — `degraded` только из-за `systemd-vconsole-setup`. Только RAM-загрузки, не три холодных старта |
| Внутренняя память (UFS) | `pass` (чтение) | `05-block.txt:6,38-50` — `sda 53.5G` и `sdb`…`sde`; `11-dmesg.txt:585` — `[sda] Attached SCSI disk`; `14-ufs-read.txt:9-15` — `dd` 64 МиБ ×2, `rc=0`, 432 и 594 МБ/с. Запись не проверялась (в RAM-режиме запрещена). Тип контроллера требует уточнения: проба `ufshcd`, но модель `SDINDDH4-64G` — парт-номер SanDisk eMMC, не доказательство UFS |
| Экран | `partial` | `08-display.txt:11-22` — `card0-DSI-1` connected/enabled, `fb0` `msmdrmfb` 1080×2340, backlight `ae94000.dsi.0`; `11-dmesg.txt:536,542,583` — msm bound/Initialized/msmdrmfb; `16-backlight.txt:5-9` — brightness 1024/2047, type `raw`. Текстовая консоль видна владельцу (наблюдение, не лог). `11-dmesg.txt:579-580` — `fb0: ... framebuffer is not in virtual address space`, требует разбора; яркость и визуальный контроль полностью не проверялись |
| Touchscreen | `partial` | test1: `09-input.txt:5-30` — только `pm8941_pwrkey`, `pm8941_resin`, `gpio_keys`; `11-dmesg.txt:489` — `goodix_i2c 0-005d: Unable to get pinctrl`, `595,703` — `Direct firmware load for goodix_gt9886_cfg_f11.bin failed with error -2`. test3–test7 (cfg из стокового boot.img): `input: goodix_ts ... input3`, `/dev/input/event3`, `EV=b`, `ABS` (`diagnostics-test3/04-dmesg.txt:614`, `07-input.txt:37-46`; `diagnostics-test4/09-touch.txt:42-51`; `diagnostics-test5b/07-touch.txt:10,45-54`; `diagnostics-test7/08-touch.txt:10,47-56`), IRQ `msmgpio 122 Edge` count=3, i2c `goodix_i2c`, name `gt9889`, cfg `panel_vendor=1`, `panel_color=2`, `panel_display=8` (`diagnostics-test3/serial-extra.txt:6,8,12`, `serial-extra2.txt:5-7`). Warning `pinctrl` остался и не блокирует. Физическое касание/события не проверялись — поэтому `partial`, не `pass`. Root cause — в отчёте этапа 8 |
| USB | `pass` | `04-network.txt:7` — `usb0 UP 169.254.42.1/24`; `11-dmesg.txt:611-613` — gadget bound `a600000.usb`, `usb0`, CDC ACM `/dev/ttyGS0`; в test4 и test7 gadget также жив (`diagnostics-test4/04-dmesg.txt:606-607`, `11-misc.txt:112`; `diagnostics-test7/08-touch.txt:15`); `11-dmesg.txt:707` — однократное `dwc3 ... request ... was not queued to ep1in` (аномалия) |
| SSH | `pass` | `03-systemd.txt:13-36` — `sshd` active; `12-journal.txt:852-853,881` — `0.0.0.0:22`, `[::]:22`, `Accepted publickey`. В test2–test7 сессия шла через serial-консоль, SSH не использовался |
| Зарядка | `partial` (test7: зарядка пошла; рост capacity не подтверждён) | test1: `06-power.txt:14,23,24` и `15-charging-trend.txt:18,23,24,44,49,50` — `qcom-battery` `STATUS=Charging`, `CAPACITY=92` (не растёт за 30 с), `TEMP=260`; `CURRENT_NOW` −190429→−171386 мкА, отдельного charger psy нет; `11-dmesg.txt:432,513-514` — `Failed to get charger supply: -19`, `Failed to get battery info`. test2: оба PSY (`pm8150b-charger`, `qcom-battery`), ошибок probe нет, но `ONLINE=0`, `STATUS=Discharging`, `CURRENT_NOW` −178710→−176757 мкА, `CAPACITY=86` (`diagnostics-test2/06-power-trend.txt:7-8,15-22,33-44,66-73,84-95`). test3: `ONLINE=0`, −181152→−175781 мкА, `CAPACITY=85`. test4: `tcpm-source-psy` `ONLINE=1`, 5000000 мкВ, `[C] PD PD_PPS`, `port0` sink/device (`diagnostics-test4/07-power.txt:54-63`, `08-typec-sysfs.txt:5-7`), но `ONLINE=0`, −173339→−178222 мкА, `CAPACITY=82`. test5/5b (0003): `ONLINE=0`, `110b=52`, `1108=01`, VBUS на USBIN 4.675 В/116–137 мА, но USBIN suspended (`diagnostics-test5/09-regdump-after.txt:12-13,27`, `diagnostics-test5b/03-iio.txt:25-28`). test6 (0003+0004 v1): `1365=a5`, `1380=d4`, `ONLINE=0`, −187→−263 мА. test7 (0004 с bit7): `pm8150b-charger` `ONLINE=1`, `STATUS=Charging`, `CURRENT_NOW` 53845→153435, `USB_TYPE=CDP`; `qcom-battery` `Not charging`→`Charging`, −195800→−66894, `CAPACITY=65` не выросла за 30 с (`diagnostics-test7/04-power-trend.txt`). По `docs/test-methods.md` §5 положительный ток есть на charger psy, но подтверждение роста capacity/длительный тест ещё нужны |
| Thermal control | `partial` | `07-thermal.txt` — 28 зон читаются, максимум ~33.8 °C (`cluster0`), trip points hot/passive/critical есть и соответствуют DTB; test3–test7 — максимум 31.9–32.6 °C (`diagnostics-test3/11-thermal.txt`, `diagnostics-test4/10-thermal.txt`, `diagnostics-test5/11-thermal.txt`, `diagnostics-test6/09-thermal.txt`, `diagnostics-test7/09-thermal.txt`); нагрузочного теста и митигации не было |

Остальные P1–P3 под ALT остаются `untested`. Эти статусы не закрывают
критерий этапа 8: нужны три холодных старта (сейчас только RAM-циклы
test1–test7), физическое касание/`evtest`, полный экран/яркость,
длительное подтверждение зарядки (рост capacity), нагрузочный
thermal-тест и 30-минутный smoke-тест; возвраты в OrangeFox со сверкой
SHA256 после test1–test7 уже выполнены, сверка нужна после каждого
следующего цикла.

## Предварительные статусы

| Компонент | Предварительный статус по wiki | Примечание |
|---|---|---|
| Загрузка | работает | booting=yes |
| Прошивка через pmbootstrap | работает | статус wiki `status_flashing=Y`; штатная установка Nura сейчас archived |
| UFS / внутренняя память | работает | статус wiki `status_ufs=Y` |
| Экран | работает | 1080×2340 Super AMOLED |
| Touchscreen | работает | |
| 3D-ускорение | работает | Adreno 640 |
| Xwayland | работает | по полю wiki `status_xwayland` |
| USB networking | работает | |
| USB OTG | работает | |
| Bluetooth | работает | |
| Wi-Fi | частично | 2.4/5 ГГц; 5 ГГц ограничен; в заметке советуют убрать regulatory db |
| Мобильные данные | частично | |
| Звук | не работает | |
| Камера | не работает / не тестировалась | статус и текст wiki расходятся |
| Camera flash | работает | |
| GPS | не тестировался | |
| Звонки, SMS | не тестировались | |
| NFC | не тестировался | |
| Батарея | работает | статус battery=yes; зарядка отдельно не подтверждена |
| Датчик освещённости | работает | |
| Haptics | частично | |
| Акселерометр, магнитометр, proximity | не тестировались | в таблице нет результатов |
| FDE | не тестировалось | |

## Заметки со страницы устройства

- Перед загрузкой Nura необходимо стереть раздел `dtbo`.
- Загрузка firmware (GPU, Wi-Fi и др.) из pmaports, по сообщению двух
  тестировщиков, сломана.
- Wi-Fi 5 ГГц: ограничение скорости связано с проблемой драйвера; в заметке
  упомянуто удаление `regulatory.db` / `regulatory.db.p7s`.
- У устройства не FOSS-загрузчик; разблокировка — Xiaomi-процедура.

## Что нужно для итоговой матрицы

Для каждого компонента: драйвер, firmware, зависимость от DTS, пакет,
метод теста, итоговый статус (`pass` / `partial` / `fail` / `untested` /
`deferred`) и ссылка на лог. Статус без лога не принимается. P0-приоритеты
и порядок проверки — в [ROADMAP.md](../ROADMAP.md).
