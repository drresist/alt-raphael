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

На [этапе 8](reports/stage-8.md) снята первая промежуточная P0-диагностика
на образе с `layout_variant=p0` (SHA256
`9938078384d0cd812f3ea8086dca65ac07037d40076a5f42b865da48a774a2a6`).
Это одна загрузка в ОЗУ; запись в разделы не выполнялась, возврат в
OrangeFox после неё ещё не делался. Read-only логи лежат в
`artifacts/stage8/diagnostics-2026-12-23/` вне Git. Этап не закрыт.

| P0-компонент | Наш статус ALT | Основание и ограничение |
|---|---|---|
| Загрузка | `pass` (RAM, `layout_variant=p0`) | `artifacts/stage8/fastboot-test1.log:2-3` — `Sending`/`Booting OKAY`; `01-uname.txt:5` — `6.16.9-alt-raphael #1 SMP ... aarch64`; `12-journal.txt:846,851` — `multi-user.target` за 8.074 с; `03-systemd.txt:5,9` — `degraded` только из-за `systemd-vconsole-setup`. Один запуск, не три холодных старта |
| Внутренняя память (UFS) | `pass` (чтение) | `05-block.txt:6,38-50` — `sda 53.5G` и `sdb`…`sde`; `11-dmesg.txt:585` — `[sda] Attached SCSI disk`; `14-ufs-read.txt:9-15` — `dd` 64 МиБ ×2, `rc=0`, 432 и 594 МБ/с. Запись не проверялась (в RAM-режиме запрещена). Тип контроллера требует уточнения: проба `ufshcd`, но модель `SDINDDH4-64G` — парт-номер SanDisk eMMC, не доказательство UFS |
| Экран | `partial` | `08-display.txt:11-22` — `card0-DSI-1` connected/enabled, `fb0` `msmdrmfb` 1080×2340, backlight `ae94000.dsi.0`; `11-dmesg.txt:536,542,583` — msm bound/Initialized/msmdrmfb; `16-backlight.txt:5-9` — brightness 1024/2047, type `raw`. Текстовая консоль видна владельцу (наблюдение, не лог). `11-dmesg.txt:579-580` — `fb0: ... framebuffer is not in virtual address space`, требует разбора; яркость и визуальный контроль полностью не проверялись |
| Touchscreen | `fail` | `09-input.txt:5-30` — только `pm8941_pwrkey`, `pm8941_resin`, `gpio_keys`; `11-dmesg.txt:489` — `goodix_i2c 0-005d: Unable to get pinctrl`, `595,703` — `Direct firmware load for goodix_gt9886_cfg_f11.bin failed with error -2`. Root cause — в отчёте этапа 8 |
| USB | `pass` | `04-network.txt:7` — `usb0 UP 169.254.42.1/24`; `11-dmesg.txt:611-613` — gadget bound `a600000.usb`, `usb0`, CDC ACM `/dev/ttyGS0`; `11-dmesg.txt:707` — однократное `dwc3 ... request ... was not queued to ep1in` (аномалия) |
| SSH | `pass` | `03-systemd.txt:13-36` — `sshd` active; `12-journal.txt:852-853,881` — `0.0.0.0:22`, `[::]:22`, `Accepted publickey` |
| Зарядка | `partial` | `06-power.txt:14,23,24` и `15-charging-trend.txt:18,23,24,44,49,50` — `qcom-battery` `STATUS=Charging`, `CAPACITY=92` (не растёт за 30 с), `TEMP=260`; `CURRENT_NOW` отрицательный (−190429→−171386 мкА) при `Charging`, отдельного charger psy нет; `11-dmesg.txt:432,513-514` — `qcom-fg ... Failed to get charger supply: -19`, `qcom-smbx-charger ... -ENODEV: Failed to get battery info`. По `docs/test-methods.md` §5 нужен положительный ток — не выполнено |
| Thermal control | `partial` | `07-thermal.txt` — 28 зон читаются, максимум ~33.8 °C (`cluster0`), trip points hot/passive/critical есть и соответствуют DTB; нагрузочного теста и митигации не было |

Остальные P1–P3 под ALT остаются `untested`. Эти статусы не закрывают
критерий этапа 8: нужны три холодных старта (сейчас один), исправление
touchscreen, полный экран/яркость, подтверждённая зарядка, нагрузочный
thermal-тест и 30-минутный smoke-тест, а также возврат в OrangeFox со
сверкой SHA256.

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
