# Архитектура порта

Среда ALT собрана экспериментально. Источники и решения для выбранного
способа пробной загрузки на 2026-12-22 приведены в [журнале](sources.md)
и [ADR-0005](adr/0005-ram-probe.md).

## Контур

- Цель: нативный Linux на Xiaomi Mi 9T Pro (`xiaomi-raphael`, SM8150) без
  Android как основной ОС, виртуализации и chroot поверх Android.
- Дистрибутив: ALT Mobile, стабильная ветка p11 (релиз 11.0, Phosh 0.49.0).
  Пользовательская часть — RPM/systemd; исходная сборка — aarch64.
- Опорное ядро v0.1: downstream Linux 6.16.9 из архивного Nura-порта, его
  конфигурация и Device Tree. Mainline DTS — исследовательский трек.
- Архивный Nura-порт — источник deviceinfo, kernel config, DTS, cmdline и
  аппаратных гипотез. Это Alpine/OpenRC-система: её rootfs и initramfs не
  переносятся в ALT.

## Загрузочная цепочка

Входные данные из архивного deviceinfo (требуют подтверждения на стоковом
образе и на устройстве):

1. Загрузчик устройства загружает образ из раздела `boot` с Android boot
   header v0, DTB добавлен к образу (`append_dtb=true`), страница 4096
   байт, kernel offset `0x8000`, tags `0x100`.
2. Initramfs находит и монтирует rootfs ALT (по архивному deviceinfo
   `deviceinfo_rootfs_image_sector_size=4096`, образ sparse), затем запускает
   systemd.
3. Диагностика: консоль/earlycon, USB networking, SSH после загрузки;
   аварийный shell в initramfs.
4. Первая загрузка — только после бэкапа `boot`, `dtbo`, `vbmeta` и
   проверенного восстановления. См. [ADR-0003](adr/0003-boot-and-recovery.md).

На проверенном экземпляре используем временную загрузку из памяти.
[Проба этапа 3](reports/stage-3.md) подтвердила v1, совместимое внешнее
дерево и отдельный DTB для Linux. Формат v0 и стирание dtbo из описания
Nura в этот сценарий не включаются. Контрольный образ UDC использовался
для проверки возврата. Цель для ALT остаётся downstream 6.16.9.

## Слои и артефакты

| Слой | Что строим | Откуда берём |
|---|---|---|
| Ядро | `Image.gz`, DTB, модули, config, патчи | downstream 6.16.9, commit `1c2fe67…`, его config/DTB |
| Initramfs | поиск root, монтирование, USB-сеть, диагностика, rescue | собственный минимальный набор |
| Rootfs | ALT p11 userspace, systemd, SSH, NetworkManager, диагностика, модули, firmware | пакеты ALT aarch64; firmware — локально |
| Boot image | header v1 для пути A, kernel, initramfs, DTB/offset-параметры | `boot.img`, `manifest.json`, SHA256SUMS |
| Пакеты | kernel-image, kernel-modules, device/config, firmware-профиль | RPM-упаковка ALT |
| Проверки | матрица железа, отчёты, логи, тесты | этапы 6–13 |

Среда этапа 1 закреплена в [build-environment.md](build-environment.md) и
[configs/stage1.json](../configs/stage1.json): цель
`vm/alt-mobile-phosh-def.img.xz`, профиль `def`, commit
`mkimage-profiles` `84450a…` и срез пакетов p11 за 2026-03-21. Прогон в
QEMU/HVF на Apple M1 — экспериментальный fallback; по ADR-0002 для приёмки
нужен нативный Linux aarch64-хост.

## Границы

- Не разрабатывать драйверы с нуля: использовать существующие наработки
  mainline и downstream.
- Не публиковать проприетарную firmware и персональные данные; firmware
  собирается локально по инструкции.
- Не считать QEMU/CI доказательством работы на устройстве.
- Команды прошивки не входят в Makefile и CI.
- После первой загрузки приоритет — P0, только затем UI и P1–P3.

## Решения

- [ADR-0001: downstream Linux 6.16.9 как опорное ядро](adr/0001-downstream-kernel-baseline.md)
- [ADR-0002: aarch64 для userspace, кросс-компиляция для ядра](adr/0002-aarch64-build-environment.md)
- [ADR-0003: загрузка через fastboot и восстановление](adr/0003-boot-and-recovery.md)
- [ADR-0004: архивный Nura baseline — не gate](adr/0004-archived-nura-baseline.md)

- [ADR-0005. Первая проба ALT из памяти](adr/0005-ram-probe.md)

## Открытые вопросы

- Розничный регион, версия загрузчика, восстановление Android.
- Совместимость конкретного boot.img ALT с проверенным путём A.
- Совместимость выбранного ядра и userspace ALT p11.
- Firmware: полный список, происхождение, лицензии.
- Повторение сборки на нативном Linux aarch64 (этап 1 пока `partial`);
  QEMU/HVF — только исследовательский fallback и не заменяет приёмку.
- Условия, при которых mainline DTS станет опорным.
