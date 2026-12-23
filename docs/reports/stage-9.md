# Отчёт по этапу 9 — графический интерфейс ALT Mobile (Phosh)

Дата проверки — 2026-12-23. Этап 9 **закрыт 2026-12-23 по критериям
выхода с оговорками**: яркость — `partial` (работает с артефактами),
открыты расхождение cmdline `root=LABEL=ALT-RAPHAEL` и две аномалии
самопроизвольного выхода из загруженной системы. Фиксация статуса — после
подтверждения пользователем; следующий этап — 10 (P1–P3). Данные взяты из
логов в `artifacts/stage9/` (вне Git).

## 1. Что сделано

### Подготовка rootfs (in-place)

- Основа — официальный образ этапа 1
  `artifacts/stage1/built/alt-mobile-phosh-def-20261222-aarch64.img`
  (9.26 GiB raw; MBR p1 EFI + p2 ext4 9.0 GiB; 1716 пакетов; Phosh 0.49,
  Phoc 0.49, Phrog, greetd, Stevia, PipeWire, Mesa, NetworkManager, sshd;
  root без пароля, UID 1000 отсутствовал). Адаптация выполнена in-place
  через `hdiutil`/`debugfs`; эталон `.img.xz` (1.855 ГБ) не изменялся.
  SHA256 raw до: `226506249234709b057110ce8bca4b6016d2e9df1e665b4d8031b2f64b96a5cf`,
  после: `775848c1b205c4a37ce4cc22a3217035bc1e4edb9f486402ac23e96be2c84481`.
- Изменения (`artifacts/stage9/rootfs-changes.txt`):
  - `tune2fs -L ALT-RAPHAEL`; `/etc/fstab`: root по `LABEL=ALT-RAPHAEL`,
    строка `/boot/efi` удалена.
  - Пользователь `raphael` UID/GID 1000 (группы `audio`, `users`, `input`,
    `video`, `render`, `netadmin`), `/home/raphael`; `/etc/hostname` —
    `raphael`, `/etc/hosts`; `/etc/machine-id` пустой (0 байт).
  - SSH: публичный ключ `artifacts/stage7/id_stage7.pub` в
    `/root/.ssh/authorized_keys` (0600), `sshd.service` enabled; host keys
    не переносились (создаются при старте).
  - `ttyGS0`: `/etc/securetty` + drop-in autologin, `serial-getty@ttyGS0`
    enabled.
  - NetworkManager drop-in
    `/etc/NetworkManager/conf.d/99-altraphael-usb0.conf` (`usb0`
    unmanaged).
  - Прошивки Goodix: `goodix_gt9886_cfg_f11.bin` (`fb5747…`, 1730 Б) и
    `goodix_gt9886_fw_f11.bin` (`aa0964…`, 88320 Б, VID `03 04 02 27`) в
    `/usr/lib/firmware`.
  - Модули `6.16.9-alt-raphael` из `artifacts/stage4/full-modules.tar.zst`
    в `/usr/lib/modules/6.16.9-alt-raphael` (старые `6.12` оставлены).
  - Software rendering: drop-in
    `/etc/systemd/system/phosh.service.d/10-software.conf`
    (`WLR_RENDERER=pixman`, `GSK_RENDERER=cairo`,
    `LIBGL_ALWAYS_SOFTWARE=1`); phoc пишет `Creating pixman renderer`.
  - Автозапуск:
    `/etc/systemd/system/display-manager.service -> /usr/lib/systemd/system/phosh.service`
    (было `phrog.service`); `phosh.service`: `User=1000`, `PAMName=login`,
    `TTYPath=/dev/tty1`; `greetd` `initial_session` не использовался.
    Откат — вернуть ссылку на `phrog.service`.
- `e2fsck -fn` — чисто (`artifacts/stage9/e2fsck.txt`). В процессе правки
  была ошибка mode у новых каталогов; исправлена, финальный fsck чист.

### Initramfs и boot.img

- Собран `artifacts/stage9/rootsearch-cfg-fw.cpio.zst` (835906 Б, SHA256
  `ce8fe3783960031cd9694af6ab6b5f96788deef823e4bfc4e0ec43f5726efadb`):
  root-search busybox initramfs этапа 6 + Goodix cfg/fw в
  `/usr/lib/firmware`. Перепаковка скриптом
  `scripts/stage9/build_rootsearch.sh` воспроизводима по составу (файлы и
  права), но не байт-в-байт: `dev/console` и `dev/null` создаются с текущим
  временем, и их mtime запекается в newc, поэтому повторный запуск при том же
  составе даёт другой SHA256. Зафиксированный SHA `ce8fe378…` соответствует
  именно тому прогону; для байтового детерминизма нужен фикс mtime (не
  делался).
- В `scripts/stage8/build_p0.py` добавлен опциональный
  `--cmdline-append`; без него поведение прежнее (cmdline без `root=`).
  С параметром cmdline содержит `root=LABEL=ALT-RAPHAEL`, это же в
  `manifest.json`.
- Собран `artifacts/stage9/boot.img` (`layout_variant=p0`, 35241984 Б,
  SHA256 `ea2ab4c30fcc2fed9ee2f1b1c86d7d7c78c31fedd22a8e5dbbffde672ec4ad99`):
  ядро `Image-goodix4` (`5c0cbcb5…`), DTB `915e0824…`, initramfs
  `ce8fe378…`, shim `d888146e…`.
- QEMU-проверка root-search `init` с virtio-ext4 меткой `ALT-RAPHAEL` и
  `root=LABEL=ALT-RAPHAEL`: root найден, `switch_root` — `ROOTFS_OK`
  (`artifacts/stage9/qemu-rootsearch.log`). `Image-goodix4` в QEMU не
  загружался: в full-конфиге нет `ARCH_VIRT`/PL011/virtio-blk для
  `qemu virt`.

### Запись sda31 (только sda31, с явного согласия пользователя)

- Загрузка RAM-образа `artifacts/stage8/test12/boot.img` (`ce4f284c…`),
  SSH по IPv6 link-local. Записана только `p2` raw-образа в `/dev/sda31`:
  `dd if=raw bs=1M skip=257 count=9229 | zstd -3 | ssh 'zstd -d | dd of=/dev/sda31 bs=4M conv=fsync'`.
  `DD_RC=0`, 9677307904 Б, 168 с, 57.5 МБ/с. Локальный SHA256 p2
  `2a24dcb69a18c2f2c434fb3c88a5e0ea20120cdd7f0ad7c4d1a927caa9e8b2a3`
  совпал с SHA256 на устройстве (`dd if=/dev/sda31 | sha256sum`).
  `blkid /dev/sda31`: `LABEL="ALT-RAPHAEL"`,
  `UUID="35d4b969-1db1-4cdc-9e2f-242a104f88a9"`, `TYPE="ext4"`,
  `PARTLABEL="userdata"` (`artifacts/stage9/cycle/02-after-write.txt:96,104`).
  В раннем описании фигурировал неверный `skip=65800 bs=4096` (+32 КиБ);
  фактически использован `skip=257 bs=1M` (269484032 Б).
- После записи `reboot` из RAM-ALT (test12) загрузил MIUI (Android), а не
  OrangeFox; разделы 4 не менялись. Пользователь вручную вошёл в
  OrangeFox: `shasum -c SHA256SUMS` — 4/4 OK, `device-info verify` —
  rc=0 (`artifacts/stage9/cycle/recovery-after-write.json`,
  `recovery-after-write-sha.txt`). Механизм «reboot → recovery»
  нестабилен.

### Phosh: первый цикл, UI-тесты, сессии B и C

- **Первый запуск (cycle)**: `fastboot boot artifacts/stage9/boot.img`
  (`artifacts/stage9/cycle/fastboot-stage9.log`). `boot_id`
  `62e4755d-d29a-48dc-8ea8-916025c4dfbd`; root `/dev/sda31` ext4 rw;
  `systemd` `running`, 0 failed; `phosh.service` active (phoc PID 804,
  gnome-session, phosh, Xwayland; `artifacts/stage9/cycle/01-boot.txt`).
  DRM: `card0-DSI-1` connected, 1080x2340@60, `renderD128`, `fb0`
  `msmdrmfb`, pixman (`05-graph.txt:1-20`); backlight 1024/2047;
  `input3`/`event3` `goodix_ts`; зарядка `online=1`, `Charging`, 85%;
  thermal max 42.3 °C; SSH работает. `grim` снял lock screen 1080x2340,
  459592 Б (`cycle/shot.png`, `screenshot-attempt.txt`).
  Нефатальные ошибки: goodix cfg `-2` в раннем probe, `msm_dpu ... no
  GPU device was found`, `phosh: Unable to toggle OSK ... sm.puri.OSK0`,
  `NetworkManager ... session-monitor ... -2`, `phosh: Failed to set
  gamma for DSI-1`, `qcom-smbx-charger ... invalid property: 67`.
- **Временный пароль**: shadow `raphael` был заблокирован (`*`), Phosh
  просил пароль. Временный локальный пароль задан через
  `chpasswd`/tcb (`/etc/tcb/raphael/shadow`, yescrypt), `faillock
  --reset`; пользователь вошёл. Значение пароля в отчёте и артефактах не
  записывалось.
- **UI-тесты (пользователь + логи)**:
  - разблокировка свайпом и паролем — вход выполнен; приложения
    открывались;
  - яркость меняется (пользователь), но с артефактами; в логах
    `Failed to set gamma for DSI-1` (и `sd-bright ... Failed to write
    brightness to device: Invalid argument` после короткого нажатия
    Power в сессиях B/C);
  - ориентация кнопкой работает (подтверждение пользователя);
  - клавиатура: `osk-wayland` (Stevia) запущена в scope
    `app-gnome-sm.puri.OSK0-1059.scope`, печатает (подтверждение
    пользователя);
  - touch-захваты: `ui-tests` — 120 с, 2806 событий, `BTN_TOUCH` 62
    down / 62 up, квадранты TL 12 / TR 31 / BL 9 / BR 84, множество
    свайпов, включая полные вертикальные (`ui-tests/ui-touch-summary.txt`);
    `ui-tests2` — 3 касания / 1 свайп (`ui-tests2/ui2-touch-summary.txt`);
    `ui-tests3` — 31.9 с, 34 касания, строгие углы TL 6 / TR 7 / BL 5 /
    BR 6, 4 свайпа, X 16..1063, Y 26..2322
    (`ui-tests3/ui3-touch-summary.txt`).
- **Визуальное ревью скриншотов (`visual-reviewer`) — APPROVE**: Phosh
  отрисован — локскрин (часы/дата/батарея), PIN-пад, app drawer, окна
  Anti-Spam, Foliate, Calls, Настройки → Питание (84%, «Разрядится через
  8ч49м»), overview многозадачности; дефектов композитора/артефактов
  нет. Minor UX: обрезка длинных подписей, контраст на светлых обоях,
  Anti-Spam на английском, перекрытие в миниатюре.
- **Сессия B (холодная)**: `boot_id`
  `99c3c6d3-4bdc-4c9e-9afa-ddb132e2a665`; root `/dev/sda31`; `running`;
  `phosh` active (phoc 604; session 1 `raphael` `seat0` `tty1`
  `Desktop=phosh`, `Type=wayland`); DSI 1080x2340@60 pixman
  (`WLR_BACKENDS=drm,libinput`); backlight 1034; `input3`/`event3`,
  FW version equal; SSH; `Charging` 84%; thermal max 39.2–39.6 °C
  (`max_thermal=39200`, zone9 39600); panic нет; `shot-lock.png` 469543 Б.
- **Сессия C (холодная)**: boot1 `boot_id`
  `771a8c47-935b-4814-8983-3003f57f0144`: root `/dev/sda31`, `running`,
  0 failed, `phosh` active (phoc 603), DSI connected 1080x2340 (на момент
  съёма DPMS off по idle — `enabled=disabled`, экран погашен), goodix
  `input3`/`event3`, SSH, `Charging` 81%, thermal max 35.3 °C, panic нет.
  **Аномалия:** boot1 самопроизвольно ушёл в fastboot примерно через
  12 мин (uptime ~12:04, последняя запись journal 12:18:19 device RTC;
  panic/oops/watchdog/thermal/pstore нет; причина не установлена).
  Повторный `fastboot boot` → boot2 `boot_id`
  `dbf5c510-d940-4efe-8e08-c318fa568b17`: жив 12+ мин, `running`,
  0 failed, `phosh` active, root `/dev/sda31`, батарея 83% `Charging`,
  thermal 36.1 °C, panic 0, DSI enabled после пробуждения; `shot-lock.png`
  2017666 Б, 1080x2340 (локскрин 12:10, 83%).
- **P0 не деградировал**: во всех сессиях SSH/`usb0`, goodix
  `input3`/`event3`, зарядка `Charging`, thermal 35.3–42.3 °C (ниже
  порогов), panic/oops нет.

## 2. Какие исходники изучены

- Официальный образ ALT Mobile 11.0/aarch64 и его сборка этапа 1:
  `alt-mobile-phosh-def-11.0-aarch64.img.xz` (S16 в
  [sources.md](../sources.md)), `mkimage-profiles` (S15), манифест
  `configs/stage1.json`, `docs/build-environment.md`. Версии пакетов —
  из образа этапа 1 (Phosh 0.49/Phoc 0.49, 1716 пакетов).
- Закреплённое ядро и модули этапа 4 (`6.16.9-alt-raphael`,
  [kernel.md](../kernel.md)); root-search initramfs и `init` этапа 6
  ([boot-image.md](../boot-image.md)); образ/прошивки Goodix этапа 8
  ([stage-8.md](stage-8.md), S41/S44/S32 в [sources.md](../sources.md)).
- OrangeFox recovery как источник для этапа 9 не использовался; он
  применялся только для проверки возврата после записи sda31.

## 3. Какие файлы созданы или изменены

- Создано: `docs/reports/stage-9.md` (этот отчёт).
- Изменено: `docs/hardware-support.md`, `docs/sources.md`,
  `docs/rootfs.md`, `docs/boot-image.md`, `docs/kernel.md` (кратко),
  `CHANGELOG.md`, `ROADMAP.md`.
- Вне отчёта (подготовлено к этапу 9): `scripts/stage8/build_p0.py`
  (опциональный `--cmdline-append`), новый
  `scripts/stage9/build_rootsearch.sh`.
- Артефакты (вне Git): `artifacts/stage9/` — адаптированный rootfs
  (эталон `artifacts/stage1/built/alt-mobile-phosh-def-20261222-aarch64.img`),
  `rootsearch-cfg-fw.cpio.zst`, `boot.img`, `manifest.json`,
  `SHA256SUMS`, `rootfs-changes/`, `cycle/`, `sessions/B/`,
  `sessions/C/`, `ui-tests/`, `ui-tests2/`, `ui-tests3/`, логи `build.log`,
  `log.txt`, `log-debugfs*.txt`, `e2fsck.txt`, `dumpe2fs.txt`,
  `qemu-rootsearch.log`.

## 4. Какие команды выполнены

- Адаптация rootfs: attach образа `hdiutil`, правки `debugfs -w` и
  `tune2fs -L ALT-RAPHAEL` (через `/dev/disk9s2`; запись через
  `/dev/rdisk9s2` у superblock/offset 1024 давала `EINVAL`), проверка
  `e2fsck -fn`, `dumpe2fs`; `hdiutil detach`. Детали — в
  `artifacts/stage9/log-debugfs*.txt`, `rootfs-changes.txt`.
- Сборка initramfs: `scripts/stage9/build_rootsearch.sh` (zstd/cpio +
  `scripts/stage6/fix_cpio_devices.py`) → `rootsearch-cfg-fw.cpio.zst`.
- Сборка загрузочного образа:
  `python3 scripts/stage8/build_p0.py ... --cmdline-append
  "root=LABEL=ALT-RAPHAEL"`; проверка roundtrip и `build_p0.py` без
  флага (прежний cmdline) — `artifacts/stage9/log.txt`.
- QEMU: `qemu-system-aarch64 -machine virt -accel hvf -cpu host -m 1024
  -kernel <qemu-Image> -initrd rootsearch-cfg-fw.cpio.zst -append
  "console=ttyAMA0 rdinit=/init root=LABEL=ALT-RAPHAEL panic=0" -drive
  if=virtio,format=raw,file=fake.ext4` (32 MiB, `mke2fs -L ALT-RAPHAEL`);
  получен `ROOTFS_OK` (`artifacts/stage9/qemu-rootsearch.log`).
- Загрузка и запись: `fastboot boot artifacts/stage9/boot.img`;
  RAM-загрузка `artifacts/stage8/test12/boot.img`; SSH по IPv6
  link-local; запись только `/dev/sda31` конвейером `dd | zstd -3 | ssh
  'zstd -d | dd of=/dev/sda31 bs=4M conv=fsync'`; сверка SHA256 p2
  локально и на устройстве; `blkid /dev/sda31`;
  `dd if=/dev/sda31 | sha256sum`.
- Возврат/проверка recovery: `reboot` из RAM-ALT (загрузился MIUI),
  ручной вход в OrangeFox, `shasum -a 256 -c SHA256SUMS`,
  `scripts/device-info.sh adb --verify-backup ...` — rc=0.
- Phosh/UI: `fastboot boot` (3 холодных цикла + повтор после аномалии);
  SSH-съём `systemctl`, `loginctl`, `dmesg`, `journalctl`, `/sys/class/drm`,
  `/sys/class/backlight`, `/dev/input`, `evtest`-данные через
  `cat /dev/input/event3` (декодирование `evdev`-бинарных логов
  встроенным парсером — `ui*-touch-summary.txt`); `grim` для скриншотов;
  `wlr-randr --output DSI-1 --on` для пробуждения экрана перед съёмом в
  boot2; `chpasswd` + `faillock --reset` для временного входа.

## 5. Какие тесты пройдены и их результат

| Проверка | Результат | Основание |
|---|---|---|
| Rootfs этапа 1 адаптирован, метка `ALT-RAPHAEL` | `pass` | `artifacts/stage9/rootfs-changes.txt`, `e2fsck.txt`, `dumpe2fs.txt`; модули сверены `diff -r`, firmware SHA совпали |
| Загрузочный образ этапа 9 (layout p0) | `pass` (сборка и roundtrip) | `manifest.json`, `SHA256SUMS`, `log.txt`; `boot.img` `ea2ab4c3…`, 35241984 Б |
| QEMU root-search init + `root=LABEL` | `pass` (`ROOTFS_OK`) | `qemu-rootsearch.log`; `Image-goodix4` в QEMU не грузился (нет `ARCH_VIRT`) |
| Запись sda31 и сверка SHA256 | `pass` | `cycle/write-time.txt`, `write-out.log`, `p2-local.sha256`, `p2-device.sha256`; `DD_RC=0`, 9677307904 Б, 57.5 МБ/с, 168 с; SHA `2a24dcb6…` совпал |
| Возврат в OrangeFox после записи | `pass` (вручную) | `cycle/recovery-after-write.json`, `recovery-after-write-sha.txt`; 4/4 SHA, verify rc=0; `reboot` ушёл в MIUI — аномалия |
| Phosh-сессия, холодные старты | **3/3** (+ boot2) | `62e4755d…` (`cycle/`), `99c3c6d3…` (`sessions/B/`), `771a8c47…` (`sessions/C/`); `dbf5c510…` — повтор после аномалии |
| DRM/KMS, разрешение, software rendering | `pass` (pixman) | DSI-1 connected 1080x2340@60, `renderD128`, `fb0 msmdrmfb`, `Creating pixman renderer`; `cycle/05-graph.txt`, `sessions/B/05-graph.txt` |
| Touch: 4 угла и основные жесты | `pass` | `ui-tests` 62 down/up, TL12/TR31/BL9/BR84, свайпы; `ui-tests2` 3 касания/1 свайп; `ui-tests3` 34 касания, strict TL6/TR7/BL5/BR6, 4 свайпа, X 16..1063 Y 26..2322 |
| Экранная клавиатура (Stevia) | `pass` | `osk-wayland` в scope `app-gnome-sm.puri.OSK0-1059.scope`, печать подтверждена пользователем; `ui-tests/device-kb.txt`; стартовая ошибка D-Bus toggle — нефатальна |
| Яркость | `partial` | меняется (пользователь), но с артефактами; `Failed to set gamma for DSI-1` (`cycle/13-final-state.txt:114`, `sessions/B/03-journal.txt:1395`, `sessions/C/03-journal.txt:1410`); `sd-bright ... Invalid argument` (B/C) |
| Ориентация кнопкой | `pass` (подтверждение пользователя) | UI-тест владельца; лог-файла с отдельным событием нет |
| P0 не деградировал | `pass` | во всех сессиях SSH/`usb0`, `input3`/`event3`, `Charging` (85/84/81/83%), thermal 35.3–42.3 °C ниже порогов, panic/oops нет |
| Скриншоты и визуальное ревью | `pass` (APPROVE) | `cycle/shot.png` 459592 Б; `sessions/B/shot-lock.png` 469543 Б; `sessions/C/shot-lock.png` 2017666 Б; `ui-tests*/shot*.png`; заключение visual-reviewer — без дефектов композитора, minor UX |
| GPU-ускорение (Freedreno) | `untested` / `deferred` (P1) | pixman software rendering, `msm_dpu ... no GPU device was found`, GPU не включён в DTB |

## 6. Какие проблемы обнаружены

1. **cmdline `root=LABEL=ALT-RAPHAEL` не дошёл до загруженной системы.**
   В `manifest.json` и при сборке cmdline содержит
   `root=LABEL=ALT-RAPHAEL`, но в `/proc/cmdline` и в
   `altraphael-init: cmdline:` загруженного stage9 его нет
   (`cycle/02-dmesg.txt:606`, `cycle/01-boot.txt`, `cycle/11-mounts.txt`).
   При этом root `/dev/sda31` смонтирован: initramfs fallback перебрал
   `/sys/class/block` и нашёл `sda31`
   (`cycle/02-dmesg.txt:614,650`). Вероятная причина — shim/ABL выбрал
   `bootargs` из chosen DTB; требуется проверка. На работу не влияет, но
   это открытый дефект.
2. **Яркость работает с артефактами** (`Failed to set gamma for DSI-1`,
   `sd-bright ... Failed to write brightness to device: Invalid argument`).
   Статус — `partial`, P1.
3. **Аномалия stage9 boot1:** сессия `771a8c47…` самопроизвольно ушла в
   fastboot через ~12 мин; panic/oops/watchdog/thermal/pstore нет, причина
   не установлена. Повторный boot2 `dbf5c510…` прожил 12+ мин без
   повтора. Похожая аномалия была на этапе 8 (test5 — самопроизвольный
   возврат в OrangeFox без `reboot`). Обе зафиксированы как открытые.
4. **Goodix cfg `-2` в раннем probe** (до монтирования rootfs): драйвер
   всё равно дошёл до `IC ready`, `FW version is equal`, создан
   `input3`/`event3`. Нефатально, но требует отдельного пояснения.
5. **GPU отсутствует в DTB / `msm_dpu: no GPU device was found`**;
   рендер software (pixman). GPU-ускорение — P1, не проверялось; в логах
   phoc также встречаются `libinput ... event processing lagging behind`
   (следствие software rendering).
6. **`phosh: Unable to toggle OSK ... sm.puri.OSK0`** на старте (до
   запуска scope); сама клавиатура Stevia работает и печатает.
7. **`NetworkManager ... session-monitor: failed to create
   systemd-logind monitor: -2`** — нефатально, SSH/сеть работают.
8. **`qcom-smbx-charger ... invalid property: 67`** периодически в
   журнале; зарядка штатная (`Charging`), не блокирует.
9. **Minor UX по визуальному ревью:** обрезка длинных подписей,
   контраст на светлых обоях, Anti-Spam на английском, перекрытие в
   миниатюре.
10. **`reboot` из RAM-ALT (test12) после записи загрузил MIUI, а не
    OrangeFox**; пользователь вручную вошёл в OrangeFox, 4/4 SHA и
    verify rc=0. Механизм «reboot → recovery» нестабилен.

## 7. Какие решения приняты

- **Этап 9 закрыт 2026-12-23 по критериям выхода с оговорками:**
  Phosh 3/3 (плюс boot2), touch в 4 углах и жестах, клавиатура Stevia,
  ориентация, P0 без деградации, скриншоты/логи и визуальный PASS;
  оговорки — яркость `partial`, открытая аномалия boot1/test5 и
  расхождение cmdline `root=` (fallback работает). Новых ADR не
  требуется; статус фиксируется после подтверждения пользователем.
- **Rootfs на UFS:** использован адаптированный in-place официальный
  образ этапа 1 (метка `ALT-RAPHAEL`, p2 → `/dev/sda31`); ядро и модули —
  этапа 4, Goodix cfg/fw — этапа 8. Старые модули `6.12` оставлены.
- **Автозапуск Phosh:** прямая ссылка `display-manager.service` на
  `phosh.service` (`User=1000`, PAM login, tty1), без greetd
  `initial_session`; откат — `phrog.service`.
- **Software rendering принят для приёмки UI** (P1 GPU — отдельно):
  drop-in `WLR_RENDERER=pixman`, `GSK_RENDERER=cairo`,
  `LIBGL_ALWAYS_SOFTWARE=1`.
- **Запись только sda31** выполнена с явного согласия пользователя,
  после проверки SHA256 и возврата в OrangeFox; остальные разделы не
  менялись. Для сборки добавлен опциональный `--cmdline-append` (старое
  поведение сохранено).
- **Временный пароль** задан через `chpasswd`/tcb (yescrypt), `faillock
  --reset`; значение не записывается; владельцу — сменить.
- **Статусы железа:** P0 остаются `pass`; яркость — частичный P1
  (`partial`); GPU/Freedreno — `untested`/`deferred` (pixman);
  Wi-Fi/звук/батарея и P2/P3 — `untested`; не завышать.

## 8. Что требуется от пользователя

- Подтвердить закрытие этапа 9 (2026-12-23) с указанными оговорками и
  выбрать следующий этап — 10 (P1–P3).
- Сменить временный локальный пароль `raphael` (значение в отчёт не
  входит).
- Принять решение по открытым вопросам: проверить доставку
  `root=LABEL=ALT-RAPHAEL` через shim/ABL (или оставить fallback);
  разобраться с аномалиями самопроизвольного выхода (stage9 boot1 →
  fastboot; test5 → OrangeFox); решить, считать ли яркость `partial`
  достаточной для UI или включить исправление gamma/яркости в P1.
- Для этапа 10: приоритеты P1 (Wi-Fi, Bluetooth, GPU, звук, яркость,
  кнопки, battery status) и явные `deferred`/`untested` для P2/P3.

## 9. Следующий этап и его критерий выхода

Следующий этап — **10. Аппаратная адаптация P1–P3** (зависимость —
этап 8; P0 не подменяется). Задачи по [ROADMAP.md](../../ROADMAP.md):
реализовать и проверить P1, P2, P3 в порядке приоритета; для каждого
компонента зафиксировать статус, драйвер, firmware, зависимости, метод
теста и ограничения. Критерий выхода этапа 10: для заявленного
milestone все заявленные пункты имеют `pass` и лог; остальные — явный
статус `partial`/`fail`/`untested`/`deferred`.

Критерий этапа 9 выполнен 2026-12-23: Phosh-сессия запускается 3/3;
touch корректен во всех четырёх углах и в основных жестах; клавиатура,
яркость и ориентация работают (яркость — с оговоркой `partial`);
P0 не деградировал; приложены скриншоты/логи (визуальное ревью PASS);
фиксация закрытия — после подтверждения пользователем.
