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
на образе с `layout_variant=p0`: циклы test1–test11 (RAM-загрузка через
`fastboot boot`, запись в разделы не выполнялась; test5b — повторные
read-only измерения на test5). test2 добавил `monitored-battery`/`power-supplies`
в DTS, test3 — initramfs с `goodix_gt9886_cfg_f11.bin` из стокового
`boot.img`, test4 — узлы Type-C/VBUS, test5 — backport upstream SMB5 v4
(`kernel/patches/0003`), test6 — `0003` + первая версия `0004`
(`0x365`), test7 — `0004` с явным сбросом bit7 (зарядка пошла).
Дополнительно выполнены test8–test11 с локальными патчами Goodix
`0005`–`0007` и DTS `&tp_active`, холодные старты (`coldstart/cycle1..3`,
`coldstart8..11`), 30-минутный smoke (`diagnostics-smoke7`), длительное
окно зарядки (`diagnostics-test7-long`, `diagnostics-charge-hub`) и съём
касания с `event3` (`diagnostics-touch`). Возврат в OrangeFox после
test1 выполнен 2026-12-23 (~57 с), после test2 — за 24 с, после test5b —
за 24 с, после test7 — за 23 с, после smoke7 — за 23 с; после
test1–test11, coldstart и smoke7 совпали 4/4 SHA256
(`artifacts/stage8/reboot-return-test1..2.log`, `reboot-return-test5b.log`,
`reboot-return-test7.log`, `reboot-return-smoke7.log`,
`coldstart*/` `07-backup-sha.txt`, `recovery-after-*.json`). Read-only
логи лежат в `artifacts/stage8/diagnostics-2026-12-23/`,
`diagnostics-test2|test3|test4|test5|test5b|test6|test7/`,
`coldstart*/`, `diagnostics-smoke7/`, `diagnostics-charge-hub/`,
`diagnostics-test7-long/`, `diagnostics-touch/` вне Git. Этап не закрыт
из-за нестабильного touch на холодном старте.

| P0-компонент | Наш статус ALT | Основание и ограничение |
|---|---|---|
| Загрузка | `pass` (RAM, `layout_variant=p0`) | `artifacts/stage8/fastboot-test1.log:2-3` — `Sending`/`Booting OKAY`; test2–test11 — `fastboot-test2..11.log`; `01-uname.txt:5` — `6.16.9-alt-raphael #1 SMP ... aarch64`; `12-journal.txt:846,851` — `multi-user.target` за 8.074 с; `03-systemd.txt:5` — `degraded` только из-за `systemd-vconsole-setup`. Холодные старты test7 cycle1–3 и test8–11 дошли до SSH (`coldstart*/06-timing.txt`), но это RAM-загрузки через `fastboot boot`, не запись в разделы |
| Внутренняя память (UFS) | `pass` (чтение) | `05-block.txt:6,38-50` — `sda 53.5G` и `sdb`…`sde`; `11-dmesg.txt:585` — `[sda] Attached SCSI disk`; `14-ufs-read.txt:9-15` — `dd` 64 МиБ ×2, `rc=0`, 432 и 594 МБ/с. Запись не проверялась (в RAM-режиме запрещена). Тип контроллера требует уточнения: проба `ufshcd`, но модель `SDINDDH4-64G` — парт-номер SanDisk eMMC, не доказательство UFS |
| Экран | `partial` | `08-display.txt:11-22` — `card0-DSI-1` connected/enabled, `fb0` `msmdrmfb` 1080×2340, backlight `ae94000.dsi.0`; `11-dmesg.txt:536,542,583` — msm bound/Initialized/msmdrmfb; `16-backlight.txt:5-9` — brightness 1024/2047, type `raw`. Владелец визуально подтвердил текстовую консоль на test1 и test7 (наблюдение, не лог). `11-dmesg.txt:579-580` — `fb0: sys_imageblit/fillrect: framebuffer is not in virtual address space`: косметический warn (`msm_fbdev.c` не выставляет `FBINFO_VIRTFB`), fbcon рисует; фикс не делался. Яркость не тестировалась/не менялась → `partial` |
| Touchscreen | `partial` | Физический тест на test7 (warm): `diagnostics-touch/touch-summary.txt` — 52032 байта, 2168 событий `event3`: `BTN_TOUCH` 20/21, `ABS_MT_SLOT` 396 (слоты 0..2), `POSITION_X` 19..1066, `POSITION_Y` 12..2331, `TRACKING_ID` 53; координаты в пределах 1080×2340, multi-touch до 3 слотов. test1: `09-input.txt:5-30` — только `pm8941_pwrkey`, `pm8941_resin`, `gpio_keys`; `11-dmesg.txt:489` — `Unable to get pinctrl`, `595,703` — cfg `error -2`. test3–test7 (cfg из стокового boot.img): `input3`/`event3`, IRQ `msmgpio 122 Edge`, cfg `panel_vendor=1/color=2/display=8` (`diagnostics-test3/04-dmesg.txt:614`, `serial-extra2.txt:5-7`; `diagnostics-test7/08-touch.txt`). Холодный старт нестабилен: test7 cycle1 `input3` есть, cycle2/3 нет (`coldstart/cycle3/06-timing.txt:25-28`); после `0005`–`0007`/DTS `tp_active`: test8 A fail (`r:-22`, doze disable FAILED), test9 A fail (pin 98/100 `UNCLAIMED`, `r:-22`), test10 A ok (`input3` 1.150548 с, `panel_*` 1/2/8), test10 B fail (`r:-22`), test11 A fail (`IC not ready after 10 polls (500 ms)` ×6, `r:-11`, `gpio122 in low`). Вывод: IC не отвечает/в doze, rails выставляются, reset/задержки/retry не помогают; причина не установлена — `partial` |
| USB | `pass` | `04-network.txt:7` — `usb0 UP 169.254.42.1/24`; `11-dmesg.txt:611-613` — gadget bound `a600000.usb`, `usb0`, CDC ACM `/dev/ttyGS0`; в test4 и test7 gadget также жив (`diagnostics-test4/04-dmesg.txt:606-607`, `11-misc.txt:112`; `diagnostics-test7/08-touch.txt:15`); coldstart cycle1–3 и test8–11: USB-сеть и SSH работают; `11-dmesg.txt:707` — однократное `dwc3 ... request ... was not queued to ep1in` (аномалия) |
| SSH | `pass` | `03-systemd.txt:13-36` — `sshd` active; `12-journal.txt:852-853,881` — `0.0.0.0:22`, `[::]:22`, `Accepted publickey`. Холодные старты: test7 cycle1–3 — SSH 3/3, новые boot_id (`coldstart/cycleN/06-timing.txt`); test8–test11 — SSH OK в каждом цикле (`coldstart8/A/06-timing.txt:26-27`, `coldstart9/A:14`, `coldstart10/A:16`, `coldstart10/B:15`, `coldstart11/A:16`) |
| Зарядка | `pass` | test1–test6: см. историю ниже; test7 (`0004` + bit7): `pm8150b-charger` `ONLINE=1`, `STATUS=Charging`, `CURRENT_NOW` 53845→153435, `USB_TYPE=CDP`; `qcom-battery` `Charging`, −195800→−66894, `CAPACITY=65` (`diagnostics-test7/04-power-trend.txt`). `diagnostics-test7-long/power-trend-10min.txt`: `Charging`, charger ~202–204 мА, capacity 66 (без роста за 10 мин). `diagnostics-charge-hub/charge-window-final.log`: 90 сэмплов за 900 с, `Charging`; charger ток до 652030 мкА (`:53`), `CURRENT_MAX=550000`, battery ток положительный до 356445 мкА, capacity 53→54 (`:40`)→55 (`:75`); `state-before.txt:47` — 53, `state-final.txt:47` — 55, charger `CURRENT_NOW=553415`, battery `CURRENT_NOW=280273`. В `diagnostics-smoke7/08-final.txt:15-23` после 30-мин нагрузки снова `capacity=53` при `Charging` и положительном токе — FG/ёмкость требует наблюдения. Штатный путь, ток не менялся; по `docs/test-methods.md` §5 — `pass` |
| Thermal control | `pass` | 30-минутный smoke (`diagnostics-smoke7/summary.txt`): 61 сэмпл, `duration_s=1817.06` (~30.3 мин), CPU max 85.7 °C (`cpu6-top-thermal`, `< passive 90`), GPU 58.8 °C (`< passive 85`), cluster 77.6 °C (`< hot 90`), PMIC 61.852 °C (`< passive 95`), battery 41.0 °C; `stop_threshold_violations=none`, passive/hot/critical не достигнуты (`summary.txt:36-42`); panic/oops/watchdog/reboot нет, multi-user сохраняется (`08-final.txt`), возврат 23 с и 4/4 SHA (`reboot-return-smoke7.log`, `recovery-after-smoke7.json`). Ранее: 28 зон и trip points из DTB, максимумы 31.9–33.8 °C на test1–test7 (`diagnostics-test*/`) |

Остальные P1–P3 под ALT остаются `untested`. Критерий этапа 8 пока не
закрыт: формально 3/3 холодных старта дошли до SSH (test7 cycle1–3), но
touch отказал в 2 из 3; после фиксов Goodix `0005`–`0007` и DTS
`tp_active` touch на холодном старте поднялся только в 1 из 5 циклов
(test10 A). Нужны стабильный touch на холодном старте, 3/3 холодных
старта с `pass` по всем P0, проверка яркости/полного экрана и повторный
smoke на финальном образе. Запись в разделы не выполнялась; возвраты в
OrangeFox со сверкой 4 SHA256 после test1–test11, coldstart и smoke7
выполнены.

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
