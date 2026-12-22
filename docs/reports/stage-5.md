# Отчёт по этапу 5 — минимальный консольный rootfs

Дата проверки — 2026-12-22. Статус этапа — `partial`: система дошла до
multi-user в QEMU/HVF на Linux aarch64 и проверки прошли, но по ADR-0002
нужен повтор на нативном Linux aarch64. На устройстве rootfs не запускался.

## 1. Что сделано

- Из закреплённого среза p11 2026-03-21 собран минимальный консольный
  rootfs ALT Mobile 11.0 из 260 пакетов: systemd 257.9-alt1, udev,
  D-Bus, NetworkManager, OpenSSH, APT/RPM, bash, iproute2, kmod,
  диагностические утилиты.
- В rootfs установлены 143 модуля полного ядра этапа 4
  (`6.16.9-alt-raphael`), выполнен `depmod`.
- Исправлена проверка версии systemd в `rootfs/prepare.sh`; добавлены
  `scripts/stage5/make_rootfs.sh` и `scripts/stage5/check_rootfs.py`.
- Сформированы `rootfs.tar.zst`, ext4 `rootfs.img` (блок 4096, 1 ГиБ),
  `packages.tsv`, проверки ELF/аккаунтов и QEMU-лог загрузки.
- Собран отдельный тестовый kernel `6.16.9-qemu-raphael` из конфигурации
  этапа 4 + `kernel/config/qemu-test.config` (PL011, virtio-blk/pci).
- Добавлены [docs/rootfs.md](../rootfs.md),
  [configs/stage5.json](../../configs/stage5.json),
  `scripts/validate_stage5.py`, `tests/test_stage5.py`, цель
  `stage5-verify`.

## 2. Какие исходники изучены

Новых внешних фактов по устройству нет. Использованы закреплённые
источники этапа 1 из [docs/sources.md](../sources.md) (S15–S21):
ALT Mobile 11.0, срез p11 2026-03-21, `mkimage-profiles` commit
`84450a…` и пакетный манифест этапа 1. Конфигурация QEMU-ядра —
[docs/kernel.md](../kernel.md) и `kernel/config/qemu-test.config`.

## 3. Какие файлы созданы или изменены

Добавлены `docs/rootfs.md`, этот отчёт, `configs/stage5.json`,
`scripts/stage5/make_rootfs.sh`, `scripts/stage5/check_rootfs.py`,
`scripts/validate_stage5.py`, `tests/test_stage5.py`.
Изменены `rootfs/prepare.sh` (проверка `systemd --version`),
`Makefile`, `ROADMAP.md`, `CHANGELOG.md`, `README.md`,
`scripts/validate_docs.py`, `docs/research.md`.
Артефакты и логи — в `artifacts/stage5/`; их хеши — в
`configs/stage5.json`.

## 4. Какие команды выполнены

```sh
# в ALT p11 aarch64 VM, пользователь builder
bash rootfs/prepare.sh "$HOME/raphael/console3"
cd repo
STAGE5_MODULES=$HOME/raphael/kbuild/full-modules-tree \
  bash scripts/stage5/make_rootfs.sh "$HOME/raphael/console3" \
  "$HOME/raphael/stage5-out"

# на хосте, QEMU/HVF:
qemu-system-aarch64 -machine virt -accel hvf -cpu host -smp 2 -m 2048 \
  -kernel qemu-Image -append "console=ttyAMA0 root=/dev/vda rw rootwait" \
  -drive if=virtio,format=raw,file=rootfs.img -display none \
  -serial file:qemu-boot.log

python3 scripts/stage5/check_rootfs.py <распакованный rootfs>
python3 scripts/validate_stage5.py
make validate
```

## 5. Какие тесты пройдены и их результат

- `apt-get check` — код 0; `rpm -Va` — 931 строка, из них 919 —
  перегенерированные `/usr/share/mime`, остальное — конфигурационные
  файлы/метаданные; единственный отсутствующий путь —
  генерируемый `giomodule.cache`, каталога gio-модулей нет.
- `check_rootfs.py`: 1140 ELF, все AArch64, динамические интерпретаторы
  на месте; пустых паролей 0, активных хешей 0, ключевых файлов 0,
  `/etc/machine-id` 0 байт.
- `e2fsck -fn rootfs.img`: без ошибок; block size 4096, метка
  `ALT-RAPHAEL`, 1 ГиБ.
- В QEMU/HVF: `Linux version 6.16.9-qemu-raphael`, `Welcome to ALT
  Mobile 11.0 (Parus)!`, `Reached target multi-user.target`,
  `serial-getty@ttyAMA0.service`, `localhost login:`,
  `Startup finished in 84ms (kernel) + 2.001s (userspace) = 2.086s`.
- `make validate`, `make stage5-verify`, модульные тесты — OK.

## 6. Какие проблемы обнаружены

- В QEMU `systemd-vconsole-setup.service` падает (нет виртуальной
  консоли при `-display none`), systemd помечает систему
  `unmerged-bin:var-run-bad`. На multi-user и вход по serial это не
  влияет; на устройстве не проверялось.
- Для `rpm -Va` нужен контекст: большинство расхождений — ожидаемая
  перегенерация кешей MIME установочными scriptlets, а не повреждение.
- `machine-id` в hasher-корне изначально заполнен (33 байта) и имел
  режим 0444; `make_rootfs.sh` теперь очищает его и восстанавливает
  режим.
- Нативный Linux aarch64 отсутствует; результат QEMU/HVF не даёт
  приёмки по ADR-0002.

## 7. Какие решения приняты

Формат rootfs по ROADMAP — ext4-образ с блоком 4096 (плюс tar.zst).
Модули взяты из полного варианта ядра этапа 4; QEMU-вариант
(`qemu-test.config`) только для теста и в образы телефона не пойдёт.
Новых ADR не требуется; ADR-0001/0002/0005 действуют.

## 8. Что требуется от пользователя

Для сборки и QEMU-теста — ничего; телефон не использовался. Для
этапа 6 (initramfs и загрузочный образ) и любой пробы на raphael нужно
отдельное явное согласие на конкретный образ и его SHA256 по ADR-0005.

## 9. Следующий этап и его критерий выхода

Этап 6 — initramfs и загрузочный образ: проверить initramfs, собрать
заголовок v1 с параметрами проверенного устройства, упаковать в
разумных размерах и проверить состав/повторяемость до передачи на
телефон. Критерий — воспроизводимый загрузочный образ и проверенный
initramfs, ещё без записи в разделы и без прошивки.
