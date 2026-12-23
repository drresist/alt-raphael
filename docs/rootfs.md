# Минимальный консольный rootfs ALT Mobile

Дата проверки: 2026-12-22. Статус этапа 5 — `partial`: критерий выхода
продемонстрирован в экспериментальном стенде QEMU/HVF на Linux aarch64,
но по ADR-0002 нужен повтор сборки на нативном Linux aarch64.
На телефоне этот rootfs ещё не запускался.

## Состав

Основа — ALT Mobile 11.0 (Parus), тот же срез p11 2026-03-21 и тот же
закреплённый `apt_snapshot`, что на этапе 1. Список пакетов —
[rootfs/console.list](../rootfs/console.list): systemd и udev, D-Bus,
NetworkManager, OpenSSH, iproute2, APT/RPM, bash, журнал, kmod,
диагностические утилиты. `hasher` и сборочный инструментарий в образ не
входят.

В образ добавлены модули полного варианта ядра этапа 4:
143 `.ko` в `/usr/lib/modules/6.16.9-alt-raphael` (usrmerge), с
`modules.dep` после `depmod`. Версия systemd — `257.9-alt1`; всего
260 пакетов, пакетный манифест — `artifacts/stage5/packages.tsv`.

Проприетарная firmware не включена: её состав и лицензия для публикации
не подтверждены (этап 2, риск Goodix). Для консольного QEMU-теста она не
требуется; это отдельная задача этапов 8–11.

## Сборка

`rootfs/prepare.sh` на Linux aarch64 от обычного пользователя создаёт
изолированный hasher-корень, ставит `basesystem`,
`branding-alt-mobile-release` и пакеты из `console.list`. Повторный запуск
на этапе 5 (новый `console3`) дал тот же `packages.tsv`, что и первый
стенд: 260 строк, SHA256
`132b6ae5b8935d891f85705cdf357a4adbb43c85c104c391c3fb93d313cf0c1d`.

[make_rootfs.sh](../scripts/stage5/make_rootfs.sh) экспортирует hasher-корень
с числовыми владельцами и xattrs, очищает `/etc/machine-id` (0 байт,
режим 0444), подключает модули этапа 4, запускает `depmod`, пишет
`rootfs.tar.zst` и ext4-образ `rootfs.img` (размер 1 ГиБ, блок 4096,
метка `ALT-RAPHAEL`). `e2fsck -fn` завершился без ошибок.

## Проверки

- `apt-get check` в hasher-корне — код 0, отсутствующих зависимостей нет.
- `rpm -Va` — код 1: 931 строка, из них 919 — перегенерированные
  `/usr/share/mime/*`, остальное — штатно изменённые конфигурационные
  файлы и метаданные (подробно в `artifacts/stage5/rpm-verify.log`).
  Отсутствует только генерируемый `/usr/lib64/gio/modules/giomodule.cache`;
  каталога gio-модулей в минимальном наборе нет.
- [check_rootfs.py](../scripts/stage5/check_rootfs.py): 1140 ELF-файлов,
  все AArch64, интерпретаторы на месте; пустых паролей — 0, активных
  хешей паролей — 0, ключевых файлов — 0, `machine-id` — 0 байт.
- QEMU/HVF: тестовое ядро `6.16.9-qemu-raphael` (полный конфиг этапа 4 +
  [qemu-test.config](../kernel/config/qemu-test.config)), root — ext4
  `rootfs.img`. В логе: `Welcome to ALT Mobile 11.0 (Parus)!`,
  `Reached target multi-user.target`, `serial-getty@ttyAMA0.service`,
  `localhost login:`, `Startup finished in 84ms (kernel) + 2.001s
  (userspace)`. Догоняющая строка про gpio-keys относится к
  `qemu`-дереву, не к телефону.
- В QEMU сервис `systemd-vconsole-setup.service` завершился с ошибкой
  (нет виртуальной консоли при `-display none`), а systemd сообщает
  `tainted: unmerged-bin:var-run-bad`. Это не помешало multi-user и
  входу по последовательной консоли; на телефоне не проверялось.

## Артефакты

Все файлы лежат вне Git в `artifacts/stage5/`; манифест и проверки —
[configs/stage5.json](../configs/stage5.json).

| Артефакт | SHA256 |
|---|---|
| `rootfs.tar.zst` | `a4cb9f6f252c55068e21c5db1a25d35beeacaf4e4ee9917921ac4350a4c7423f` |
| `rootfs.img.zst` | `7d0157a14ce101d40786d616c28bac5acbe31b78df3f232872b514d47f0abb46` |
| `packages.tsv` | `132b6ae5b8935d891f85705cdf357a4adbb43c85c104c391c3fb93d313cf0c1d` |
| `qemu-Image.gz` | `75f323453cbec332b087b0b888e5566bca4542a9302d1008d6be8b55f0a80f84` |
| `qemu-config` | `e5967eee86074fcf38da16b828d087f60404ca79eb8654641ad22d3693f30b44` |
| `qemu-boot.log` | `fd53b443893b2d3ac36038ab0c363d7fc6b057a7eb2556df353895f84b62dc06` |
| `check-rootfs.json` | `b645bf99205dda939f189707ee2de48ec3ad6368fa14163a655a954da37707ca` |
| `qemu-kernel-build.log` | `8401d3227950005e2502d6d8c4f2b78c2477b9fceebb58e1281fe79e3639c01d` |
| `apt-check.log` | `ded5caea878e857916e2885caa1039c640c4a44a2fe9a8408e44b6b7b2dbbb18` |
| `rpm-verify.log` | `11b02a7af57eb74c7c05e36839159d1bc8fe2fe4988c738926a0c4bd666e7627` |
| `logs-prepare.log` | `a40fbbe80272862a920bf08d6555b1a7c41460890bcc05689350a418b8d333fa` |
| `logs-make-rootfs.log` | `777e84c92e43d2745d3b8b53bdd256439813aeeb48633be7d413b8595f4f8217` |
| `SHA256SUMS` | `dace17bf080ff0af5aadf23f624f7d459f960abae4947a13c6e17adc04eebed6` |

Сырой образ из `rootfs.img.zst` имеет SHA256
`cbbf8430b5e86550884da950aeb24ab94134999455e79d82feb4db880d7dd61b`
и размер 1073741824 байт. Хеши входов: `rootfs/console.list` —
`a31e70dd1517a692898b4d370d0457e7d1d03f057e7cd61e80b40e6d2428c6de`,
`rootfs/prepare.sh` —
`5306a4b6d7f4874a69e7ec400c77b4c79bf654cc84fe6d44427f480119068464`,
`scripts/stage5/make_rootfs.sh` —
`1db2726aac8cdda74415f48da67a8a3dc923f52a7b3598bee7687690fe74f5e8`,
`scripts/stage5/check_rootfs.py` —
`d3d12b9100adc433d965aa80ce70d8f21254d81406b5ad59818561fe1bc09332`,
`kernel/config/qemu-test.config` —
`7c8b0ed1d0de77c6db752b5b6ceef90751ab56de75fbf6f85937906684c96042`.

## Ограничения и далее

- Это QEMU-проверка, не запуск на raphael. Телефон не использовался.
- Нативный Linux aarch64 для снятия `partial` по ADR-0002 всё ещё нужен.
- Нет firmware, нет сетевого/SSH-входа без явной настройки ключей,
  нет default-пользователя; root имеет заблокированный пароль.
- Следующий этап — initramfs и загрузочный образ; для него нужно новое
  явное согласие пользователя на конкретный образ и хеш по ADR-0005.

## Этап 9: rootfs на UFS

На [этапе 9](reports/stage-9.md) постоянный rootfs записан в `/dev/sda31`
(p2). Основа — официальный образ этапа 1
`alt-mobile-phosh-def-20261222-aarch64.img` (9.26 GiB raw, p2 ext4 9.0 GiB,
1716 пакетов, Phosh 0.49), адаптированный in-place: метка `ALT-RAPHAEL`,
root в `/etc/fstab` по метке (`/boot/efi` удалён), пользователь `raphael`
UID/GID 1000, SSH-ключ, модули `6.16.9-alt-raphael`, Goodix cfg/fw,
Phosh software rendering (pixman). Адаптация и запись только sda31
выполнены с явного согласия; локальный и устройственный SHA256 p2
совпали (`2a24dcb6…`), возврат в OrangeFox сверен 4/4 SHA. Логи —
`artifacts/stage9/` вне Git. Открытый вопрос: cmdline `root=LABEL=ALT-RAPHAEL`
не дошёл до `/proc/cmdline`, root найден fallback initramfs (см.
[boot-image.md](boot-image.md)).

## Этап 10: rootfs P1 (firmware, QMI/QRTR, UCM)

На [этапе 10](reports/stage-10.md) в рабочий rootfs `/dev/sda31`
добавлялись overlay-обновления (локально, вне Git; разделы не
прошивались): firmware GPU/ADSP/BT (`a640_gmu.bin`, `a640_zap.*`,
`adsp.mbn`+`b*.bNN`, `crbtfw21.tlv`, `qca/raphael/crnv21.bin`;
`artifacts/stage10/rootfs-firmware/`), modem (`modem.mbn`+`b00..b31`
без BSS `b16`/`b21`) и пересобранный `btqca.ko` (`4db305b3…`;
`artifacts/stage11/rootfs-update/`), ALT p11 `rmtfs` 1.2,
`pd-mapper` 1.1, `tqftpserv` 1.1.1, `libqrtr1` 1.2
(`artifacts/stage12/rootfs-update/`; `pd-mapper.service` отключён),
`tqftpserv` v1.2 (`f360cffa…`) + `wlanmdsp.mbn` (`be4a444f…`;
`rootfs-update2/`), `board-2.bin` (`c49d2f18…`, `board-2.bin.xz` →
`.xz.bak`; `stage13/rootfs-update3/`) и UCM2-профиль `Xiaomi Mi 9T Pro`
(`conf.d/sdm845/Xiaomi Mi 9T Pro.conf` `2c7f1608…` +
`Qualcomm/sm8150/raphael/HiFi.conf` `1e24791a…`;
`stage13/rootfs-update4/`). GPU drop-in переключён на
`WLR_RENDERER=gles2 GSK_RENDERER=gl` (бэкап pixman
`10-software.conf.pixman`), в `phoc.ini` закреплён `scale = 3`.
`rmtfs` и `tqftpserv` активны; `pd-mapper` inactive/disabled
(в ядре `qcom_pd_mapper`). UCM2 установлен, но не проверен: на stage13
карта звука не поднялась (`no soundcards`, SLIM QMI `-110`).
