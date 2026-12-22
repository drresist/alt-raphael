# Отчёт по этапу 7 — первая загрузка ALT Mobile на raphael

Дата проверки — 2026-12-22. Критерий выхода выполнен: ALT Mobile 11.0
(Parus) загрузился на raphael, доступен через USB-консоль и SSH; после
возврата в OrangeFox все четыре SHA256 разделов совпали. В разделы
телефона ничего не записывалось. Были отдельные согласования владельца
на каждую временную загрузку и на возврат из fastboot.

## 1. Что сделано

- Перед пробами сверены проверочные копии `boot`, `dtbo`, `vbmeta`,
  `recovery` и живые разделы; батарея 99%, 24.5 °C. После каждого
  возврата в OrangeFox проверка повторялась.
- Подтверждён `fastboot boot` с `raphael`, `unlocked=yes`, размером
  раздела boot 134217728 байт и `max-download-size` 805306368 байт.
- Загружен полный диагностический вариант того же `boot.img` с
  initramfs 87.3 МБ (rootfs этапа 5, временные sshd/ключ/autologin).
  После `Booting OKAY` экран остался чёрным, CDC ACM не появился,
  fastboot продолжал отвечать. По коду shim чёрный экран ставит
  `entry_stub`, то есть shim дошёл до передачи управления. После
  возврата выяснилось, что RAM-образ этого размера не помещается в
  область под `0x85700000`.
- Загружен маленький busybox-initramfs (0.7 МБ). Он дошёл до
  rescue-shell на `/dev/ttyGS0`, `udc=a600000.usb state=configured`,
  `usb0` получил `169.254.42.1/24`. Это отделило проблему размера
  initramfs от вопроса «работают ли shim, ядро и DTB».
- После уменьшения rootfs до 49.1 МБ и исправления входа загружен
  итоговый slim-образ. Systemd дошёл до multi-user; serial-getty
  автоматически дал root-shell на ttyGS0; sshd принял публичный ключ
  по IPv6 link-local через `usb0`.
- После возврата в OrangeFox владельцем снова совпали все четыре
  SHA256 и разметка. Временный образ и бэкапы остались вне Git.

Успешный образ — **испытательный**, а не канонический `boot.img`
этапа 6: в его rootfs удалены локали, документация, mime/file и
неиспользуемые RAM-ядром модули; включены временные sshd, публичный
ключ, `ttyGS0` в `/etc/securetty`, autologin и `usb0` как unmanaged
для NetworkManager. Канонический `boot.img` этапа 6 на устройстве
не запускался.

## 2. Какие исходники изучены

- Ядро `6.16.9-alt-ram`, его DTB, образ rootfs и параметры boot v1 —
  [kernel.md](../kernel.md), [rootfs.md](../rootfs.md),
  [boot-image.md](../boot-image.md), `configs/stage4.json`,
  `configs/stage5.json`, `configs/stage6.json`.
- shim и упаковка — `boot/shim.S`, `boot/bootimg.py`,
  `boot/ramdisk.py`, `scripts/stage6/build_boot.py` (этап 6).
- Фактическая разметка, свойства raphael и процедура возврата —
  [device-info.md](../device-info.md), [recovery.md](../recovery.md),
  отчёт [этапа 3](stage-3.md).
- Поведение `agetty --autologin`/`-o` и PAM `pam_securetty` проверено
  на живом образе и в QEMU; изменений в закреплённые внешние источники
  не вносилось.

## 3. Какие файлы созданы или изменены

Добавлены `configs/stage7.json`, `scripts/validate_stage7.py`,
`tests/test_stage7.py` и этот отчёт. Обновлены `ROADMAP.md`,
`CHANGELOG.md`, `README.md`, `docs/hardware-support.md`,
`docs/research.md`, `docs/boot-image.md`, `scripts/validate_docs.py` и
`Makefile`.

Логи, попытки, временный ключ и образы лежат в `artifacts/stage7/`
вне Git. В этот каталог входят `slim3/boot.img` (60108800 байт,
SHA256 `fb4cff39131fa5bf6f990f6ddbdce171859207043e2f1616c87c9001884e8c82`),
`initramfs-slim3.cpio.zst` (51499937 байт, SHA256
`32e5362de6d894256a52eacc62f0bdcb412bd7ec268f634c118ac531386d1a0d`),
`slim3/manifest.json` (SHA256
`120d21620515b4500b09582f7809383948575e43b288724db5e8a4fe70f83903`),
`dmesg.txt`, `journalctl.txt`, `console-diagnostics.txt`,
`ssh-check.txt`, `fastboot-slim3.log`, `recovery-after-success.json`
и QEMU-лог. Полные хеши — в `configs/stage7.json`.

## 4. Какие команды выполнены

```sh
scripts/device-info.sh adb --verify-backup "$BACKUP"
scripts/device-info.sh fastboot
fastboot -s "$FASTBOOT_SERIAL" boot artifacts/stage7/slim3/boot.img

# после успешной загрузки, USB-консоль /dev/ttyGS0:
uname -a
systemctl is-system-running
systemctl --failed --no-legend
ip -br a
systemctl status sshd --no-pager
dmesg
journalctl -b --no-pager

# SSH по IPv6 link-local на интерфейсе en7:
ssh -6 -o BindInterface=en7 -i "$EPHEMERAL_KEY" \
  root@<link-local>%en7 'uname -a; id'
```

Временный образ собирался из rootfs этапа 5: удалены
`usr/lib/locale/*` (кроме `C.utf8`), `usr/share/locale`,
`usr/lib/modules`, `usr/share/{mime,file,man,info,doc}`; добавлены
`/etc/securetty` с `ttyGS0`, drop-in `serial-getty@ttyGS0` без `-o`,
симлинк `sshd.service`, публичный ключ и NetworkManager
`unmanaged-devices=interface-name:usb0`. Затем вызывались
`scripts/stage6/build_initramfs.sh` и
`scripts/stage6/build_boot.py`; получился `slim3/boot.img`.

## 5. Какие тесты пройдены и их результат

| Проверка | Результат |
|---|---|
| QEMU/HVF, slim3 + `dummy_hcd` | `-bash` на ttyGS0, sshd active |
| QEMU/HVF, slim3 + hostfwd | SSH root по ключу, multi-user |
| fastboot boot успешного slim3 | `Sending OKAY`, `Booting OKAY` |
| Ядро | `6.16.9-alt-ram #1 SMP ... aarch64`, `uname -a` |
| Загрузка rootfs | `rootfs / rootfs rw`; block devices = 0 |
| systemd | `Startup finished in 2.558s (kernel) + 6.312s (userspace) = 8.870s`; multi-user.target |
| USB | `a600000.usb` configured; `usb0 169.254.42.1/24`; `/dev/ttyGS0` |
| Консоль | `localhost login: root (automatic login)`, `[root@localhost ~]#` |
| SSH | `sshd.service` active; `0.0.0.0:22` и `[::]:22`; `Accepted publickey for ROOT USER root` |
| journalctl | `Reached target multi-user.target`; dmesg и journal сохранены |
| Возврат | OrangeFox по USB; SHA256 boot, dtbo, vbmeta, recovery совпали |

Результат `systemctl is-system-running` — `degraded`: падает
`systemd-vconsole-setup.service` (`/bin/loadkeys` exit 1), как и в
QEMU. В journal также видны ошибки `mss`/`qcom-rpmhpd` и
`CPUidle PSCI`; они не помешали multi-user, USB и SSH. `NetworkManager`
active, но его `prestart` сообщает об отсутствии
`/etc/net/sysctl.conf`; `usb0` остаётся unmanaged с назначенным
адресом.

На устройстве были проверены `dmesg` и `journalctl -b`; журнал
содержит `simple-framebuffer`, `Console: switching to colour frame
buffer device 67x73` и `fb0: simplefb registered!`. Визуальный
контроль экрана после успешной загрузки не проводился. UFS,
touchscreen, зарядка и thermal control не проверялись.

## 6. Какие проблемы обнаружены

- Граница области для initrd: маленький образ занимает
  `0x856443f0..0x856fec64`, прямо под зарезервированной областью
  `0x85700000`; между `0x80000000` и `0x85700000` есть 87031808
  байт. Полный диагностический RAM-образ использовал 95417040 байт
  ramdisk (слишком много), slim3 — 59598744 байта и загрузился.
  `linux,initrd-start/end` на успешной загрузке:
  `0x825e13f0..0x856fe791`, 51499937 байт.
- Первая попытка slim-загрузки дошла до systemd, но консоль просила
  пароль: `pam_securetty` не пускал root на ttyGS0. Кроме того,
  `agetty -o '-- \u'` полностью перекрывает аргументы `login`, из-за
  чего `--autologin` не добавлял `-f`. После добавления ttyGS0 в
  `/etc/securetty` и удаления `-o` консоль заработала; это
  временные настройки тестового initramfs.
- `systemd-vconsole-setup` падает, `systemctl` возвращает
  `degraded`; QEMU-поведение воспроизвелось.
- `qcom-rpmhpd` — `probe ... failed with error -95`, `mss` — ошибка OPP,
  `CPUidle PSCI` не создаёт cpuidle device. Это не блокирует
  загрузку, но требует разбора до P0.
- macOS отправлял IPv4 на 169.254.42.1 по маршруту `en0`; рабочий
  доступ шёл по IPv6 link-local с `BindInterface=en7`. Физика и
  адресация не менялись.
- Устройство вернулось в OrangeFox только вручную (кроме отдельного
  разрешённого `fastboot reboot recovery` после первой попытки).
  Прошивка/стирание не проверялись.

## 7. Какие решения приняты

- Для первого успешного старта использован отдельный slim-вариант
  rootfs (49.1 МБ initramfs); канонический `boot.img` этапа 6 и
  полный rootfs не пересобирались. Его `hardware_boot_tested`
  остаётся `false`.
- Временные sshd, ключ, autologin и securetty живут только в
  `artifacts/stage7/` и в Git не коммитятся.
- Для следующего этапа нужно либо уменьшать штатный rootfs, либо
  проектировать загрузку rootfs с блочного носителя; текущий полный
  RAM-образ не помещается в найденную область. Это не записывающее
  действие.
- Временная загрузка не изменяет разделы; проверка возврата —
  обязательный элемент каждого цикла.

## 8. Что требуется от пользователя

Пользователь согласовал переход к этапу 8 (P0 hardware bring-up): UFS,
экран, touchscreen, зарядка, thermal control и три холодных старта.
Новых действий на телефоне для этого пока не требуется; конкретные
пробы этапа 8 требуют отдельных согласований.

## 9. Следующий этап и его критерий выхода

Этап 8 по [ROADMAP.md](../../ROADMAP.md): довести P0 до рабочего
состояния, заполнить матрицу с драйвером, firmware, DTS, методом
теста, результатом и ссылкой на лог; проверить не менее трёх
холодных стартов до SSH; зафиксировать thermal/charging-методику и
провести 30-минутный smoke-тест без critical trip, аварийных
выключений и самопроизвольных перезагрузок.
