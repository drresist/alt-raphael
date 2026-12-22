# Архивный порт Nura для xiaomi-raphael

Проверено 2026-12-22. Этап 2 даёт исходные данные для сборки и перечень
проверок на телефоне. Результатов запуска ALT на устройстве в этом документе
нет. По [ADR-0004](adr/0004-archived-nura-baseline.md) для работы над ALT
загружать Nura не требуется.

## От рецепта к DTB

[Манифест](../configs/nura-baseline.json) содержит URL и SHA256 проверенных
файлов. Хеши SHA512 для четырёх входов сверены с двумя рецептами. Для
полного архива ядра указан ожидаемый SHA512 из рецепта. Его следует проверить
при получении архива до распаковки. Все ссылки ниже относятся к этим ревизиям.

| Источник | Ревизия и назначение |
|---|---|
| [pmaports](https://gitlab.nura.eco/nura/pmaports/-/tree/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived) | `cfbc1de3c7de56251800d53d20afcf92c313aa12`. Оба рецепта помечены `Archived: unmaintained`. |
| [device-xiaomi-raphael](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/device-xiaomi-raphael/APKBUILD) | 7-r0, MIT по APKBUILD. Входы `deviceinfo`, `kernel-cmdline.conf`, `modules-initfs`. Зависимости от firmware и OpenRC перечислены отдельно. |
| [linux-xiaomi-raphael](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/linux-xiaomi-raphael/APKBUILD) | 6.16.9-r0, GPL-2.0-only по APKBUILD. Входы — архив ядра и [config-xiaomi-raphael.aarch64](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/linux-xiaomi-raphael/config-xiaomi-raphael.aarch64). Дополнительные патчи в рецепте отсутствуют. |
| [qaz6750/linux-downstream](https://github.com/qaz6750/linux-downstream/tree/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31) | `1c2fe67fb1618b04732a1811c7a21d8ad3fabd31`. В [Makefile](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/Makefile#L1-L6) версия 6.16.9. Это downstream по [ADR-0001](adr/0001-downstream-kernel-baseline.md). |

Архивный рецепт копирует конфигурацию pmaports в `out/.config`, сбрасывает
`LDFLAGS` и передаёт `ARCH=arm64`, `O=out`, по умолчанию `CC=gcc`,
`KBUILD_BUILD_VERSION=1-postmarketOS`. Пакет устанавливает `Image.gz` как
`/boot/vmlinuz`, выполняет `modules_install` с `INSTALL_MOD_STRIP=1` и
`dtbs_install`, сохраняет `kernel.release`. В заголовке конфигурации
указаны Linux 6.16.9 и GCC Alpine 15.2.0. В
[raphael_defconfig](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/arch/arm64/configs/raphael_defconfig#L1-L7)
указаны Linux 6.15.2 и GCC 13.3.0. Замена конфигурации pmaports этим файлом
изменит входы сборки. После выбора компилятора ALT нужно сохранить разницу
между исходной и итоговой `.config`, а также фактический `kernel.release`
с учётом `CONFIG_LOCALVERSION="-sm8150"` и `CONFIG_LOCALVERSION_AUTO=y`.

В [Makefile Qualcomm](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/arch/arm64/boot/dts/qcom/Makefile#L275)
цель `sm8150-xiaomi-raphael.dtb` зависит от `CONFIG_ARCH_QCOM=y`.
Исходник [sm8150-xiaomi-raphael.dts](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/arch/arm64/boot/dts/qcom/sm8150-xiaomi-raphael.dts#L1-L49)
под BSD-3-Clause задаёт `model = "Xiaomi Mi 9T Pro"`, совместимые строки
`xiaomi,raphael`, `qcom,sm8150`, `qcom,msm-id = <339 0x20000>` и
`qcom,board-id = <40 0>`. Это признаки для проверки собранного DTB.
Ревизию платы конкретного телефона проверяют отдельно.

## Параметры архивного образа

Значения взяты из [deviceinfo](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/device-xiaomi-raphael/deviceinfo).
В таблице опущен общий префикс `deviceinfo_`.

| Поле | Значение |
|---|---|
| `dtb` | `qcom/sm8150-xiaomi-raphael` |
| `flash_method`, `flash_fastboot_partition_vbmeta` | `fastboot`, `vbmeta` |
| `generate_bootimg`, `header_version`, `append_dtb` | `true`, `0`, `true` |
| `flash_offset_base`, `flash_offset_kernel` | `0x00000000`, `0x00008000` |
| `flash_offset_ramdisk`, `flash_offset_second`, `flash_offset_tags` | `0x00000000`, `0x00000000`, `0x00000100` |
| `flash_pagesize`, `flash_sparse`, `rootfs_image_sector_size` | `4096`, `true`, `4096` |

В [kernel-cmdline.conf](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/device-xiaomi-raphael/kernel-cmdline.conf)
две строки, `console=tty0` и `earlycon=msm_geni_serial,0xa90000`.
Адрес согласуется с [uart2 в sm8150.dtsi](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/arch/arm64/boot/dts/qcom/sm8150.dtsi#L1448-L1456).
Возможность прочитать эту консоль на телефоне требует проверки.
Параметры стокового `boot.img`, доступность `fastboot boot` и необходимость
действий с `dtbo` или `vbmeta` определяются отдельно по
[ADR-0003](adr/0003-boot-and-recovery.md).

## Что проверить при переносе

Все параметры ниже относятся к исходной конфигурации. Имена в скобках
соответствуют записям `files` в [манифесте](../configs/nura-baseline.json).

* **UFS и диагностика.** В DTS включены `ufs_mem_hc` и `ufs_mem_phy`.
  В ядро встроены `SCSI_UFS_QCOM`, `PHY_QCOM_QMP_UFS`, `BLK_DEV_SD`,
  `EXT4_FS`, `SQUASHFS` и `OVERLAY_FS`. DTS описывает `ramoops`
  с `console-size = <0x400000>` и `record-size = <0>`. При включённых
  `PSTORE_RAM` и `PSTORE_CONSOLE` стоит отдельно проверить доступность
  консольного лога после перезагрузки (`dts`, `config`).
* **Модули.** [modules-initfs](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/device-xiaomi-raphael/modules-initfs)
  перечисляет `gpi`, `i2c_qcom_geni`, `goodix_i2c`, `qcom_pmi8998_charger`,
  `qcom_fg`. Поддержка GPI, GENI I²C, GTX8 и FG уже встроена. Для GTX8
  собирается `goodix_ts_i2c.o`, для `CHARGER_QCOM_SMB2` — `qcom_smbx.o`
  (`dma_makefile`, `i2c_makefile`, `touch_makefile`, `goodix_makefile`,
  `power_makefile`). Состав initramfs ALT нужно сверять с `modules.builtin`,
  `modules.dep` и установленными модулями своей сборки.
* **USB.** [Узел DWC3](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/arch/arm64/boot/dts/qcom/sm8150-xiaomi-raphael.dts#L1041-L1053)
  задаёт `peripheral` и `high-speed`. Встроенный `g_ether`
  (`USB_ETH=y`) регистрирует gadget и с архивными настройками выбирает
  EEM и RNDIS. `USB_F_ECM=y` есть, но `USB_CONFIGFS_ECM` выключен
  (`legacy_makefile`, `legacy_kconfig`,
  [ether.c](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/drivers/usb/gadget/legacy/ether.c#L239-L244)).
  Для ECM через configfs потребуется включить эту функцию и исключить
  конкуренцию с `g_ether` за контроллер.
* **Питание.** [pm8150b.dtsi](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/arch/arm64/boot/dts/qcom/pm8150b.dtsi#L110-L128)
  оставляет `pm8150b_charger` выключенным. [DTS платы](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/arch/arm64/boot/dts/qcom/sm8150-xiaomi-raphael.dts#L670-L673)
  включает измеритель `pm8150b_fg`. По одному показанию заряда нельзя
  подтвердить работу зарядки. Параметры PMIC не менялись.
* **Экран и сенсор.** Для панели `ss,ea8076-global` с режимом 1080×2340
  включён `DRM_PANEL_SS_EA8076_GLOBAL` (`panel`). Для `goodix,gt9889`
  [DTS](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/arch/arm64/boot/dts/qcom/sm8150-xiaomi-raphael.dts#L513-L550)
  указывает `goodix_gt9886_cfg_f11.bin`. Встроенный драйвер запрашивает
  конфигурацию до регистрации устройства ввода и передаёт её контроллеру
  (`goodix_config`, строки 161–252 и 486–529, `goodix_i2c`, строки 1440–1458).
  Для теста сенсора нужно проверить происхождение, совместимость и доступность
  этого файла на ранней стадии загрузки.

**Риск записи в контроллер Goodix даже при временной загрузке.**
В архиве включён `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y`.
При инициализации [драйвер обновления](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/drivers/input/touchscreen/goodix_driver_gt9886/goodix_gtx8_update.c#L1244-L1295)
запускает поток, который по умолчанию запрашивает `goodix_gt9886_fw_f11.bin`.
Если файл доступен, после разбора и проверки возможна запись прошивки.
Сравнение версий допускает любое различие VID при совпадающем PID
(`goodix_core`, `goodix_update`, строки 276–307, 832–886, 947–999 и
1345–1374). Для диагностики исключить опцию обновления и сам файл прошивки,
проверить итоговую конфигурацию и состав образа. Файл `*_cfg_*` имеет
другое назначение. Ни один файл Goodix в репозиторий не добавлен.

## Статусы из Nura Wiki, WIP

[Страница устройства](<https://wiki.nura.eco/index.php?title=Xiaomi_Mi_9T_Pro_/_Redmi_K20_Pro_(xiaomi-raphael)&oldid=112036>),
ревизия 112036 от 2026-11-24, проверена 2026-12-22 вместе с
[текстом шаблона](<https://wiki.nura.eco/wiki/Xiaomi_Mi_9T_Pro_/_Redmi_K20_Pro_(xiaomi-raphael)?action=raw>).
Статусы предварительны и относятся к Nura. Вики помечает порт как архивный,
предупреждает о ручной сборке ядра и содержит противоречивые сведения.

| По вики | Компоненты |
|---|---|
| Заявлена работа | Загрузка, прошивка через pmbootstrap, UFS, USB-сеть, OTG, экран, сенсор, 3D, Xwayland, Bluetooth, батарея, датчик освещения, вспышка |
| Частично | Wi-Fi, мобильные данные, вибрация |
| Не работает | Звук. Для камеры в таблице стоит `N`, в тексте указано отсутствие теста. |
| Нет результата | GPS, NFC, звонки, SMS, FDE, акселерометр, магнитометр, датчик приближения |

Поле `pmoskernel` содержит слово «Mainline», хотя таблица указывает
`Mainline=no`. Для сборки принята ревизия из APKBUILD. Режим USB в DTS
требует перепроверить заявление об OTG. Вики также сообщает об ограничении
скорости Wi-Fi 5 ГГц и сбоях загрузки firmware из pmaports. Рекомендации
страницы о стирании `dtbo` и удалении регуляторной базы Wi-Fi в процедуру
ALT не включены.

Nura использует Alpine и OpenRC. Для ALT p11 нужны собственные rootfs,
initramfs и пакеты RPM для системы с systemd. Архивные загрузочные скрипты
и проприетарная firmware не переносятся автоматически. Аппаратные результаты
ALT фиксируются в [матрице](hardware-support.md) только по логам.
