# Отчёт по этапу 10 — аппаратная адаптация P1–P3 (P1, частично)

Дата проверки — 2026-12-23. Этап 10 **не закрыт**: выполнена часть P1
(Wi‑Fi, Bluetooth, GPU, battery status — `pass`; звук, яркость, кнопки —
`partial`), P2/P3 не начинали (`untested`/`deferred`). Данные взяты из
логов `artifacts/stage10/`, `artifacts/stage11/`, `artifacts/stage12/`,
`artifacts/stage13/` (вне Git). Устройство не прошивалось: загрузки —
`fastboot boot`; запись в rootfs `/dev/sda31` выполнялась только для
добавления firmware/daemons/UCM по явному согласию пользователя.
MAC-адреса, SSID и серийники из логов в отчёт не перенесены; в stage13
отдельно зафиксировано, что Wi‑Fi поднялся, но MAC-адрес случайный
(`ath10k_snoc ... invalid MAC address; choosing random`).

## 1. Что сделано

### P1: дерево, ядро, firmware, userspace

- **DTS `kernel/raphael-p1.dts`** (новый, оверлей поверх
  `sm8150-xiaomi-raphael.dts`, добавлен в коммите `15eca90b`). База — `p0` этапа 8/9;
  включены: `remoteproc_adsp`, `wifi` (+ `vdd-3.3-ch1-supply =
  <&vreg_l10c_3p3>`, `qcom,calibration-variant = "Xiaomi_raphael"`),
  `uart13`/`bluetooth` (+ локально-администрируемый placeholder
  `local-bd-address`, LAA), `gmu`, `gpu`, `i2c1`, `sound`,
  `remoteproc_mpss`; `&rmtfs_mem` получил обратно base
  `compatible`/`client-id`/`vmid`; `remoteproc_cdsp`, `remoteproc_slpi`,
  `i2c9`, `pm8150l_flash` остаются `disabled`. Итог: DTS p1 =
  p0 + ADSP/MPSS, Wi‑Fi/BT UART13, GPU/GMU, звук (I2C1/TFA9874).
  DTB по итерациям: stage10 `447c52cf…`, stage11 `8a706c48…`
  (mpss+rmtfs), stage12 `6a4333ee…` (bdaddr), stage13 `0ef87aa1…`
  (variant+ch1). Текущий прогон с `clang+dtc 1.8.1` даёт 35
  предупреждений upstream DTS (25 `unique_unit_address` + 8
  `interrupt_map` + 2 `avoid_unnecessary_addr_size`); 27 — историческое
  значение stage4 при kernel dtc 1.7.0 (без `interrupt_map`). Между
  прогонами p1 новых классов предупреждений нет (`dtb-warn1/2.log`
  совпадают, `dtb-diff.txt` — только phandle и добавленные свойства).
- **Патч `kernel/patches/0008-bluetooth-btqca-fix-wcn3998-rom-version.patch`**
  (новый, добавлен в коммите `15eca90b`): бэкпорт upstream-фикса
  `99b2c531e0e797119ae1b9195a8764ee98b00e65` (в mainline на
  2026-12-23 нет). Для WCN3998 `rom_ver = ((soc_ver & 0x0000f000) >>
  7) | (soc_ver & 0xf)`, иначе драйвер просил `qca/crbtfw01.tlv`
  вместо `crbtfw21.tlv`. Модуль `btqca.ko` пересобран в QEMU-госте
  (41192 Б, SHA256 `4db305b3…`, vermagic `6.16.9-alt-raphael SMP
  mod_unload aarch64`); `Image` не менялся (`5c0cbcb5…`).
- **Firmware (из стокового V12.5.6.0.RFKCNXM, локально, вне Git)**:
  - GPU: `qcom/a640_gmu.bin` (37680 Б, `3ff0c027…`), `qcom/sm8150/
    xiaomi/raphael/a640_zap.{mbn,b00,b01,b02}` (из `vendor.raw`).
  - ADSP: `adsp.mbn` + `adsp.b00..b13` (из `NON-HLOS.bin`);
  - MPSS/modem: `modem.mbn` + `modem.b00..b31`, кроме отсутствующих в
    FAT `b16`/`b21` (BSS-сегменты `p_filesz=0`, загрузчик их не
    запрашивает);
  - WLAN: `wlanmdsp.mbn` (4054436 Б, `be4a444f…`, из `NON-HLOS.bin`);
  - Bluetooth: `qca/crbtfw21.tlv` (229812 Б, `46a09f53…`) и
    `qca/raphael/crnv21.bin` (4710 Б, `148255b1…`) из `BTFM.bin`;
  - Wi‑Fi BDF: `ath10k/WCN3990/hw1.0/board-2.bin` (893528 Б,
    `c49d2f18…`) из linux-firmware; в нём есть запись
    `bus=snoc,qmi-board-id=ff,qmi-chip-id=30224,variant=Xiaomi_raphael`,
    blob побайтно совпадает со стоковым `BD_F11GL.BIN` (26328 Б,
    `88b7167f…`). Старый сжатый `board-2.bin.xz` переименован в
    `.xz.bak`, чтобы загрузчик взял сырой `board-2.bin`.
- **Rootfs (рабочий `/dev/sda31`, overlays в `artifacts/stage10..13/`)**:
  - ALT p11 `rmtfs` 1.2, `pd-mapper` 1.1, `tqftpserv` 1.1.1,
    `libqrtr1` 1.2 (`artifacts/stage12/rootfs-update/`); `rmtfs` и
    `tqftpserv` активны;
  - `tqftpserv` пересобран из linux-msm **v1.2** (commit `b6bb92d4…`),
    т.к. ALT 1.1.1 отвергал `/readonly/vendor/firmware/wlanmdsp.mbn`
    (`invalid path ... rejecting`); v1.2 поддерживает `/readonly`;
    `pd-mapper.service` отключён (`inactive/disabled`): отдельный
    daemon падал с `no pd maps available`, в ядре есть
    `qcom_pd_mapper`;
  - UCM2: `/usr/share/alsa/ucm2/conf.d/sdm845/Xiaomi Mi 9T Pro.conf`
    (`2c7f1608…`) и `Qualcomm/sm8150/raphael/HiFi.conf` (`1e24791a…`)
    с маршрутами Speaker (`QUAT_MI2S_RX … MultiMedia1`) и Headphones
    (WCD934x, экспериментальный);
  - GPU: drop-in `phosh.service.d/10-software.conf` заменён с pixman
    на `WLR_RENDERER=gles2 GSK_RENDERER=gl`; бэкап pixman
    `10-software.conf.pixman` оставлен; в `phoc.ini` закреплён
    `scale = 3` (после DPMS off/wake масштаб сбрасывался на 1).
- **`boot.img` (RAM, `layout_variant=p0`)**: stage10 `cef5a75a…`,
  stage11 `6ed0ae48…`, stage12 `406b8073…`, stage13 `cdc8e4d2…`
  (35241984 Б каждый); ядро `Image-goodix4` `5c0cbcb5…`, initramfs
  `ce8fe378…`, shim `d888146e…` без изменений.

### Результаты P1

- **Wi‑Fi — `pass`** (stage13, `artifacts/stage13/cycle/04-wifi.txt`):
  `wlan0` UP, `nmcli dev` — `connected`, канал 36 (5180 МГц, 80 МГц),
  скан 13 SSID (`iw`) / 19 записей (`nmcli`), firmware
  `WLAN.HL.3.0.c2-00350`; `remoteproc0 modem running`,
  `remoteproc1 adsp running`. До этого root cause падения: WLFW
  (`qcom_q6v5_pas ... wcss_fw_direct_wakeup.c: MAXIMUM POLL COUNT
  REACHED FOR WCSS_WLAN1_GDSCR.PWR_ON`, modem crash #1/#2, watchdog,
  `ath10k_snoc: firmware crashed!`) на generic BDF от 2025-10-10 без
  варианта `Xiaomi_raphael` (stage12 cycle). Исправлено: `board-2.bin`
  с `Xiaomi_raphael` + `qcom,calibration-variant` + `vdd-3.3-ch1`
  supply. Остаточный спам `ath10k_snoc: chan info: invalid frequency 0
  (idx 41 out of bounds)` не мешает подключению. Модули
  `ath10k_snoc`/`ath10k_core` в `modules`; драйвер загружен со stage10.
- **Bluetooth — `pass`** (stage12, `artifacts/stage12/cycle/04-bt.txt`;
  stage13 `cycle/05-bt.txt`): `hci0` `UP RUNNING`, HCI 5.1, QCA
  firmware `crbtfw21.tlv` + `qca/raphael/crnv21.bin` →
  `QCA setup on UART is completed`; `local-bd-address` применён
  (DT в обратном порядке, совпал с hci0); `bluetoothctl` — `Powered:
  yes`; скан 9 с → 12 уникальных устройств (stage12). В stage13 тот же
  bring‑up; скан из неинтерактивного `bluetoothctl` дал 0 (таймаут/
  отсутствие tty), при этом `hci0` UP и `Powered: yes`. Без фикса
  `btqca` контроллер просил `crbtfw01.tlv` (`-2`) и не поднимался.
  Нюансы: однократный `Frame reassembly failed (-84)`,
  `AOSP capabilities length 19 too short`, журнал
  `kernel lacks bnep-protocol support` (нет BNEP/PAN),
  `Failed to set default system config for hci0`.
- **GPU acceleration — `pass`** (`artifacts/stage10/p1-live/02-gpu-after.txt`,
  `artifacts/stage13/cycle/03-journal.txt`, `cycle/01-boot.txt`):
  drop-in `WLR_RENDERER=gles2 GSK_RENDERER=gl`; журнал `Creating GLES2
  renderer`, `Using OpenGL ES 3.2 Mesa 25.2.8`, `GL vendor:
  freedreno`, `GL renderer: FD640`; dmesg `Loaded GMU firmware
  v2.0.261` (a640_gmu.bin), `a630_sqe.fw` (штатное имя каталога A640)
  загружен после rootfs; ошибок zap/SCM нет. Пользователь отметил, что
  интерфейс субъективно быстрее (наблюдение, не лог). Pixman-fallback
  сохранён как бэкап.
- **Battery status/зарядка — `pass`** (P0 этапа 8 + stage12/13):
  `qcom-battery` `Charging` 96–97 %, `pm8150b-charger` `Charging`,
  `current_now` положительный (stage13: 253025 мкА у charger, 3417 мкА
  у батареи, 4.54/4.29 В; `tcpm-source-psy` 5 В). Пункт P1 закрыт.
- **Звук — `partial`**. stage10 (`p1-sound2`, `p1-live`): card0
  `Xiaomi Mi 9T Pro` (sdm845), WCD934x (chip id 0x108/0x401), TFA9874
  (`Chip revision: 0x0c74`), ADSP running; при включении
  `QUAT_MI2S_RX Audio Mixer MultiMedia1=1` DAPM `Speaker HiFi Playback
  / Speaker PWUP / Speaker Speaker` = On; `speaker-test -D hw:0,0 -c 2
  -r 48000 -F S16_LE -f 440 -t sine -l 1` — rc=0; пользователь слышал
  тон (наблюдение, не лог). Проблемы: (а) не было UCM2 (профиль
  написан и установлен, на stage13 проверить `alsaucm` не удалось —
  карта не поднялась); (б) в `tfa9872.c` `tfa987x_setup_dcdc()` читает
  `of_property_read_u32()` в неинициализированные stack-переменные и
  игнорирует ошибку; `SYS_CTRL0` = `0x0008` (`AMPE=1`, `DCDC=0`),
  DT-свойств `max-coil-current`/`first-boost-voltage` нет — кандидат на
  патч; (в) `missing qcom,mbhc-buttons-vthreshold-microvolt`;
  (г) `ASoC: mux ... has no paths` ×12 от WCD934x (не блокируют
  speaker); (д) на stage13 карта не поднялась: `--- no soundcards ---`,
  `qcom_q6v5_pas 17300000: timeout`, `slim-ngd QMI -110`,
  `platform sound: deferred probe pending: msm-snd-sdm845: SLIM
  Playback 1: codec dai not found`; вероятная причина — порядок/race
  ADSP/SLIM/QMI (pd-mapper отключён); (е) в PipeWire не было sink
  (`wpctl` — «Холостой выход»); (ж) попытка live `unbind`/`bind`
  slim-ngd дала `probe ... -EEXIST` (-17) и kworker Oops
  `qcom_slim_ngd_ssr_pdr_notify`, `tainted=640` (устройство жило;
  повторять невалидный rebind на живой системе нельзя).
- **Яркость — `partial`** (`artifacts/stage13/p1-live/04-brightness.txt`):
  запись в `/sys/class/backlight/ae94000.dsi.0/brightness` меняет
  значение (1024/1500/500), но каждый `write()` возвращает `EINVAL`;
  `actual_brightness` — `EINVAL`; `sd-bright: Failed to write
  brightness to device: Invalid argument`; в журнале `phosh: Failed
  to set gamma for DSI-1`. Ранее пользователь: яркость меняется из UI,
  но с артефактами. Нужен разбор драйвера панели/backlight/gamma
  (`ae94000.dsi.0`).
- **Кнопки — `partial`** (`artifacts/stage13/p1-live/03-buttons.txt`):
  `event0` `pm8941_pwrkey` — `KEY_POWER` press+release, logind
  `Power key pressed short`; `event1` `pm8941_resin` —
  `KEY_VOLUMEDOWN`, 4 нажатия; `event2` `gpio_keys` (`volume_up`,
  `KEY_VOLUMEUP`) — 0 событий при IRQ count=4 (не доставлено или не
  нажато); `event3` `goodix_ts` — touch; `input4` Headset Jack
  (stage10). Vol+ требует повторной проверки после ребута.
- **P2 (modem/SIM/SMS/LTE/voice/GPS/suspend)** — не начинали:
  `remoteproc0 modem running` (stage13), rmtfs/tqftpserv работают,
  но `ModemManager` в журнале: `couldn't create modem for device
  'qcom-soc': Failed to find a net port in the QMI modem` (нет
  `rmnet`/WWAN; `CONFIG_RMNET`/WWAN не включены). SIM/SMS/LTE/voice/
  GPS/suspend — `untested`/`deferred`.
- **P3 (камеры/popup/fingerprint/NFC/сенсоры)** — не начинали:
  драйверов/узлов нет (deferred probe); NFC возможен на i2c9
  (`nxp-nci`), но i2c9 disabled, GPIO mismatch 41/103/113/48,
  userspace нет. Статусы — `untested`/`deferred`.

### Аномалии и инциденты (с пометкой причина/статус)

1. **stage10 `systemctl restart phosh`** → цикл рестартов gnome-session
   (конфликт старого/нового session; лечение — `stop`, `reset-failed`,
   `start`); один раз система выпала в MIUI (запись без `sync`).
   Причина конфликта сессий; в эксплуатации не повторять restart на
   живой сессии.
2. **stage12 WCSS-краш (до BDF-фикса)** → зависание: USB-гаджет жив,
   SSH/serial молчат; помог жёсткий сброс. Причина — падение WCSS/WLFW
   на generic BDF; после `board-2.bin` + variant не воспроизводилось
   (stage13 Wi‑Fi поднялся).
3. **DPMS off/wake сбрасывал scale 1** → возвращено `wlr-randr
   --scale 3`, затем закреплено в `phoc.ini` (`scale = 3`).
4. **kworker Oops `qcom_slim_ngd_ssr_pdr_notify`** после live
   `unbind`/`bind` slim-ngd (`probe -EEXIST`); `tainted=640`. Причина —
   невалидный rebind при живом контроллере; не повторять.
5. **`Failed to set gamma DSI-1`** и `brightness` EINVAL — P1 яркость
   `partial` (см. выше).
6. **`goodix cfg -2`** в раннем probe (до mount rootfs) — нефатально,
   touch работает (P0 `pass`).
7. **`qcom-smbx-charger invalid property: 67`** — периодический спам,
   зарядка штатная.
8. **`gnome-remote-desktop-configuration.service` ABRT/degraded** в
   одном буте stage11 (`12-debug.txt`), в stage13 failed units = 0.
   Статус — не блокирует.
9. **`msm_dpu ... a630_sqe.fw failed -2`** на раннем этапе (до
   rootfs), затем загрузка с нового места; нефатально.
10. **Аномалии самовыхода test5 и stage9 boot1** не повторялись в
    stage10–13; причины не установлены, остаются открытыми.
11. **`ath10k_snoc: chan info: invalid frequency 0 (idx 41 out of
    bounds)`** — спам после ассоциации, не мешает.
12. **Wi‑Fi MAC случайный** (`invalid MAC address; choosing random`) —
    в stage13 `wlan0` получил случайный MAC; для стабильного адреса
    нужен `mac-address`/NVM/board-2 (отдельная задача).

## 2. Какие исходники изучены (URL/commit/дата)

Полный журнал — в [docs/sources.md](../sources.md) (S47–S57). Кратко:

- **Upstream btqca fix**: commit `99b2c531e0e797119ae1b9195a8764ee98b00e65`
  (2026-12-23; в mainline на дату нет), локальный бэкпорт —
  `kernel/patches/0008-bluetooth-btqca-fix-wcn3998-rom-version.patch`.
- **linux-msm/tqftpserv** v1.2, commit
  `b6bb92d40cfffe28621abcf7bfaa6d99beea46cb` (2026-12-23):
  `https://github.com/linux-msm/tqftpserv`; собран в ALT p11 builder
  (meson 1.9.1, ninja 1.12.2, gcc 13.2.1), SHA256 `f360cffa…`.
- **linux-firmware `board-2.bin`** (WCN3990/hw1.0), скачан 2026-12-23:
  `https://git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git/plain/ath10k/WCN3990/hw1.0/board-2.bin`,
  SHA256 `c49d2f18…`.
- **ALT p11 branch aarch64 RPMS.classic** (`ftp.altlinux.org`,
  `p11/branch/aarch64/RPMS.classic/`, скачано 2026-12-23):
  `rmtfs` 1.2-alt1, `pd-mapper` 1.1-alt1, `tqftpserv` 1.1.1-alt1,
  `libqrtr1` 1.2-alt1.
- **Стоковый V12.5.6.0.RFKCNXM** (S24/S32): `NON-HLOS.bin`
  (`7a3183eb…`) — modem/wlanmdsp/BD_F11GL; `BTFM.bin` — crbtfw21/
  crnv21; `vendor.raw` — a640_gmu/zap; `boot.img` — Goodix cfg.
- **Внешние кейсы BDF/WCN3990** (справочно, не использованы как
  доказательство): gts6l-mainline-linux
  (`https://github.com/Bentlybro/gts6l-mainline-linux/blob/master/docs/WIFI.md`),
  guacamole_nura
  (`https://github.com/emilyastranova/guacamole_nura`),
  LG mh2lm
  (`https://github.com/cheipstudio-cmyk/cheip-os/blob/main/devices/lg-mh2lm/README.md`),
  howtocuddle/xiaomi_raphael
  (`https://github.com/howtocuddle/xiaomi_raphael`) — доступ 2026-12-23.

## 3. Какие файлы созданы или изменены

- Создано: `docs/reports/stage-10.md` (этот отчёт).
- Изменено: `docs/hardware-support.md`, `docs/kernel.md`,
  `docs/sources.md`, `docs/boot-image.md`, `docs/rootfs.md`,
  `CHANGELOG.md`, `ROADMAP.md`.
- Новые файлы кода/патчей (добавлены в коммите `15eca90b`):
  `kernel/raphael-p1.dts`,
  `kernel/patches/0008-bluetooth-btqca-fix-wcn3998-rom-version.patch`.
- Артефакты (вне Git): `artifacts/stage10/` (`boot.img`, `manifest.json`,
  `SHA256SUMS`, `raphael-p1.dtb`, `cycle/`, `p1-live/`, `p1-sound2/`,
  `p1-sound3/`, `recovery2..4/`, `rootfs-firmware/`), `artifacts/stage11/`
  (`boot.img`, `manifest.json`, `kernel/build-btqca.log`,
  `kernel/guest-*.txt`, `cycle/`, `live/`, `rootfs-update/`),
  `artifacts/stage12/` (`boot.img`, `manifest.json`, `cycle/`, `live/`,
  `live2/`, `rootfs-update/`, `rootfs-update2/`, `rpms/`),
  `artifacts/stage13/` (`boot.img`, `manifest.json`, `cycle/`,
  `live/`, `p1-live/`, `firmware/`, `rootfs-update3/`,
  `rootfs-update4/`, `dtb-*.log`, `dtb-diff.txt`,
  `raphael-p1.decompiled.dts`).

## 4. Какие команды выполнены

- Сборка DTB: DTS скопирован в дерево `arch/arm64/boot/dts/qcom/`
  (`raphael-p1.dts` + строка в Makefile), сборка в QEMU-госте ALT p11,
  сравнение `dtc -I dtb -O dts` и `dtb-warn1/2.log`.
- Сборка `btqca.ko`: в QEMU-госте `make O=.../kbuild/full modules -j4`
  после `touch drivers/bluetooth/btqca.c`; проверка `vermagic` и SHA256
  (`artifacts/stage11/kernel/build-btqca.log`, `guest-after.txt`).
- Сборка `boot.img`: `scripts/stage8/build_p0.py` с `Image-goodix4`,
  соответствующим DTB, `rootsearch-cfg-fw.cpio.zst` и
  `--cmdline-append "root=LABEL=ALT-RAPHAEL"`; roundtrip-проверка и
  `manifest.json`/`SHA256SUMS` для stage10–13.
- Передача rootfs-overlay: `tar -C artifacts/stageN/rootfs-update -cf -
  usr | ssh root@... 'tar -C / -xf - && sync'`; проверка SHA256
  файлов на устройстве по MANIFEST (`B-verify2.txt`, `live/01-update*`).
- `board-2.bin`: загрузка raw-файла через SSH, переименование
  `board-2.bin.xz -> .xz.bak`, `sha256sum` на устройстве
  (`artifacts/stage13/live/02-board2.txt`).
- Прошивка не выполнялась: только `fastboot getvar product/unlocked` и
  `fastboot boot artifacts/stageN/boot.img` (`cycle/fastboot.log` всех
  этапов), SSH по IPv6 link-local.
- Тесты/съём: `dmesg`, `journalctl -b`, `/proc/asound/*`, `amixer`,
  `speaker-test`, `alsaucm`, `wpctl`, `hciconfig`, `bluetoothctl`,
  `nmcli`, `iw`, `/sys/class/backlight/*`, `evtest`/чтение
  `/dev/input/eventN`, `wlr-randr`, `grim`, `systemctl`.

## 5. Какие тесты пройдены и их результат

| Проверка | Результат | Основание |
|---|---|---|
| Wi‑Fi: ассоциация, скан, firmware | **`pass`** | `artifacts/stage13/cycle/04-wifi.txt`: `wlan0` UP, `nmcli dev` connected (канал 36, 5180 МГц, 80 МГц), 13 SSID (`iw`)/19 (`nmcli`), `WLAN.HL.3.0.c2-00350`, `remoteproc0 modem running`, `remoteproc1 adsp running`; WLFW-краш до фикса — `artifacts/stage12/cycle/02-dmesg.txt` |
| Bluetooth: hci0, firmware, скан | **`pass`** | `artifacts/stage12/cycle/04-bt.txt`: `UP RUNNING`, HCI 5.1, `crbtfw21.tlv` + `crnv21.bin`, `QCA setup on UART is completed`, `Powered: yes`, скан 12 устройств; `stage13/cycle/05-bt.txt`: bring‑up, `Powered: yes`, скан 0 из non-tty |
| GPU/Freedreno | **`pass`** | `artifacts/stage10/p1-live/02-gpu-after.txt`: `Creating GLES2 renderer`, `OpenGL ES 3.2 Mesa 25.2.8`, `GL vendor: freedreno`, `GL renderer: FD640`; `stage13/cycle/03-journal.txt:1277-1280`; dmesg `Loaded GMU firmware v2.0.261`; zap/SCM errors нет |
| Battery status/зарядка (P1) | **`pass`** | `artifacts/stage12/cycle/07-state.txt`: 96 %, `Charging`, charger 203715 мкА; `stage13/cycle/06-state.txt`: 97 %, `Charging`, charger 253025 мкА, battery 3417 мкА, 4.54/4.29 В |
| Звук: card0, TFA9874, speaker-test | **`partial`** | `artifacts/stage10/p1-sound2/00-boot.txt`, `03-speaker-test.txt`: card0 `Xiaomi Mi 9T Pro`, TFA `0x0c74`, DAPM Speaker On, `speaker-test` rc=0; пользователь слышал тон (наблюдение); `p1-sound3/06-findings.md`: баг DCDC, mbhc, mux ×12; `stage13/cycle/02-dmesg.txt`: `--- no soundcards ---`, SLIM QMI `-110`, sound deferred; UCM установлен (`stage13/p1-live/01-ucm-files.txt`), не проверен |
| Яркость | **`partial`** | `artifacts/stage13/p1-live/04-brightness.txt`: write 1500/500/1024 → `Invalid argument`, `actual_brightness` EINVAL, `sd-bright ... Invalid argument`; `Failed to set gamma DSI-1` (`stage13/cycle/03-journal.txt:1541`); ранее UI-регулировка с артефактами (наблюдение) |
| Кнопки | **`partial`** | `artifacts/stage13/p1-live/03-buttons.txt`: event0 `KEY_POWER` + logind; event1 `KEY_VOLUMEDOWN` 4 нажатия; event2 `KEY_VOLUMEUP` 0 событий при IRQ 4; event3 touch; `input4` Headset Jack (`stage10/cycle/04-p1-dmesg.txt:86`) |
| P0 не деградировал | **`pass`** | stage13: root `/dev/sda31`, systemd `running`, failed units 0, phosh active, DSI 1080×2340, SSH/`usb0`, touch, `Charging`, thermal max 39.6 °C, panic/oops нет (до live rebind slim-ngd) |
| P2 (modem/SIM/SMS/LTE/voice/GPS/suspend) | **`untested`/`deferred`** | `remoteproc0 modem running` (`stage13/cycle/06-state.txt`), rmtfs/tqftpserv active; `ModemManager`: `couldn't create modem ... Failed to find a net port in the QMI modem` (`stage13/cycle/03-journal.txt:1607`); SIM/SMS/LTE/voice/GPS/suspend не проверялись |
| P3 (камеры/popup/fingerprint/NFC/сенсоры) | **`untested`/`deferred`** | драйверы/узлы не включены (`i2c9` disabled, `pm8150l_flash` disabled), userspace нет; NFC — кандидат на i2c9 (`nxp-nci`) с GPIO mismatch 41/103/113/48 |

## 6. Какие проблемы обнаружены

1. **BDF без варианта `Xiaomi_raphael`** → WLFW-краш WCSS/SRPLL и
   падение modem; исправлено `board-2.bin` из linux-firmware +
   `qcom,calibration-variant` + `vdd-3.3-ch1-supply`. Остаточный спам
   `chan info: invalid frequency 0` не блокирует.
2. **Wi‑Fi MAC случайный** — `ath10k_snoc ... invalid MAC address;
   choosing random`; нужен стабильный MAC (NVM/board-2/DT).
3. **Звук `partial`**: баг `tfa987x_setup_dcdc()` (неинициализированные
   stack-переменные, `DCDC=0`); нет `qcom,mbhc-buttons-vthreshold-microvolt`;
   `ASoC mux ... has no paths` ×12; на stage13 звуковая карта не
   поднялась (SLIM QMI `-110`, sound deferred, вероятно race/порядок
   ADSP/SLIM после отключения `pd-mapper`); UCM2 написан, но не
   проверен; в PipeWire нет sink; live `unbind`/`bind` slim-ngd
   приводит к kworker Oops `qcom_slim_ngd_ssr_pdr_notify`
   (`tainted=640`).
4. **Яркость `partial`**: `brightness` write → `EINVAL`,
   `actual_brightness` → `EINVAL`, `Failed to set gamma DSI-1`;
   требуется разбор драйвера панели/backlight/gamma.
5. **Кнопки `partial`**: `KEY_VOLUMEUP` (event2) не доставлен (0
   событий при IRQ 4) — нужна повторная проверка/разбор gpio-keys/SPMI
   IRQ.
6. **`pd-mapper.service`** отключён: отдельный daemon падает `no pd
   maps available`; используется `qcom_pd_mapper` в ядре. Возможное
   влияние на порядок инициализации SLIM/ADSP требует проверки.
7. **P2/P3** не начаты: для modem данных нужны `rmnet`/WWAN и
   modem-конфигурация; для камер/popup/fingerprint/сенсоров —
   драйверы и firmware; NFC — i2c9/GPIO/userspace.
8. **Аномалии**: restart phosh → цикл gnome-session и однажды MIUI;
   WCSS-краш → зависание до жёсткого сброса; DPMS off/wake сбрасывает
   scale; Oops при live slim-ngd rebind; `invalid property: 67` спам;
   `goodix cfg -2`; `gnome-remote-desktop-configuration` ABRT в одном
   буте stage11; открытые аномалии test5/stage9 boot1 не повторялись.

## 7. Какие решения приняты

- **Статусы P1:** Wi‑Fi, Bluetooth, GPU/Freedreno, battery status —
  `pass` с логами; звук, яркость, кнопки — `partial`; P2/P3 —
  `untested`/`deferred`. Новых ADR не требуется.
- **Wi‑Fi:** использовать стоковый BDF через `board-2.bin` linux-firmware
  (запись `Xiaomi_raphael` совпадает со стоковым `BD_F11GL.BIN`) и
  DT `qcom,calibration-variant="Xiaomi_raphael"` + `vdd-3.3-ch1-supply`;
  старый `board-2.bin.xz` держать переименованным.
- **Bluetooth:** принять локальный бэкпорт btqca WCN3998 (0008) и
  placeholder `local-bd-address` (LAA); реальный адрес — отдельно
  (NVM/board-2), не из стока.
- **GPU:** принять GLES2/Freedreno (`WLR_RENDERER=gles2`,
  `GSK_RENDERER=gl`), pixman-бэкап сохранить; firmware GPU/ADSP/MPSS
  из стокового ROM (локально, вне Git).
- **Userspace QMI/QRTR:** `rmtfs` + `tqftpserv` v1.2 (с `/readonly`);
  `pd-mapper.service` отключён в пользу `qcom_pd_mapper`.
- **Звук:** UCM2-профиль установлен; кандидаты на исправление —
  `tfa987x_setup_dcdc()`/DCDC, `qcom,mbhc-buttons-vthreshold-microvolt`,
  проверка порядка SLIM/ADSP и `qcom_pd_mapper` (без live rebind
  slim-ngd).
- **Яркость/кнопки:** оставить `partial` до разбора драйвера
  backlight/gamma и повторной проверки Vol+.
- **Безопасность:** в отчёт и артефакты не вносить MAC/SSID/серийники;
  прошивка разделов не выполнялась; изменения rootfs — только
  firmware/daemons/UCM по согласию.

## 8. Что требуется от пользователя

- Подтвердить статусы P1: Wi‑Fi/BT/GPU/battery — `pass`; звук/яркость/
  кнопки — `partial`; согласовать, считать ли этап 10 `partial` до
  закрытия P1 (звук/яркость/Vol+) или переходить к P2.
- Перезагрузить устройство в stage13-конфигурации и проверить:
  звук через UCM2 (`alsaucm`/PipeWire) и слышимость; `KEY_VOLUMEUP`
  (event2) при нажатии; поведение Wi‑Fi/звука после ребута.
- Решить по открытым вопросам: чинить ли `tfa987x_setup_dcdc()` и
  `qcom,mbhc-buttons-vthreshold-microvolt`; разбирать ли
  backlight/gamma (`dsi`/`ae94000`); нужен ли стабильный MAC Wi‑Fi;
  продолжать ли P2 (modem/SIM) с учётом отсутствия `rmnet`/WWAN.
- Не выполнять live `unbind`/`bind` slim-ngd (получен Oops); для
  проверки звука — только ребут.

## 9. Следующий этап и его критерий выхода

Следующий шаг — **добор P1 (звук, яркость, Vol+) и затем P2** в рамках
этапа 10. Критерий выхода этапа 10 по [ROADMAP.md](../../ROADMAP.md):
для заявленного milestone все заявленные пункты имеют `pass` и лог;
остальные — явный статус `partial`/`fail`/`untested`/`deferred`.
Текущее состояние: этап 10 `partial` (P1 частично, P2/P3 не начаты).

Для P2 сначала нужны `CONFIG_RMNET`/WWAN и modem-данные (ModemManager
сейчас не находит net port в QMI modem), затем SIM/SMS/LTE/voice и
GPS/suspend; для P3 — драйверы камер/popup/fingerprint/сенсоров и
NFC (i2c9/GPIO/userspace) либо явный `deferred`.
