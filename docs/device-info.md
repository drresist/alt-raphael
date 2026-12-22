# Xiaomi Mi 9T Pro / Redmi K20 Pro, raphael

Проверено 2026-12-22 через единственный USB-транспорт в OrangeFox R11.1_4
(`adb` и `fastboot` platform-tools 37.0.1). Локальное подтверждение
`artifacts/device/recovery-before.json` от [скрипта](../scripts/device-info.sh)
содержит только разрешённые поля и имена сверенных разделов. Версии
и внешние источники собраны в [журнале](sources.md).

## Аппарат и текущее состояние

- `ro.product.device=raphael`, `ro.product.model=Xiaomi Redmi K20 Pro`,
  `ro.boot.hwc=GLOBAL`, `hwversion=4.19.0`. Разблокировка подтверждена
  в recovery по `vbmeta.device_state=unlocked`, `verifiedbootstate=orange`.
  Версия загрузчика там `unknown`.
- Дерево recovery содержит SM8150 v2 `<339 0x20000>`, board `<40 0>`.
  Узел `memory/reg` описывает банки `[0x80000000, 0xbcc00000)` и
  `[0xc0000000, 0x200000000)`. Резервы XBL/AOP `0x85e00000 + 0x140000`,
  splash `0x9c000000 + 0x2400000`. Эти значения нельзя переносить
  на другую ревизию без повторного чтения.
- В recovery `4.14.117-perf-gaefd4cd aarch64`, консоль `ttyMSM0,115200n8`,
  панель `dsi_ss_fhd_ea8076_global_cmd_display`, узел ввода `goodix_ts`,
  I²C `3-005d` сообщает `gt9889`. При первом чтении заряд 100%, статус
  Full. Это сведения среды recovery. Проверок P0 под ALT ещё нет.
- В `/etc/orangefox.cfg` отмечены `MIUI=1`, `RKQ1.200826.002`,
  `V12.5.6.0.RFKCNXM`. Они совпали с предшествующим снимком Android 11
  в omaxiaomi9t. Свойство release 16.1.0 в recovery относится к самой
  среде восстановления. Розничный регион не определён по HWC.
  В журнале recovery присутствует `enablefilecrypto_failed`.
  Текущее состояние персональных данных неизвестно. В Android не входили.

## Разметка и проверенные копии

Узлы разрешены по `/dev/block/by-name`. Размер логического сектора 4096
байт во всех семи случаях. В recovery не обнаружены boot_a/b, dtbo_a/b
и super. Единичный boot и отдельный recovery.

| Раздел | Узел | Размер, байт | Действие |
|---|---|---:|---|
| boot | sde49 | 134217728 | полная копия, SHA256 совпал |
| dtbo | sde45 | 33554432 | полная копия, SHA256 совпал |
| vbmeta | sde10 | 131072 | полная копия, SHA256 совпал |
| recovery | sda28 | 67108864 | полная копия, SHA256 совпал |
| system | sde54 | 3758096384 | геометрия, тип ext4 |
| vendor | sde53 | 1610612736 | геометрия, тип ext4 |
| userdata | sda31 | 55373180928 | только геометрия |

Файлы считаны на Mac командой `adb -d exec-out cat` из четырёх фиксированных
путей. Сверены точный размер, SHA256 файла и повторное хеширование
раздела средствами recovery. Каталог с правами 0700 и файлы 0600 на
FileVault находятся вне Git, в приватном каталоге `~/Backups/AltRaphael/` с меткой времени.
Локальные `manifest.json` и `SHA256SUMS` повторно проверяются по
[процедуре возврата](recovery.md). Копии содержат текущие образы,
включая OrangeFox. Резервной копии данных пользователя в этом наборе нет.

## Сверка со стоком

Два имеющихся в соседнем рабочем дереве omaxiaomi9t пакета Xiaomi для
установленной версии **China** сверены по размерам, MD5 каталога и ранее
зафиксированным SHA256. В метаданных OTA указаны `pre-device=raphael`,
`post-build-incremental=V12.5.6.0.RFKCNXM`, SDK 30, патчи 2021-10-01.
Подпись производителя независимо не проверена. Полная прошивка China
на аппарате GLOBAL не согласована и не проверена.

| Пакет или файл Xiaomi | Байты | SHA256 |
|---|---:|---|
| Fastboot TGZ | 4280770461 | `06a6fcf463ce598adfe45a7f7c743bf28bf3b71eeb5e1c9a22aeec0f00c7d0f9` |
| Recovery ZIP | 2867806132 | `11707c8c4c4e0cfd877a82501bdbb8781b67bc3b1c06b5245b8c72a0e518b9bf` |
| boot.img | 134217728 | `a7577d1df492027894a96c27c03331d0d8b73b20c518709f1fead0023c396ca6` |
| dtbo.img | 33554432 | `812c3adf4144ba3a3b6222b92b0d2ad272d073a160ab9d15e75dfef50f7c635f` |
| recovery.img | 67108864 | `4f75a633c527229d5b71603429880a595bbdb1b90ebb2eb5f94f834dd0a2a90d` |
| vbmeta.img | 4096 | `eca67555b90d0cec5ed512f066a724dd59ddf536f3ab345693bb2e5a5141dfc5` |

Повторное чтение обоих архивов подтвердило содержимое извлечённых файлов,
включая `firmware-update/dtbo.img` внутри ZIP. Пары boot и dtbo совпали.
Из четырёх текущих копий полностью совпадает с заводской только dtbo.
Заголовок boot на аппарате и у Xiaomi — Android v1, размер страницы
4096, kernel `0x8000`, tags `0x100`, ramdisk пустой. В OrangeFox непустой
ramdisk имеет адрес `0x01000000`. Размер и MD5 текущего recovery совпали
с релизом OrangeFox R11.1_4. Допустима только проверка загрузки из
памяти по [ADR-0003](adr/0003-boot-and-recovery.md).
