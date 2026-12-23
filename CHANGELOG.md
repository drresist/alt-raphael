# Changelog

## [Unreleased] — 2026-12-23

### Added

- Разбор исходного плана: `docs/plan-review.md`.
- Журнал источников `docs/sources.md`, архитектура и реестр рисков.
- Архитектурные решения ADR-0001…ADR-0004.
- Базовые файлы репозитория: README, AGENTS, лицензия, `.gitignore`, Makefile.
- Проверка документации `make validate` и CI-workflow для неё.
- Отчёт по этапу 0: `docs/reports/stage-0.md`.
- Этап 1: `docs/build-environment.md`, отчёт `docs/reports/stage-1.md`,
  манифест `configs/stage1.json` и закоммиченные списки пакетов.
- Скрипты этапа 1: `scripts/stage1/fetch_inputs.py`,
  `scripts/stage1/provision_host.sh`, `scripts/stage1/build_def.sh`;
  цели `stage1-inputs`, `stage1-build`, `stage1-verify`,
  `kernel-toolchain-info`.
- Проверка `scripts/validate_stage1.py`: манифест и документация согласованы.
- Этап 4: `docs/kernel.md`, `configs/stage4.json`, `kernel/config/`,
  `kernel/raphael-ram.dts`, `kernel/patches/`,
  `scripts/stage4/{fetch_source.py,build_kernel.sh}`,
  `scripts/validate_stage4.py`, `tests/test_stage4.py` и цель
  `stage4-verify`.
- Этап 5: `docs/rootfs.md`, `configs/stage5.json`, `scripts/stage5/`,
  `scripts/validate_stage5.py`, `tests/test_stage5.py` и цель
  `stage5-verify`; минимальный консольный rootfs дошёл до multi-user
  в QEMU/HVF, статус `partial` по ADR-0002.
- Этап 6: `docs/boot-image.md`, `configs/stage6.json`, `boot/` (shim и
  v1/OMR1 упаковка), `initramfs/init`, `scripts/stage6/`,
  `scripts/validate_stage6.py`, `tests/test_stage6.py` и цель
  `stage6-verify`; собран `boot.img` 95879168 байт, проверены v1,
  OMR1, shim_host и QEMU/HVF сценарии.
- Этап 7: `docs/reports/stage-7.md`, `configs/stage7.json`,
  `scripts/validate_stage7.py`, `tests/test_stage7.py` и цель
  `stage7-verify`; ALT Mobile 11.0 загружен на raphael через slim-вариант
  RAM-образа, проверены systemd, USB-сеть, консоль и SSH, возврат в
  OrangeFox и совпадение SHA256 четырёх разделов.
- Этап 8: зафиксирована `docs/test-methods.md` — thermal zones и trip
  points из DTB, холодные старты, 30-минутная нагрузка, зарядка и критерии
  остановки до аппаратных проб.
- Этап 8: `docs/reports/stage-8.md` — первая промежуточная P0-диагностика
  образа `layout_variant=p0`; статусы обновлены в `docs/hardware-support.md`
  (UFS/чтение, USB и SSH `pass`; экран `partial`; touchscreen `fail` с
  root cause; зарядка и thermal `partial`).
- Этап 8: выполнены циклы test2–test4: DTS-фикс probe зарядки
  (`monitored-battery`/`power-supplies`), initramfs с
  `goodix_gt9886_cfg_f11.bin` из стокового `boot.img` и узлы
  Type-C/VBUS. `goodix_gt9886_cfg_f11.bin` (SHA256 `fb5747…`, 1730 байт)
  извлечён детерминированным `artifacts/stage8/tools/extract_stock_cfg.py`;
  factory `base-0.dtb` восстановлен из appended FDT #0 того же boot.img;
  публичные альтернативы cfg не использованы. Touchscreen переведён в
  `partial` (драйвер, `input3`/`event3`, IRQ; физическое касание не
  проверялось), зарядка остаётся `partial` (probe исправлен, Type-C sink
  5 В видит, но `ONLINE=0`, ток отрицательный — не заряжается). Возвраты
  в OrangeFox после test2–test4 сверены по 4 SHA256.
- Этап 8: циклы test5, test5b, test6 и test7 — backport upstream SMB5 v4
  (`kernel/patches/0003-qcom-smbx-backport-smb5-upstream.patch`) и
  локальный фикс `kernel/patches/0004-qcom-smbx-smb5-usbin-fixes.patch`
  (`USBIN_LOAD_CFG 0x65→0x365`, явный сброс
  `SUSPEND_ON_COLLAPSE_USBIN_BIT` в маске AICL-опций). На test7 зарядка
  пошла: `pm8150b-charger` `ONLINE=1`, `Charging`, ток 53845→153435 мкА,
  `usb_type=CDP`; `qcom-battery` `Charging`, −195800→−66894 мкА,
  `CAPACITY=65` за 30 с не выросла (рост ещё не подтверждён). Аномалия
  test5: самопроизвольный переход в OrangeFox без `reboot` (причина не
  установлена). Возвраты test5b/test6/test7 сверены по 4 SHA256.
- Этап 8: циклы test8–test11 и локальные патчи Goodix
  `0005-goodix-ts-stability`, `0006-goodix-ts-power-sequence`,
  `0007-goodix-ts-robust-init`; в `kernel/raphael-p0.dts` добавлен
  `&tp_active` (gpio122/54/98/100, DTB `798f59e3…`). Физическое касание
  подтверждено на test7 warm (`diagnostics-touch/touch-summary.txt`: 2168
  событий `event3`, `BTN_TOUCH` 20/21, 3 слота, X 19..1066, Y 12..2331).
  Холодный старт нестабилен: test7 cycle1 ok, cycle2/3 fail; после
  патчей test10 A ok, test8 A/test9 A/test10 B/test11 A fail (`IC not
  ready`, `r:-11`, doze disable FAILED, gpio122 low). Причина не
  установлена; touchscreen — `partial`.
- Этап 8: холодные старты и smoke — 3/3 холодных старта test7 дошли до
  SSH (новые boot_id, 4/4 SHA256), но touch 2/3 fail; после фиксов
  SSH 5/5 и 4/4 SHA, touch 1/5. 30-минутный smoke
  (`diagnostics-smoke7/`): 61 сэмпл, 1817 с, CPU 85.7 °C, GPU 58.8 °C,
  cluster 77.6 °C, PMIC 61.85 °C, battery 41.0 °C, без critical/passive
  trip, panic/oops/watchdog/reboot; возврат 23 с, 4/4 SHA256. Thermal
  control — `pass`.
- Этап 8: зарядка финализирована — `diagnostics-test7-long/` (10 мин,
  `Charging`, ~203 мА) и `diagnostics-charge-hub/` (90 сэмплов, capacity
  53→55, charger ток до 652030 мкА, `CURRENT_MAX=550000`, battery ток
  положительный до 356445 мкА); статус — `pass`. В `diagnostics-smoke7/`
  после нагрузки снова `capacity=53` при `Charging` — наблюдение FG.
- Этап 8: разобран `fb0: sys_imageblit/fillrect framebuffer is not in
  virtual address space` — косметический warn (`msm_fbdev.c` не ставит
  `FBINFO_VIRTFB`), fbcon рисует; фикс не делался.
- Этап 8: решена холодная нестабильность Goodix — штатный firmware
  update. По dmesg стокового OrangeFox recovery (`recovery-dmesg/`) в
  том же случае запускается `Firmware needs to be updated` →
  `goodix_load_isp` → flash subsystem 1…10 → `Firmware update
  successfully`. Включён `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y`
  (`kernel/config/full.config` SHA256 `37dae74b…`,
  `configs/stage4.json` обновлён; в логе сборки собирается
  `goodix_gtx8_update.o`, `build-goodix4.log`, `RC=0`); в
  `0007-goodix-ts-robust-init.patch` при `UPDATE=y`
  `GOODIX_CFG_RETRY_TIMES=1` (SHA256 `55fa0ce3…`). Стоковый
  `goodix_gt9886_fw_f11.bin` (88320 Б, SHA256 `aa0964…`, VID
  `03 04 02 27`, checksum `0x2c5c`) извлечён из `.rodata` kernel
  OrangeFox recovery (offset 21732340, backup `recovery.img`); initramfs
  `initramfs-slim3-cfg-fw.cpio.zst` SHA256 `ea6e8b3f…` (cfg `fb5747…` +
  fw `aa0964…`). `&tp_active` в `kernel/raphael-p0.dts` откачен к
  стоковому (DTB `915e0824…`); альтернативы fw MiCode OSS VID 13 и MIUI
  TGZ VID 23 не использованы.
- Этап 8: test12 (образ `ce4f284c…`, 85889024 Б, ядро `Image-goodix4`
  `5c0cbcb5…`, DTB `915e0824…`, initramfs `ea6e8b3f…`) — три холодных
  старта A/B/C: SSH 3/3, `input3` 3/3 (A/C после fw update ~19.3 с,
  B без update за 1.319 с), Startup 8.853/7.680/7.684 с, зарядка
  `Charging` 81/82/82%, thermal max 33.8/34.9/34.9 °C, panic/oops нет;
  возвраты +81/+56/+56 с, 4/4 SHA256. В C attempt1 ожидание fastboot
  (300 с) не дождалось — телефон остался в recovery, цикл повторён.
- Этап 8: `test12/touch-warm` — дополнительный холодный старт (fw update
  был) с физическим касанием: 30-с съём `event3` через serial-консоль
  (SSH link-local не ответил) — 163512 Б, 6813 событий, span 29.797 с,
  `BTN_TOUCH` 58/58, слоты 0..3, X 5..1075, Y 4..2339, `TRACKING_ID`
  −1..126; возврат +24 с, 4/4 SHA256. Touchscreen — `pass`.
- Этап 8: экран переведён в `pass` (P0) с оговоркой: DSI-1/fb0 1080×2340,
  backlight 1024/2047, консоль визуально подтверждена; `fb0` warn
  косметический; регулировка яркости — P1/`untested`, не блокирует P0.
  Все P0 (`pass`) и критерии этапа 8 выполнены; этап 8 закрыт
  2026-12-23 (фиксация — после подтверждения пользователем), следующий —
  этап 9 (UI). Оговорка: 30-мин smoke выполнен на test7 (до Goodix
  fw-update).
- Этап 9: отчёт `docs/reports/stage-9.md`; официальный образ этапа 1
  (`alt-mobile-phosh-def-20261222-aarch64.img`, 9.26 GiB raw, 1716
  пакетов, Phosh 0.49) адаптирован in-place: метка `ALT-RAPHAEL`,
  `raphael` UID/GID 1000, SSH-ключ, `ttyGS0`, NM `usb0` unmanaged, Goodix
  cfg/fw, модули `6.16.9-alt-raphael`, phosh software drop-in
  (`WLR_RENDERER=pixman`), `display-manager.service` → `phosh.service`
  (откат — `phrog.service`); `e2fsck -fn` чисто. Эталон `.img.xz` не
  тронут; raw SHA `22650624…` → `775848c1…`.
- Этап 9: `scripts/stage9/build_rootsearch.sh` (root-search initramfs +
  Goodix cfg/fw → `rootsearch-cfg-fw.cpio.zst`, SHA `ce8fe378…`,
  835906 Б); в `scripts/stage8/build_p0.py` добавлен опциональный
  `--cmdline-append` (без флага поведение прежнее). Собран `boot.img`
  `ea2ab4c3…` (35241984 Б, p0, `Image-goodix4` `5c0cbcb5…`, DTB
  `915e0824…`); QEMU root-search init → `ROOTFS_OK`.
- Этап 9: rootfs записан только в `/dev/sda31` (с явного согласия):
  `dd if=raw bs=1M skip=257 count=9229 | zstd -3 | ssh 'zstd -d | dd
  of=/dev/sda31 bs=4M conv=fsync'`, `DD_RC=0`, 9677307904 Б, 168 с,
  57.5 МБ/с; SHA256 p2 `2a24dcb6…` совпал с устройством; `blkid`:
  `LABEL="ALT-RAPHAEL"`, `UUID="35d4b969-1db1-4cdc-9e2f-242a104f88a9"`,
  `TYPE="ext4"`. После записи `reboot` из RAM-ALT загрузил MIUI (не
  OrangeFox); OrangeFox проверен вручную — 4/4 SHA и verify rc=0.
- Этап 9: Phosh-сессия 3/3 холодными стартами (`62e4755d…`,
  `99c3c6d3…`, `771a8c47…`; повтор `dbf5c510…`): DRM `card0-DSI-1`
  1080×2340@60, pixman, `fb0 msmdrmfb`, backlight, `input3`/`event3`,
  SSH/`usb0`, `Charging`, thermal 35.3–42.3 °C, panic/oops нет.
  UI-тесты: touch 4 угла и свайпы (`ui-tests` 62 down/up,
  TL12/TR31/BL9/BR84; `ui-tests2` 3 касания/1 свайп; `ui-tests3` 34
  касания, strict TL6/TR7/BL5/BR6, 4 свайпа, X 16..1063 Y 26..2322),
  клавиатура Stevia (`osk-wayland`, печать подтверждена), ориентация
  кнопкой, яркость `partial` (с артефактами, `Failed to set gamma for
  DSI-1`), скриншоты 1080×2340 и visual-review APPROVE (minor UX).
  Временный локальный пароль задан через `chpasswd`/tcb, `faillock
  --reset`; значение в отчёт не входит, владельцу — сменить.
- Этап 9: открытые вопросы — cmdline `root=LABEL=ALT-RAPHAEL` не дошёл
  до `/proc/cmdline` (root найден fallback в `/sys/class/block`,
  `/dev/sda31`); аномалия boot1 `771a8c47…` — самопроизвольный уход в
  fastboot через ~12 мин без panic/watchdog (причина не установлена;
  похожая аномалия test5 — возврат в OrangeFox); goodix cfg `-2` в раннем
  probe, `msm_dpu ... no GPU device`, `phosh Unable to toggle OSK`,
  NM logind `-2`, `qcom-smbx-charger invalid property: 67`.
  GPU/Freedreno — `untested`/`deferred` (pixman); Wi-Fi/звук/батарея и
  P2/P3 — `untested`. **Этап 9 закрыт 2026-12-23 с оговорками**
  (фиксация — после подтверждения пользователем); следующий — этап 10
  (P1–P3).
- Этап 10: отчёт `docs/reports/stage-10.md`; этап **в работе
  (`partial`)**: P1 частично, P2/P3 не начаты. Добавлены (не
  закоммичены): `kernel/raphael-p1.dts` (p0 + ADSP/MPSS, Wi‑Fi с
  `vdd-3.3-ch1-supply` и `qcom,calibration-variant="Xiaomi_raphael"`,
  UART13/BT с LAA `local-bd-address`, GMU/GPU, I2C1/sound; `&rmtfs_mem`
  сохраняет base compatible; CDSP/SLPI/i2c9/flash disabled) и
  `kernel/patches/0008-bluetooth-btqca-fix-wcn3998-rom-version.patch`
  (бэкпорт upstream `99b2c531…`: `rom_ver` WCN3998 → `crbtfw21.tlv`;
  `btqca.ko` пересобран, 41192 Б, `4db305b3…`; `Image-goodix4`
  `5c0cbcb5…` не менялся). DTB stage10–13: `447c52cf…`, `8a706c48…`,
  `6a4333ee…`, `0ef87aa1…`; `boot.img` stage10–13: `cef5a75a…`,
  `6ed0ae48…`, `406b8073…`, `cdc8e4d2…`.
- Этап 10: firmware из стокового V12.5.6.0.RFKCNXM (локально, вне Git):
  GPU `a640_gmu.bin`/`a640_zap.*`, ADSP `adsp.mbn`+`b00..b13`, MPSS
  `modem.mbn`+`b00..b31` (без BSS `b16`/`b21`), `wlanmdsp.mbn`
  (`be4a444f…`), BT `crbtfw21.tlv` (`46a09f53…`) + `qca/raphael/
  crnv21.bin` (`148255b1…`); `board-2.bin` linux-firmware `c49d2f18…`
  с вариантом `Xiaomi_raphael` (blob == стоковый `BD_F11GL.BIN`
  `88b7167f…`), `board-2.bin.xz` → `.xz.bak`. Userspace: ALT p11
  `rmtfs` 1.2, `pd-mapper` 1.1, `tqftpserv` 1.1.1, `libqrtr1` 1.2;
  `tqftpserv` v1.2 (`b6bb92d4…`, `f360cffa…`) с `/readonly`;
  `pd-mapper.service` отключён (`qcom_pd_mapper` в ядре); UCM2-профиль
  `Xiaomi Mi 9T Pro` (`2c7f1608…`, `1e24791a…`); GPU drop-in
  `WLR_RENDERER=gles2 GSK_RENDERER=gl` (pixman-бэкап), `phoc.ini`
  `scale = 3`.
- Этап 10: результаты P1 — Wi‑Fi `pass` (stage13: `wlan0` UP,
  connected, канал 36, `WLAN.HL.3.0.c2-00350`; до фикса WLFW-краш
  `WCSS_WLAN1_GDSCR.PWR_ON` на generic BDF — `stage12/cycle`),
  Bluetooth `pass` (HCI 5.1, `crbtfw21.tlv`+`crnv21.bin`, `QCA setup on
  UART is completed`, скан 12 устройств), GPU `pass` (GLES2, OpenGL ES
  3.2 Mesa 25.2.8, `freedreno`/`FD640`, GMU v2.0.261), battery status
  `pass` (96–97 %, `Charging`); звук `partial` (card0/TFA9874,
  speaker-test rc=0, тон слышал пользователь; баг
  `tfa987x_setup_dcdc()`, mbhc, mux ×12; stage13 — no soundcards/ SLIM
  QMI `-110`/sound deferred); яркость `partial` (`brightness` write и
  `actual_brightness` → `EINVAL`, `Failed to set gamma DSI-1`); кнопки
  `partial` (`KEY_POWER`, `KEY_VOLUMEDOWN` 4 нажатия; `KEY_VOLUMEUP` 0
  событий при IRQ 4). Аномалии: restart phosh → цикл gnome-session
  (однажды MIUI); WCSS-краш → зависание до жёсткого сброса; live
  `unbind`/`bind` slim-ngd → kworker Oops `qcom_slim_ngd_ssr_pdr_notify`
  (`tainted=640`); `invalid property: 67`; P2/P3 —
  `untested`/`deferred`. P0 не деградировал (stage13: failed units 0,
  thermal max 39.6 °C, `Charging`).

### Changed

- ROADMAP переработан: этапы переупорядочены, добавлены зависимости,
  артефакты и измеримые критерии выхода.
- Этап baseline Nura/pmOS стал справочным, а не обязательным gate.
- Этап сборки разделён на кросс-компиляцию ядра и сборку userspace на aarch64.
- Метод первой загрузки и восстановления описан как проверяемый gate.
- Этап UI перенесён после P0 bring-up.
- Добавлены сквозные требования к источникам, CI, лицензиям и приватности.
- Этап 8: закрыт цикл возврата после P0 RAM-загрузки test1 — обычный
  `reboot` из ALT через serial-консоль вернул устройство сразу в
  OrangeFox (~57 с, без fastboot), все четыре SHA256 совпали;
  наблюдение зафиксировано в `docs/recovery.md` и
  `docs/reports/stage-8.md`.
- Этап 8: в `docs/sources.md` добавлены provenance стокового
  `goodix_gt9886_cfg_f11.bin` и factory `base-0.dtb`, сравнение
  публичных альтернатив cfg (не использованы), а также upstream SMB5
  v2–v4 (S35, не в mainline на 2026-12-23) и локальный патч `0004` (S36).
- По итогам независимого ревью: добавлен gate контрольного восстановления,
  уточнены критерии P0/UI, единая шкала статусов, ограничения QEMU,
  SHA256 закреплённых файлов, проверка line-якорей и pin Actions по commit.

### Fixed

- Валидатор принимает BLAKE2b-512, сверяет списки RPM по SHA256. Добавлены
  тесты проверки среза и безопасной замены скачанного образа. Подготовка
  стенда включает `kpartx` и HTTPS.
- Этап 8: `kernel/raphael-p0.dts` — `monitored-battery`/`power-supplies`
  для `pm8150b_charger`/`pm8150b_fg` (оба PSY появились, ошибки probe
  исчезли), `pm8150b_vbus`/`pm8150b_typec` с `connector` sink/device
  (Type-C/PD видит 5 В) и `&tp_active` с pins 122/54/98/100 (mux
  Goodix; DTB `798f59e3…`). Root cause зарядки установлен: патчи `0003`
  (upstream SMB5 v4) и `0004` (`0x365` и сброс bit7); на test7 зарядка
  пошла, длительное окно с хабом подтвердило рост capacity 53→55 и ток до
  652 мА — статус `pass`. Goodix получил локальные `0005`–`0007`, но
  холодный отказ IC/doze не вылечен (touch — `partial`).

- Удалено допущение, что для raphael доступна актуальная штатная конфигурация
  postmarketOS.
- Удалено допущение, что базовое ядро — mainline.

### Stage status

- 2026-12-23. Этап 10 **в работе (`partial`)**: P1 частично, P2/P3 не
  начаты. Wi‑Fi, Bluetooth, GPU/Freedreno, battery status — `pass` с
  логами; звук, яркость, кнопки — `partial`; P2 (modem/SIM/SMS/LTE/
  voice/GPS/suspend) и P3 (камеры/popup/fingerprint/NFC/сенсоры) —
  `untested`/`deferred`. P0 не деградировал. Исправлены: Wi‑Fi (BDF
  `Xiaomi_raphael` + calibration-variant + ch1), BT (btqca 0008 +
  `crnv21.bin` + LAA bdaddr), GPU (`a640_gmu`/zap + gles2). Открыты:
  звук (UCM2 не проверен; SLIM QMI `-110`; баг `tfa987x_setup_dcdc()`),
  яркость (`EINVAL`/gamma), `KEY_VOLUMEUP` (0 событий), аномалия Oops
  при live rebind slim-ngd. Отчёт — `docs/reports/stage-10.md`.

- 2026-12-23. Этап 9 **закрыт с оговорками** (фиксация — после
  подтверждения пользователем); следующий — этап 10 (P1–P3). Phosh 3/3
  холодных старта (+ boot2), touch 4 угла/жесты, клавиатура Stevia,
  ориентация кнопкой, P0 не деградировал, скриншоты/логи и visual-review
  APPROVE; яркость — `partial` (артефакты, `Failed to set gamma for
  DSI-1`). Открыты: cmdline `root=LABEL=ALT-RAPHAEL` не дошёл до
  `/proc/cmdline` (root найден fallback, `/dev/sda31`); аномалия boot1 —
  самовыход в fastboot ~12 мин без panic/watchdog; `reboot` из RAM-ALT
  загрузил MIUI (OrangeFox сверен вручную, 4/4 SHA). Запись только
  sda31; SHA256 p2 совпал. GPU/Freedreno `untested`/`deferred` (pixman),
  Wi-Fi/звук/батарея и P2/P3 `untested`. Отчёт —
  `docs/reports/stage-9.md`.

- 2026-12-23. Этап 8 **закрыт по критериям выхода** (фиксация — после
  подтверждения пользователем); следующий — этап 9 (UI). Холодная
  нестабильность Goodix решена штатным firmware update
  (`CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y`, стоковый fw `aa0964…` VID
  `03 04 02 27`, retry=1 в `0007`, DTS `&tp_active` откачен). test12
  cold A/B/C: SSH 3/3, `input3` 3/3, возвраты 4/4 SHA; `touch-warm` —
  физическое касание (6813 событий `event3`, 4 слота). Все P0 — `pass`:
  загрузка (RAM), UFS (чтение), экран (P0; яркость — P1/`untested`), touch,
  USB, SSH, зарядка (хаб, capacity 53→55, ток до 652 мА), thermal
  (smoke 30.3 мин на test7 без trip/panic/watchdog; оговорка — smoke до
  Goodix fw-update). Этап 8 закрыт; отчёт — `docs/reports/stage-8.md`.

- 2026-12-23. Этап 8 — почти закрыт по P0, блокер: нестабильный touch на
  холодном старте. Загрузка (RAM), UFS/чтение, USB, SSH, зарядка (хаб,
  capacity 53→55, ток до 652 мА) и thermal control (smoke 30.3 мин: CPU
  85.7 °C < passive 90, GPU 58.8, cluster 77.6, PMIC 61.85, без
  trip/panic/oops/watchdog, возврат 23 с и 4/4 SHA) — `pass`. Экран —
  `partial` (DSI/fb0/backlight и визуальная консоль есть; яркость не
  проверялась; `fb0` warn косметический). Touch — `partial`: физическое
  касание подтверждено на test7 warm (2168 событий `event3`), но холодный
  старт нестабилен (test7 cycle1 ok, cycle2/3 fail; после Goodix
  `0005`–`0007` и DTS `tp_active`: test10 A ok, test8 A/test9 A/test10
  B/test11 A fail — IC не отвечает/doze, `gpio122` low; причина не
  установлена). Холодные старты: SSH 3/3 на test7 и 5/5 на test8–11,
  во всех возврат 4/4 SHA. Этап не закрыт; отчёт —
  `docs/reports/stage-8.md`.

- 2026-12-23. Этап 8 — в работе: P0-диагностика на raphael
  (`layout_variant=p0`, циклы test1–test7 и test5b, загрузка в ОЗУ).
  Загрузка, чтение UFS, USB и SSH подтверждены логами; экран `partial`;
  touchscreen `partial` (test3–test7: драйвер, `input3`/`event3`, IRQ;
  физическое касание не проверялось); зарядка `partial` (root cause
  установлен, на test7 `ONLINE=1`, `Charging`, ток +153 мА; `CAPACITY=65`
  не выросла за 30 с — нужно длительное подтверждение); thermal `partial`.
  Запись в разделы не выполнялась; возвраты в OrangeFox после test1–test7
  сверены по 4 SHA256 (test1 ~57 с, test2 24 с, test5b 24 с, test7 23 с;
  в test5 — аномальный самопроизвольный возврат без `reboot`). Этап не
  закрыт. Отчёт — `docs/reports/stage-8.md`.

- 2026-12-22. Этап 7 закрыт: ALT Mobile 11.0 впервые загружен на raphael
  (slim-вариант RAM-образа из этапа 6, 49.1 МБ initramfs). Systemd вышел
  в multi-user, работают USB-консоль и SSH по link-local. После возврата
  в OrangeFox совпали SHA256 boot, dtbo, vbmeta, recovery. Канонический
  `boot.img` этапа 6 не запускался: его полный RAM-образ не помещается в
  найденную область памяти.

- 2026-12-22. Этап 6 закрыт для сборки: структура и поля `boot.img`
  совпали с manifest, QEMU-проверки (включая shim и USB ACM+ECM на
  dummy_hcd) прошли. На телефоне не запускалось.

- 2026-12-22. Этап 5 — `partial`: rootfs из 260 пакетов и 143 модулей
  дошёл до multi-user и login в QEMU/HVF, ELF/зависимости/пароли
  проверены. Нужен нативный Linux aarch64.

- 2026-12-22. Этап 4 закрыт для сборки: downstream 6.16.9 собран в полном
  и RAM-вариантах, DTB проверен, модули соответствуют ядру, две чистые
  сборки совпали. На устройстве не проверялось.

- 2026-12-22. На этапе 3 прошли проверка загрузки из RAM по пути A и
  контрольный возврат в OrangeFox с полной сверкой четырёх разделов.
  Добавлены диагностика без записи, тесты, ADR-0005 и отчёт.

- 2026-12-22. Закрыт справочный этап 2. Проверены 25 файлов и четыре
  контрольные суммы из рецептов. Разобраны DTB, риски записи в Goodix,
  конфликт USB-функций и ограничения сведений о зарядке.
- 2026-12-22: этап 0 закрыт; этап 1 — `partial`: сборка и приглашение входа
  подтверждены в QEMU/HVF (Linux aarch64-гость), нужен повтор на нативном
  Linux aarch64 по ADR-0002.
