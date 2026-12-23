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

На [этапе 8](reports/stage-8.md) снята P0-диагностика на образе с
`layout_variant=p0`: циклы test1–test12 (RAM-загрузка через `fastboot
boot`, запись в разделы не выполнялась; test5b — повторные read-only
измерения на test5). test2 добавил `monitored-battery`/`power-supplies`
в DTS, test3 — initramfs с `goodix_gt9886_cfg_f11.bin` из стокового
`boot.img`, test4 — узлы Type-C/VBUS, test5 — backport upstream SMB5 v4
(`kernel/patches/0003`), test6 — `0003` + первая версия `0004`
(`0x365`), test7 — `0004` с явным сбросом bit7 (зарядка пошла).
Дополнительно выполнены test8–test11 с локальными патчами Goodix
`0005`–`0007` и DTS `&tp_active`, холодные старты (`coldstart/cycle1..3`,
`coldstart8..11`), 30-минутный smoke (`diagnostics-smoke7`), длительное
окно зарядки (`diagnostics-test7-long`, `diagnostics-charge-hub`) и съём
касания с `event3` (`diagnostics-touch`). **test12** — решение Goodix:
включён штатный firmware update (`CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y`),
стоковый `goodix_gt9886_fw_f11.bin` (VID `03 04 02 27`, SHA `aa0964…`,
из `.rodata` kernel OrangeFox recovery) в initramfs `ea6e8b3f…`; в
`0007` при `UPDATE=y` retry=1; DTS `&tp_active` откачен к стоковому
(DTB `915e0824…`). Образ test12 `ce4f284c…` (85889024 Б). Холодные
старты test12 A/B/C: 3/3 до SSH, `input3` 3/3 (A/C после fw update
~19.3 с, B без update), Startup 8.853/7.680/7.684 с; `touch-warm` —
холодный старт с fw update и физическим касанием (6813 событий
`event3`, 4 слота). Возврат в OrangeFox после test1 выполнен
2026-12-23 (~57 с), после test2 — за 24 с, после test5b — за 24 с,
после test7 — за 23 с, после smoke7 — за 23 с; после test1–test12,
coldstart и smoke7 совпали 4/4 SHA256 (`artifacts/stage8/reboot-return-*.log`,
`recovery-after-*.json`, `coldstart*/`, `test12/*/recovery.json`).
Read-only логи лежат в `artifacts/stage8/diagnostics-2026-12-23/`,
`diagnostics-test2|test3|test4|test5|test5b|test6|test7/`,
`coldstart*/`, `diagnostics-smoke7/`, `diagnostics-charge-hub/`,
`diagnostics-test7-long/`, `diagnostics-touch/`, `recovery-dmesg/`,
`test12/` вне Git. **Этап 8 закрыт 2026-12-23 по критериям выхода**
(фиксация — после подтверждения пользователем); оговорка: smoke выполнен
на test7 до Goodix fw-update, регулировка яркости — P1/`untested`.

На [этапе 9](reports/stage-9.md) официальный образ этапа 1 адаптирован
in-place (метка `ALT-RAPHAEL`, пользователь `raphael` UID 1000, SSH-ключ,
модули `6.16.9-alt-raphael`, Goodix cfg/fw, Phosh software rendering) и
записан только в `/dev/sda31` (p2, SHA256 `2a24dcb6…` совпал с локальным;
168 с, 57.5 МБ/с). Собран `boot.img` `ea2ab4c3…` (p0,
`Image-goodix4`, DTB `915e0824…`, root-search initramfs с cfg/fw
`ce8fe378…`). На устройстве Phosh-сессия запущена 3/3 холодными стартами
(`62e4755d…`, `99c3c6d3…`, `771a8c47…`; плюс повтор `dbf5c510…` после
аномалии): DRM `card0-DSI-1` 1080×2340@60, pixman; touch 4 угла и
свайпы подтверждены (`ui-tests*`: 62 down/up, strict углы 6/7/5/6,
свайпы); клавиатура Stevia (`osk-wayland`, печать подтверждена);
ориентация кнопкой работает; яркость — `partial` (меняется с
артефактами, `Failed to set gamma for DSI-1`); P0 не деградировал
(SSH/`usb0`, `input3`/`event3`, `Charging`, thermal 35.3–42.3 °C, без
panic/oops). Визуальное ревью скриншотов — APPROVE. Оговорки: cmdline
`root=LABEL=ALT-RAPHAEL` не дошёл до `/proc/cmdline` (root найден
fallback в `/sys/class/block`, `/dev/sda31`); аномалия boot1 —
самопроизвольный уход в fastboot через ~12 мин без panic/watchdog
(причина не установлена); после записи `reboot` из RAM-ALT загрузил
MIUI, OrangeFox проверен вручную (4/4 SHA, verify rc=0). GPU-ускорение
(P1) не проверялось — pixman. Логи — `artifacts/stage9/` вне Git.

На [этапе 10](reports/stage-10.md) выполнена часть P1 (RAM-загрузки
`fastboot boot`, firmware/daemons/UCM добавлялись в rootfs `/dev/sda31`
с согласия; разделы не прошивались). DTS `kernel/raphael-p1.dts`
включил ADSP/MPSS, Wi‑Fi, UART13/BT, GPU/GMU, звук (I2C1/TFA9874);
добавлены патч `0008` (btqca WCN3998 rom_ver), firmware GPU/ADSP/modem/
wlanmdsp/crbtfw21/crnv21, `board-2.bin` linux-firmware с вариантом
`Xiaomi_raphael` (blob == стоковый `BD_F11GL.BIN`), ALT p11
`rmtfs`/`tqftpserv` (v1.2 с `/readonly`)/`libqrtr` и UCM2-профиль.
Итоги P1: **Wi‑Fi `pass`** (`wlan0` UP, connected, канал 36,
`WLAN.HL.3.0.c2-00350`; до этого WLFW-краш WCSS на generic BDF),
**Bluetooth `pass`** (`hci0` UP RUNNING, `crbtfw21.tlv` +
`crnv21.bin`, `QCA setup on UART is completed`, скан 12 устройств),
**GPU/Freedreno `pass`** (`GLES2`, OpenGL ES 3.2 Mesa 25.2.8,
`freedreno`/`FD640`, GMU v2.0.261), **battery status `pass`**
(96–97 %, `Charging`, положительный ток), **звук `partial`**
(stage10: card0/TFA9874, speaker-test rc=0, тон слышал пользователь;
UCM2 установлен; баг `tfa987x_setup_dcdc()`; на stage13 карта не
поднялась — SLIM QMI `-110`/sound deferred), **яркость `partial`**
(`brightness` write/`actual_brightness` → `EINVAL`, `Failed to set
gamma DSI-1`), **кнопки `partial`** (`KEY_POWER`, `KEY_VOLUMEDOWN` 4
нажатия; `KEY_VOLUMEUP` — 0 событий при IRQ 4). Аномалии: restart
phosh → цикл gnome-session; WCSS-краш → зависание до жёсткого сброса;
live `unbind`/`bind` slim-ngd → kworker Oops (`tainted=640`);
`invalid property: 67` и др. P2/P3 не начинали. Логи —
`artifacts/stage10..13/` вне Git.

| P0-компонент | Наш статус ALT | Основание и ограничение |
|---|---|---|
| Загрузка | `pass` (RAM, `layout_variant=p0`) | `artifacts/stage8/fastboot-test1.log:2-3` — `Sending`/`Booting OKAY`; test2–test11 — `fastboot-test2..11.log`; `01-uname.txt:5` — `6.16.9-alt-raphael #1 SMP ... aarch64`; `12-journal.txt:846,851` — `multi-user.target` за 8.074 с; `03-systemd.txt:5` — `degraded` только из-за `systemd-vconsole-setup`. Холодные старты test7 cycle1–3 и test8–11 дошли до SSH (`coldstart*/06-timing.txt`), но это RAM-загрузки через `fastboot boot`, не запись в разделы |
| Внутренняя память (UFS) | `pass` (чтение и запись p2) | `05-block.txt:6,38-50` — `sda 53.5G` и `sdb`…`sde`; `11-dmesg.txt:585` — `[sda] Attached SCSI disk`; `14-ufs-read.txt:9-15` — `dd` 64 МиБ ×2, `rc=0`, 432 и 594 МБ/с. Этап 9: запись p2 raw-образа в `/dev/sda31` с явного согласия (`DD_RC=0`, 9677307904 Б, 168 с, 57.5 МБ/с), SHA256 локально и на устройстве `2a24dcb6…` совпал (`artifacts/stage9/cycle/`); тип контроллера по-прежнему требует уточнения: проба `ufshcd`, но модель `SDINDDH4-64G` — парт-номер SanDisk eMMC, не доказательство UFS |
| Экран | `pass` (P0; яркость — P1/`partial`) | `08-display.txt:11-22` — `card0-DSI-1` connected/enabled, `fb0` `msmdrmfb` 1080×2340, backlight `ae94000.dsi.0`; `11-dmesg.txt:536,542,583` — msm bound/Initialized/msmdrmfb; `16-backlight.txt:5-9` — brightness 1024/2047, type `raw`. Владелец визуально подтвердил текстовую консоль на test1 и test7 (наблюдение, не лог). `11-dmesg.txt:579-580` и test12 `02-dmesg.txt:587-588` — `fb0: sys_imageblit/fillrect: framebuffer is not in virtual address space`: косметический warn (`msm_fbdev.c` не выставляет `FBINFO_VIRTFB`), fbcon рисует; фикс не делался. Этап 9: Phosh рисует на DSI 1080×2340 (pixman), скриншоты 1080×2340 и visual-review PASS (`artifacts/stage9/cycle/05-graph.txt`, `cycle/shot.png`); яркость меняется, но с артефактами (`Failed to set gamma for DSI-1`; `sd-bright ... Invalid argument`) — P1 `partial`. Решение: P0-экран `pass`; яркость — P1 `partial` и P0 не блокирует |
| Touchscreen | `pass` | Физические тесты: test7 warm (`diagnostics-touch/touch-summary.txt` — 52032 байта, 2168 событий `event3`: `BTN_TOUCH` 20/21, слоты 0..2, X 19..1066, Y 12..2331) и test12 `touch-warm` (163512 байт, 6813 событий, span 29.797 с, `BTN_TOUCH` 58/58, слоты 0..3, X 5..1075, Y 4..2339, `TRACKING_ID` −1..126; `test12/touch-warm/touch-summary.txt`). Холодные старты test12 A/B/C: 3/3 `input3`/`event3` — A/C после штатного fw update (~19.3 с) → `IC ready` +21.091 с → `input3` +21.310/+21.296 с, B без update (`IC ready` +1.142 с, `input3` +1.319 с); `fwupdate` `progress=100`, `result=success`, VID `03 04 02 27` (`test12/08-touch.txt:121-123`, `test12/B/08-touch.txt:311-324`, `test12/C/08-touch.txt:83-85`). Причина холодных отказов test7–test11 — IC в doze после полного выключения; решено включением `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y` и стокового fw из OrangeFox recovery (`aa0964…`, VID `03 04 02 27`) + retry=1 в `0007`; DTS `&tp_active` откачен. Предупреждения `pkg:1 sensor id contrast FAILED` и `pkg:0, fw_mask NULL` не блокируют probe. Этап 9: UI-захваты `event3` подтвердили координаты по углам и жестам — `ui-tests` 62 down/up, TL12/TR31/BL9/BR84, свайпы; `ui-tests2` 3 касания/1 свайп; `ui-tests3` 34 касания, strict TL6/TR7/BL5/BR6, 4 свайпа, X 16..1063 Y 26..2322 (`artifacts/stage9/ui-tests*/ui*-touch-summary.txt`); ранний probe cfg `-2` до mount нефатален |
| USB | `pass` | `04-network.txt:7` — `usb0 UP 169.254.42.1/24`; `11-dmesg.txt:611-613` — gadget bound `a600000.usb`, `usb0`, CDC ACM `/dev/ttyGS0`; в test4 и test7 gadget также жив (`diagnostics-test4/04-dmesg.txt:606-607`, `11-misc.txt:112`; `diagnostics-test7/08-touch.txt:15`); coldstart cycle1–3 и test8–11: USB-сеть и SSH работают; `11-dmesg.txt:707` — однократное `dwc3 ... request ... was not queued to ep1in` (аномалия) |
| SSH | `pass` | `03-systemd.txt:13-36` — `sshd` active; `12-journal.txt:852-853,881` — `0.0.0.0:22`, `[::]:22`, `Accepted publickey`. Холодные старты: test7 cycle1–3 — SSH 3/3, новые boot_id (`coldstart/cycleN/06-timing.txt`); test8–test11 — SSH OK в каждом цикле (`coldstart8/A/06-timing.txt:26-27`, `coldstart9/A:14`, `coldstart10/A:16`, `coldstart10/B:15`, `coldstart11/A:16`) |
| Зарядка | `pass` | test1–test6: см. историю ниже; test7 (`0004` + bit7): `pm8150b-charger` `ONLINE=1`, `STATUS=Charging`, `CURRENT_NOW` 53845→153435, `USB_TYPE=CDP`; `qcom-battery` `Charging`, −195800→−66894, `CAPACITY=65` (`diagnostics-test7/04-power-trend.txt`). `diagnostics-test7-long/power-trend-10min.txt`: `Charging`, charger ~202–204 мА, capacity 66 (без роста за 10 мин). `diagnostics-charge-hub/charge-window-final.log`: 90 сэмплов за 900 с, `Charging`; charger ток до 652030 мкА (`:53`), `CURRENT_MAX=550000`, battery ток положительный до 356445 мкА, capacity 53→54 (`:40`)→55 (`:75`); `state-before.txt:47` — 53, `state-final.txt:47` — 55, charger `CURRENT_NOW=553415`, battery `CURRENT_NOW=280273`. В `diagnostics-smoke7/08-final.txt:15-23` после 30-мин нагрузки снова `capacity=53` при `Charging` и положительном токе — FG/ёмкость требует наблюдения. Штатный путь, ток не менялся; по `docs/test-methods.md` §5 — `pass` |
| Thermal control | `pass` | 30-минутный smoke (`diagnostics-smoke7/summary.txt`): 61 сэмпл, `duration_s=1817.06` (~30.3 мин), CPU max 85.7 °C (`cpu6-top-thermal`, `< passive 90`), GPU 58.8 °C (`< passive 85`), cluster 77.6 °C (`< hot 90`), PMIC 61.852 °C (`< passive 95`), battery 41.0 °C; `stop_threshold_violations=none`, passive/hot/critical не достигнуты (`summary.txt:36-42`); panic/oops/watchdog/reboot нет, multi-user сохраняется (`08-final.txt`), возврат 23 с и 4/4 SHA (`reboot-return-smoke7.log`, `recovery-after-smoke7.json`). Ранее: 28 зон и trip points из DTB, максимумы 31.9–33.8 °C на test1–test7 (`diagnostics-test*/`) |

## Статусы P1–P3 после этапа 10

P0-статусы выше не менялись. P1–P3 (не P0; отдельная шкала):

| P1–P3 компонент | Наш статус ALT | Основание и ограничение |
|---|---|---|
| Wi‑Fi | `pass` | `artifacts/stage13/cycle/04-wifi.txt`: `wlan0` UP, `nmcli dev` connected (канал 36, 5180 МГц, 80 МГц), 13 SSID (`iw`)/19 (`nmcli`), `WLAN.HL.3.0.c2-00350`; `remoteproc0 modem running`. Root cause до фикса: WLFW-краш `WCSS_WLAN1_GDSCR.PWR_ON` на generic `board-2.bin` без `Xiaomi_raphael` (`artifacts/stage12/cycle/02-dmesg.txt`); исправлено `board-2.bin` linux-firmware (`c49d2f18…`; blob == стоковый `BD_F11GL.BIN`, `88b7167f…`), `qcom,calibration-variant="Xiaomi_raphael"`, `vdd-3.3-ch1-supply`. Остаточный спам `chan info: invalid frequency 0 (idx 41 out of bounds)`; MAC случайный (`invalid MAC address; choosing random`) |
| Bluetooth | `pass` | `artifacts/stage12/cycle/04-bt.txt`: `hci0` UP RUNNING, HCI 5.1, `crbtfw21.tlv` + `qca/raphael/crnv21.bin` → `QCA setup on UART is completed`, `local-bd-address` применён (LAA placeholder), `Powered: yes`, скан 12 устройств; stage13 `cycle/05-bt.txt`: bring‑up и `Powered: yes` (скан 0 из non-tty). До фикса `btqca` просил `crbtfw01.tlv` (-2); патч `0008` (upstream `99b2c531…`), `btqca.ko` `4db305b3…`. Нюансы: `Frame reassembly failed (-84)` однократно, `AOSP capabilities length 19 too short`, `kernel lacks bnep-protocol support`, `Failed to set default system config for hci0` |
| GPU acceleration (Freedreno) | `pass` | `artifacts/stage10/p1-live/02-gpu-after.txt`: `Creating GLES2 renderer`, `Using OpenGL ES 3.2 Mesa 25.2.8`, `GL vendor: freedreno`, `GL renderer: FD640`; stage13 `cycle/03-journal.txt:1277-1280`; dmesg `Loaded GMU firmware v2.0.261` (a640_gmu.bin), `a630_sqe.fw`; zap/SCM ошибок нет. Drop-in `WLR_RENDERER=gles2 GSK_RENDERER=gl`; pixman-бэкап сохранён. `FD640` |
| Звук | `partial` | stage10 `p1-sound2/03-speaker-test.txt`: card0 `Xiaomi Mi 9T Pro`, TFA9874 `0x0c74`, DAPM Speaker On, `speaker-test` rc=0; пользователь слышал тон (наблюдение). UCM2 установлен (`conf.d/sdm845/Xiaomi Mi 9T Pro.conf` + `Qualcomm/sm8150/raphael/HiFi.conf`), не проверен: на stage13 `--- no soundcards ---`, SLIM QMI `-110`, `sound deferred (SLIM Playback 1: codec dai not found)`; баг `tfa987x_setup_dcdc()` (`DCDC=0`), `missing qcom,mbhc-buttons-vthreshold-microvolt`, `ASoC: mux ... has no paths` ×12; PipeWire без sink; live rebind slim-ngd → Oops `qcom_slim_ngd_ssr_pdr_notify` (`tainted=640`) |
| Управление яркостью | `partial` | `artifacts/stage13/p1-live/04-brightness.txt`: brightness write (1500/500/1024) → `Invalid argument`, `actual_brightness` → `EINVAL`, `sd-bright ... Invalid argument`; `Failed to set gamma DSI-1` (`stage13/cycle/03-journal.txt:1541`); ранее яркость менялась из UI, но с артефактами (наблюдение). Нужен разбор драйвера панели/backlight/gamma |
| Кнопки | `partial` | `artifacts/stage13/p1-live/03-buttons.txt`: event0 `pm8941_pwrkey` `KEY_POWER` + logind `Power key pressed short`; event1 `pm8941_resin` `KEY_VOLUMEDOWN` — 4 нажатия; event2 `gpio_keys` `KEY_VOLUMEUP` — 0 событий при IRQ 4 (нужна повторная проверка); event3 touch; `input4` Headset Jack (`stage10/cycle/04-p1-dmesg.txt:86`) |
| Battery status | `pass` | `artifacts/stage12/cycle/07-state.txt`: 96 %, `Charging`, charger 203715 мкА; `stage13/cycle/06-state.txt`: 97 %, `Charging`, charger 253025 мкА, battery 3417 мкА, 4.54/4.29 В; P0-зарядка не деградировала |
| P2 (ModemManager/SIM/SMS/LTE/voice/GPS/suspend) | `untested`/`deferred` | `remoteproc0 modem running`, `rmtfs`/`tqftpserv` active (`stage13/cycle/01-boot.txt`); ModemManager: `couldn't create modem for device 'qcom-soc': Failed to find a net port in the QMI modem` (`stage13/cycle/03-journal.txt:1607`), нет `rmnet`/WWAN; SIM/SMS/LTE/voice/GPS/suspend не проверялись |
| P3 (камеры/popup/fingerprint/NFC/сенсоры) | `untested`/`deferred` | драйверы/узлы не включены (`i2c9` disabled, `pm8150l_flash` disabled); userspace нет; NFC — кандидат на i2c9 (`nxp-nci`), GPIO mismatch 41/103/113/48 |

Этап 8 закрыт 2026-12-23 по критериям выхода (фиксация — после
подтверждения пользователем): 3/3 холодных старта test12 A/B/C дошли до
SSH с `input3`, все P0 — `pass` с логами (экран — `pass` P0 с оговоркой
P1-яркости; UFS — чтение), smoke 30 мин на test7 без critical/passive
trip, panic/oops, watchdog и reboot (оговорка: smoke выполнялся до Goodix
fw-update), зарядка штатным путём `pass` (запись в разделы тогда не
выполнялась; возвраты в OrangeFox со сверкой 4 SHA256 после test1–test12,
coldstart и smoke7 выполнены).

**Этап 9 закрыт 2026-12-23 по критериям выхода с оговорками** (фиксация —
после подтверждения пользователем): Phosh-сессия 3/3 (+ boot2), touch в 4
углах и жестах, клавиатура Stevia, ориентация кнопкой, P0 не деградировал,
скриншоты/логи и visual-review APPROVE; яркость — `partial`; открыты
расхождение cmdline `root=LABEL=ALT-RAPHAEL` (root найден fallback,
`/dev/sda31`) и аномалия самопроизвольного ухода boot1 в fastboot без
panic/watchdog (похожая на test5 этапа 8). Запись только sda31 выполнена с
явного согласия; SHA256 p2 совпал, 4/4 SHA recovery после ручного входа в
OrangeFox (`reboot` из RAM-ALT загрузил MIUI). Подробности —
[reports/stage-9.md](reports/stage-9.md).

**Этап 10 в работе (2026-12-23), статус `partial`**: P1 частично —
Wi‑Fi, Bluetooth, GPU, battery status `pass`; звук, яркость, кнопки
`partial`; P2/P3 `untested`/`deferred`. По [reports/stage-10.md](reports/stage-10.md).
P0 не деградировал.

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
