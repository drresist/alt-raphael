# Среда сборки ALT Mobile — этап 1

Дата проверки: 2026-12-22.

## Коротко

| Параметр | Значение |
|---|---|
| Релиз | ALT Mobile 11.0, ветка `p11` |
| Профиль | `def` |
| Цель | `vm/alt-mobile-phosh-def.img.xz` |
| Архитектура | `aarch64` |
| `mkimage-profiles` | ветка `next`, commit `84450a369c5b9f1d92618409ad1689da63fa3185` |
| Срез пакетов | p11 archive, [2026-03-21](https://ftp.altlinux.org/pub/distributions/archive/p11/date/2026/03/21/) |
| Официальный образ-ориентир | `alt-mobile-phosh-def-11.0-aarch64.img.xz`, SHA256 `89b414820b6e3e5dfee464464af2816abe177bff0ae780733bfd6e7b22c858cf` |
| Хост-образ | `alt-p11-cloud-aarch64.qcow2`, SHA256 `a9bfdf392cea5f60be6c0eb2335e3f19546fff67096448e172447cc1e527a73e` |
| Собранный образ | `alt-mobile-phosh-def-20261222-aarch64.img.xz`, SHA256 `7636f831328e5058894ed7e58851feb12891183a04806b005a40cac4016809c8`, 1855688908 байт |

Статус этапа: **partial**. Сборка и загрузка выполнены в Linux aarch64-госте
под QEMU/HVF на Apple M1. По [ADR-0002](adr/0002-aarch64-build-environment.md)
это экспериментальный fallback: для приёмки нужно повторить сборку на нативном
Linux aarch64-хосте. Устройство не использовалось.

Машиночитаемые закреплённые входы — [configs/stage1.json](../configs/stage1.json).

## Почему именно эта цель

Официальных профилей raphael в ALT Mobile p11 нет. Ближайшая существующая цель —
`vm/alt-mobile-phosh-def.img.xz`; это тот же профиль `def`, из которого собран
опубликованный образ `alt-mobile-phosh-def-11.0-aarch64.img.xz`. На дату
проверки на FTP также лежит 11.0.1; мы намеренно используем 11.0 как точку
отсчёта плана.

В репозитории `mkimage-profiles` нет git-ветки `p11`. `p11` — это ветка
содержимого ALT (`BRANCH=p11`), а сам метапрофиль рекомендуется брать из ветки
`next`. Поэтому закреплён commit ветки `next`, последний на 2026-03-18 перед
публикацией образа 11.0 (2026-03-21 12:52 UTC). Это рабочая привязка: по
доступным данным нельзя доказать, что образ собран именно из неё; сходимость
проверяется сравнением состава пакетов с официальным образом.

## Входы и их проверка

Все файлы скачаны 2026-12-22 с `ftp.altlinux.org` и проверены локально.
`scripts/stage1/fetch_inputs.py` проверяет размер, SHA256 и для официального
образа BLAKE2b-512. При несовпадении скрипт заменяет старый файл только
после успешной проверки новой копии. Для неё требуется свободное место
в том же каталоге.

| Файл | Размер, байт | SHA256 | Проверка |
|---|---:|---|---|
| `alt-mobile-phosh-def-11.0-aarch64.img.xz` | 1756102804 | `89b414820b6e3e5dfee464464af2816abe177bff0ae780733bfd6e7b22c858cf` | SHA256 вычислен; B2SUM совпал с официальным `B2SUM`; `xz -t` прошёл |
| `alt-p11-cloud-aarch64.qcow2` | 628424704 | `a9bfdf392cea5f60be6c0eb2335e3f19546fff67096448e172447cc1e527a73e` | SHA256 совпал с `SHA256SUMS` из того же каталога |

Официальный B2SUM:
`9b24133d75a7ba3d6b445e85a835bbc059ab9e8a22a1cff92a3b66035f9ad7a6d786535cc00084a3b8704ffa40a85bd7518589336c0c1c4dce2fed6aa7617eae`.
Срез пакетов задан в `configs/stage1.json`: компоненты `aarch64 classic` и
`noarch classic` по URL снимка. Для снимка зафиксированы SHA256 индексов:
`aarch64/base/pkglist.classic.xz` —
`30402b8f62c22fdd648256c012f6e92ae9cf17b80b42467d7602ab6e96762f47`,
`noarch/base/pkglist.classic.xz` —
`a8804bcf1f8bf455b914b57bb99b9d8b3038ed042d7ab0e249d01dbfcb45b706`.
Каталог релиза и архивный снимок описаны в [sources.md](sources.md).

## Хост сборки

Приёмочный хост по ADR-0002 — нативный Linux aarch64. В этой сессии его не
было. Использован экспериментальный стенд:

- Apple M1, macOS 15.8.1 (24H32), 16 ГиБ RAM;
- QEMU 11.2.0 с ускорением HVF, 4 vCPU и 4 ГиБ RAM на гостя;
- гостевой Linux — официальный `alt-p11-cloud-aarch64.qcow2` (ALT p11,
  ядро 6.12.112-6.12-alt1, cloud-init 25.1.4);
- диск гостя расширен с 3.24 ГиБ до 40 ГиБ (qemu-img resize, GPT и ext4
  выросли через cloud-init/growpart);
- обмен файлами — SSH через QEMU user-net (`hostfwd`), временный ключ лежит
  только в `artifacts/stage1/` и в Git не попадает.

Образ запускался прямым загрузчиком QEMU: в cloud-образе командная строка
GRUB рассчитана на `console=ttyS0`, а PL011-консоль машины `virt` — `ttyAMA0`.
Для входа по последовательной консоли использован `-append` с
`console=ttyAMA0,115200n8`. Это ограничение стенда, а не изменение образа:
исходный qcow2 не изменялся, работа шла в overlay `runs/builder.qcow2`.

Cloud-init из seed-ISO создал пользователя `builder`, но в этом образе не
применил `ssh_authorized_keys` и строку sudo. Ключ и `/etc/sudoers.d/builder`
добавлены вручную через загрузку с `init=/bin/bash` в overlay. Скрипты
этапа 1 предполагают готовый административный доступ к стенду.
Seed-файлы и ключи в Git не входят.

### Пакеты хоста

Установлены из ветки p11 на 2026-12-22 (после `apt-get update`):

| Пакет | Версия |
|---|---|
| `mkimage`, `mkimage-preinstall` | `0.3.10-alt1` |
| `hasher` | `1.7.7-alt1` |
| `hasher-priv` | `2.0.14-alt1` |
| `git-core` | `2.50.1-alt1` |
| `make` | `2:4.4.0-alt2` |
| `gcc13` | `13.2.1-alt3` |
| `binutils` | `1:2.41-alt2` |
| `kpartx` | `0.11.1-alt3` |
| `rpm-build` | `4.0.4.212-alt1` |

SHA256 отсортированного `rpm -qa` всего хоста после установки —
`23881766feb3c4657ccde8f833e4786666c4928b602c46361251fab457aab7c9`.
Это digest состояния стенда; полный список закоммичен в
[configs/stage1-host-rpm-manifest.txt](../configs/stage1-host-rpm-manifest.txt)
и содержит 640 строк вида `имя<TAB>EVR.архитектура`.

Для hasher пришлось добавить в `/etc/hasher-priv/system` строку
`allowed_mountpoints=/proc` и перезапустить `hasher-privd`; без неё первая
попытка падает с `hasher-privd: setup_mountpoints: /proc: mount point is not allowed`
(лог `artifacts/stage1/logs/stage1-build-attempt1.log`). Пользователь
`builder` добавлен через `hasher-useradd` в группы hasher и `hashman`.
После первой ошибки сборки при обрезке `tar2fs` не хватало `kpartx`; он
установлен из того же снимка 2026-03-21, после чего повтор прошёл.

## Команда сборки

```sh
cd ~/build/mkimage-profiles
make vm/alt-mobile-phosh-def.img.xz \
  ARCH=aarch64 BRANCH=p11 \
  APTCONF=/home/builder/apt/apt.conf.snapshot \
  BUILDDIR=/home/builder/build/work-p11 IMAGEDIR=/home/builder/out \
  DEBUG=1 CLEAN=1 REPORT=1 SAVE_PROFILE=1
```

В скрипте повтора `apt.conf.snapshot` подключает только
`sources.snapshot` с двумя строками снимка.

```text
rpm [p11] https://ftp.altlinux.org/pub/distributions/archive/p11/date/2026/03/21 aarch64 classic
rpm [p11] https://ftp.altlinux.org/pub/distributions/archive/p11/date/2026/03/21 noarch classic
```

В логе исходной сборки `artifacts/stage1/logs/stage1-build.log` обе строки
указаны с `http://`. Для повтора скрипт берёт HTTPS из манифеста. Ветка,
путь и дата снимка сохраняются. Повтор с HTTPS ещё не проверен.

Скрипт `scripts/stage1/build_def.sh` проверяет архитектуру хоста, наличие
hasher, `kpartx`, `apt-https` и `allowed_mountpoints`, проверяет манифест,
пишет APT-конфиг и выбирает закреплённый commit в чистом дереве
`mkimage-profiles`. По умолчанию он работает в `~/altraphael-stage1` и
пишет результат в `~/out`. Подготовка хоста — `scripts/stage1/provision_host.sh`.

Сборка выполнялась в 4 vCPU / 4 ГиБ RAM; суммарное время — `1:09:15`
(4155 с).
В логе есть строка `** image: ...`; поток лога и пакетный список сохранены в
`artifacts/stage1/logs/stage1-build.log`. SHA256 этого лога —
`f40ca0b35d3ac9d22dadd21af8bfed1d857363348bdc2f5dd3f130bd10fd4c89`.
Полный `build.log` не коммитится (правило о логах),
в Git лежит только digest и краткие выдержки.

## Результат и проверка в QEMU

- файл: `alt-mobile-phosh-def-20261222-aarch64.img.xz`, размер 1855688908
  байт;
- SHA256: `7636f831328e5058894ed7e58851feb12891183a04806b005a40cac4016809c8`;
- состав пакетов rootfs (список `rpm -qa`) — `artifacts/stage1/`; его SHA256
  `9758d0cbe82cbb5b55981a4b41c47546595d4719d819fb7d5ce6bbb56836276c`.
  Список закоммичен в
  [configs/stage1-image-rpm-manifest.txt](../configs/stage1-image-rpm-manifest.txt):
  1716 строк, он **побайтно совпал** с манифестом официального образа
  (SHA256 тот же, `diff` пуст);
- образ распакован, загружен в QEMU с UEFI и `-nic none` (без сети), до
  приглашения `localhost login:` дошёл. Последовательный лог —
  `artifacts/stage1/logs/stage1-reproduced-serial.log`;
- для **обоих образов** подтверждена загрузка до приглашения входа.
  В `artifacts/stage1/logs/baseline-serial.log` при попытке входа
  в официальный образ зафиксировано `Login incorrect`. Успешная
  аутентификация в собранном образе также не подтверждена;
- образы с дефолтными паролями запускаются только в изолированном QEMU
  без сети. Их нельзя прошивать на raphael или публиковать.

## Как повторить

1. На Linux aarch64-хосте: `sudo sh scripts/stage1/provision_host.sh builder`,
   перелогиниться пользователем `builder`.
2. `python3 scripts/stage1/fetch_inputs.py` — скачать и проверить входы
   (на любом хосте с curl и Python 3).
3. На Linux aarch64-хосте: `sh scripts/stage1/build_def.sh`.
4. Записать SHA256 нового `.img.xz` и сравнить состав пакетов с
   `configs/stage1-image-rpm-manifest.txt`. Поле `result` описывает
   конкретный прогон. Байт-в-байт воспроизводимость образа не установлена.
5. Проверить загрузку в QEMU с UEFI, `-snapshot` и `-nic none`.
6. `make stage1-verify` сверяет манифест с документацией и SHA256 обоих
   списков RPM в Git. Проверка выполняется без сети и не читает образы
   или индексы с сервера.

Цели Makefile: `stage1-inputs`, `stage1-build`, `stage1-verify`,
`kernel-toolchain-info`. Команд прошивки в них нет.

## Отдельная цель для ядра (кросс-тулчейн)

Ядро по ADR-0002 можно собирать кросс-компилятором; userspace — только на
aarch64. Для будущего этапа 4 закреплена отдельная пара пакетов из снимка p11
2026-03-21 (архитектура хоста `x86_64`): `gcc-aarch64-linux-gnu`
`13.2.1-alt1` и `binutils-aarch64-linux-gnu` `2.41-alt1`. Они есть в
`x86_64/base/pkglist.classic.xz` этого снимка; карточка пакета —
[gcc-aarch64-linux-gnu-13.2.1-alt1](https://beta.packages.altlinux.org/en/p11/binary/gcc-aarch64-linux-gnu/x86_64/).
Их значения хранятся в `configs/stage1.json` (`kernel_cross_toolchain`) и
печатаются целью `make kernel-toolchain-info`. На aarch64-хосте та же сборка
ядра возможна нативным `gcc13` 13.2.1-alt3; выбирать тулчейн нужно до начала
этапа 4 и записать в манифест этапа 4.

Эта цель только фиксирует входы. Сборка ядра, DTB и модулей — этап 4.

## Ограничения и открытые вопросы

- QEMU/HVF — не нативный Linux aarch64. По ADR-0002 результат не закрывает
  этап 1 для приёмки: нужен повтор на нативном Linux aarch64-хосте.
- Коммит `mkimage-profiles` выбран по дате релиза. Состав пакетов совпал,
  но установить точный commit официальной сборки по нему нельзя.
- Пакеты инструментов хоста установлены из ветки p11 на дату прогона; их
  версии перечислены выше и сняты в digest `rpm -qa`. Срез 2026-03-21
  закрепляет **пакеты внутри образа**; для строгого повтора также нужен
  архивный снимок инструментов или закреплённые NVRAs.
- Образы для устройства должны исключать дефолтные пароли.
- Этап 1 не проверяет работу на телефоне. Статусы железа ведутся в
  [hardware-support.md](hardware-support.md).
