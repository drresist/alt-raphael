# Отчёт по этапу 1 — среда сборки ALT Mobile

Дата проверки — 2026-12-22. Статус этапа — `partial`. В Linux aarch64-госте
QEMU/HVF на Apple M1 подтверждены сборка образа и загрузка до приглашения
входа. По [ADR-0002](../adr/0002-aarch64-build-environment.md) нужен повтор
на нативном Linux aarch64-хосте.

## 1. Что сделано

- Зафиксированы входы: цель `vm/alt-mobile-phosh-def.img.xz`, профиль `def`,
  `ARCH=aarch64`, `BRANCH=p11`, commit `mkimage-profiles`
  `84450a369c5b9f1d92618409ad1689da63fa3185` и срез пакетов p11 за
  2026-03-21. Пины — в [configs/stage1.json](../../configs/stage1.json).
- Скачан и проверен официальный образ-ориентир
  `alt-mobile-phosh-def-11.0-aarch64.img.xz`: SHA256 и официальный B2SUM
  совпали; образ дошёл до `localhost login:` в QEMU с UEFI и без сети.
- Подготовлен ALT p11 cloud aarch64-хост в QEMU; на нём из закреплённого
  commit и среза собрана цель `vm/alt-mobile-phosh-def.img.xz`.
- Собранный образ загружен в QEMU с UEFI и `-nic none` и дошёл до
  `localhost login:`. Это не тест на raphael.
- Добавлены `docs/build-environment.md`, манифест, скрипты
  `fetch_inputs.py`, `provision_host.sh`, `build_def.sh`, проверка
  `validate_stage1.py` и цели Makefile.
- Описана отдельная цель для кросс-тулчейна ядра: `make
  kernel-toolchain-info`; версии пакетов закреплены в манифесте.

## 2. Какие исходники изучены

Ссылки, даты и ревизии — в [docs/sources.md](../sources.md), новые строки
S15–S21:

- [mkimage-profiles](https://altlinux.space/mkimage-profiles/mkimage-profiles),
  ветка `next`, commit `84450a…` (2026-03-18);
- [ALT Mobile 11.0, образы aarch64](https://ftp.altlinux.org/pub/distributions/ALTLinux/p11/images/mobile/aarch64/)
  и официальный `B2SUM`;
- [ALT p11 cloud aarch64](https://ftp.altlinux.org/pub/distributions/ALTLinux/p11/images/cloud/aarch64/);
- [архивный срез p11 2026-03-21](https://ftp.altlinux.org/pub/distributions/archive/p11/date/2026/03/21/);
- [ALT Wiki: Архив Сизифа](https://www.altlinux.org/%D0%90%D1%80%D1%85%D0%B8%D0%B2_%D0%A1%D0%B8%D0%B7%D0%B8%D1%84%D0%B0)
  и карточка [gcc-aarch64-linux-gnu 13.2.1-alt1](https://beta.packages.altlinux.org/en/p11/binary/gcc-aarch64-linux-gnu/x86_64/).

## 3. Какие файлы созданы или изменены

Добавлены `docs/build-environment.md`, этот отчёт, `configs/stage1.json`,
`scripts/validate_stage1.py`, `scripts/stage1/fetch_inputs.py`,
`scripts/stage1/provision_host.sh`, `scripts/stage1/build_def.sh`,
`configs/stage1-host-rpm-manifest.txt`, `configs/stage1-image-rpm-manifest.txt`
и `tests/test_stage1.py`.
Обновлены `Makefile`, `README.md`, `ROADMAP.md`, `CHANGELOG.md`,
`docs/sources.md`, `docs/architecture.md`, `docs/research.md`,
`docs/risks.md`.

Полные логи и образы лежат в `artifacts/stage1/` вне Git; в документах —
их SHA256 и краткие обезличенные выдержки.

## 4. Какие команды выполнены

```sh
python3 scripts/stage1/fetch_inputs.py
# эталон: QEMU с UEFI, -snapshot, -nic none, -serial file:…
# хост подготовлен вручную, включая hasher-useradd и allowed_mountpoints=/proc
make vm/alt-mobile-phosh-def.img.xz ARCH=aarch64 BRANCH=p11 \
  APTCONF=/home/builder/apt/apt.conf.snapshot \
  BUILDDIR=/home/builder/build/work-p11 IMAGEDIR=/home/builder/out \
  DEBUG=1 CLEAN=1 REPORT=1 SAVE_PROFILE=1
sh -n scripts/stage1/provision_host.sh
sh -n scripts/stage1/build_def.sh
python3 -B -m unittest discover -s tests -p test_stage1.py
make stage1-verify
make validate
```

Точная команда и параметры — в [docs/build-environment.md](../build-environment.md).

## 5. Какие тесты пройдены и их результат

- BLAKE2b-512 официального образа совпал с опубликованным `B2SUM`.
  SHA256 образа вычислен локально. `xz -t` прошёл, SHA256 cloud-образа
  совпал с опубликованным `SHA256SUMS`.
- Официальный образ дошёл до `localhost login:` в QEMU (UEFI, без сети).
- Собранный из закреплённых входов образ дошёл до `localhost login:` в
  QEMU (UEFI, без сети).
- `make validate` и `make stage1-verify` проходят. Проверены также синтаксис
  обоих shell-скриптов, формат ключевых хешей, обнаружение потери индекса
  и сохранение старого файла при ошибках скачивания или проверки.
- Сравнение состава пакетов с официальным образом: списки `rpm -qa`
  совпали — 1716 пакетов, одинаковый SHA256
  `9758d0cbe82cbb5b55981a4b41c47546595d4719d819fb7d5ce6bbb56836276c`.
- В рамках этапа 1 телефон не использовался.

## 6. Какие проблемы обнаружены

- Без `allowed_mountpoints=/proc` в `/etc/hasher-priv/system` hasher не
  монтирует `/proc`; первая попытка сборки упала.
- На финальном шаге `tar2fs` не хватало `kpartx`; после установки из того же
  среза сборка прошла. Пакет добавлен в `provision_host.sh`.
- Исходная сборка применяла HTTP для архивного среза p11. Повтор с
  HTTPS и обновлёнными скриптами подготовки и сборки ещё предстоит.
- Валидатор ожидал 64 шестнадцатеричных символа для BLAKE2b-512.
  Исправлена проверка 128 символов и добавлена проверка SHA256
  обоих сохранённых списков RPM.
- Cloud-init не применил `ssh_authorized_keys` и sudo для созданного
  пользователя; для стенда ключ и sudoers добавлены через `init=/bin/bash`.
- Дефолтные учётные записи официального образа не аутентифицировались в
  serial-консоли (`Login incorrect`) — достигнут только login-менеджер.
- Commit `mkimage-profiles` выбран по дате релиза: журнала официальной
  сборки нет, поэтому это гипотеза, а не доказанное совпадение.
- QEMU/HVF на Apple M1 — не нативный Linux aarch64; по ADR-0002 результат
  не закрывает приёмку этапа.

## 7. Какие решения приняты

Новых архитектурных ADR нет: используется ADR-0002. Для этапа 1 выбраны
цель `def`, срез p11 2026-03-21 (вместо текущей ветки) и отдельный
кросс-тулчейн ядра из того же среза. Пакетные инструменты хоста
зафиксированы версиями и digest `rpm -qa`.

## 8. Что требуется от пользователя

Нужен доступ к нативному Linux aarch64-хосту (или раннеру) для повторения
сборки и закрытия этапа 1. Каждая операция записи на телефон требует
отдельного согласия.

## 9. Следующий этап и его критерий выхода

Закрыть этап 1 повтором на нативном Linux aarch64. Параллельно можно вести
этап 2 (справочный Nura baseline). Следующий обязательный шаг критического
пути — этап 4 (ядро и DTB) после этапа 1: собрать downstream 6.16.9 из
закреплённого commit, получить `Image`/DTB/модули и проверить их
соответствие.
