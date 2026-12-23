# Журнал источников и снимок версий

Снимок от 2026-12-22, дополнен 2026-12-23. Это живой журнал: перед
использованием факта нужно проверить, не изменился ли источник, и
обновить строку. В таблице фиксируются именно те ревизии/коммиты, на
которые опирались решения.

## Как пополнять

Для каждого источника указывать: что именно из него взято, URL, ветку или
тег, commit/oldid, дату обращения, лицензию и, для скачанных архивов, SHA256.
Для wiki-статусов отдельно отмечать, что страница помечена WIP и не является
результатом нашего теста. Секреты, серийники, IMEI и полные дампы устройства
сюда не попадают.

## Ключевые источники

| ID | Источник | Что взято | Ревизия и дата | Лицензия |
|---|---|---|---|---|
| S00 | [Исходная ревизия плана](archive/ROADMAP-v1.md) | ROADMAP до разбора; SHA256 `e610734f34c28ec8c2d4e6a3414e68135d7a22129f253666c7b96dd050254fa5` | 2026-12-22, 549 строк | GPL-2.0-or-later с ревизии 2 |
| S01 | [Nura Wiki: Xiaomi Mi 9T Pro / Redmi K20 Pro](<https://wiki.nura.eco/wiki/Xiaomi_Mi_9T_Pro_/_Redmi_K20_Pro_(xiaomi-raphael)>) | Поле `category=archived`, WIP, предварительные статусы железа, заметки про `dtbo` и firmware | oldid 112036, последняя правка 2026-11-24 | CC BY-SA 4.0 |
| S02 | [Nura pmaports, `device/archived`](https://gitlab.nura.eco/nura/pmaports/-/tree/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived) | Архивный снимок пакетов raphael; коммит архивации `cfbc1de3c7de56251800d53d20afcf92c313aa12` | 2026-06-22; main на 2026-12-22: `d233b3ce83bd9e2c40129172535b23308786b9b1` | GPL-3.0 (LICENSE репозитория) |
| S03 | [deviceinfo](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/device-xiaomi-raphael/deviceinfo) | fastboot, header v0, `append_dtb`, offsets, page size 4096, `rootfs_image_sector_size=4096`, sparse, vbmeta | тот же архивный коммит | см. S02 |
| S04 | [linux-xiaomi-raphael APKBUILD](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/linux-xiaomi-raphael/APKBUILD) | Версия 6.16.9; `_repository=linux-downstream`; commit `1c2fe67fb1618b04732a1811c7a21d8ad3fabd31` | тот же архивный коммит | см. S02; ядро — GPL-2.0 |
| S05 | [config-xiaomi-raphael.aarch64](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/linux-xiaomi-raphael/config-xiaomi-raphael.aarch64) | Исходная конфигурация ядра downstream 6.16.9 | тот же архивный коммит | см. S02 |
| S06 | [kernel-cmdline.conf](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/device-xiaomi-raphael/kernel-cmdline.conf) | `console=tty0`, `earlycon=msm_geni_serial,0xa90000` как данные baseline для проверки | тот же архивный коммит | см. S02 |
| S07 | [Страница raphael, старая wiki postmarketOS](https://wiki.postmarketos.org/wiki/Xiaomi_Mi_9T_Pro_/_Redmi_K20_Pro_\(xiaomi-raphael\)) | Проверка, что старые ссылки теперь ведут на Nura Wiki | перенаправление, 2026-12-22 | — |
| S08 | [PATCH v2 0/3: Add Xiaomi Redmi K20 Pro (Raphael)](https://lore.kernel.org/linux-devicetree/i6ifiolpf6uthh5cd2mfim4m3gfb6ljt4ozp4obbhv5iuekzkk@loegdnqjtpsr/T/) | Серия mainline DTS, её состав и замечания ревью | message-id от 2025-11-04 | публичный архив; патчи для Linux — GPL-2.0 |
| S09 | [Linux master, `qcom.yaml`](https://raw.githubusercontent.com/torvalds/linux/c912c0c963de8cfd561de2f7711a06eb3a623f6c/Documentation/devicetree/bindings/arm/qcom.yaml), [список dts на том же commit](https://api.github.com/repos/torvalds/linux/contents/arch/arm64/boot/dts/qcom?ref=c912c0c963de8cfd561de2f7711a06eb3a623f6c) | В `torvalds/master` нет `sm8150-xiaomi-raphael.dts` и `xiaomi,raphael` в qcom.yaml | master commit `c912c0c963de8cfd561de2f7711a06eb3a623f6c`, 2026-12-22 | GPL-2.0 (Linux) |
| S10 | [ALT Mobile Wiki](https://altmobile.org/wiki/) | p11/11.0, Phosh 0.49.0, `mkimage-profiles`, запрет кросс-компиляции образов, список поддерживаемых устройств, дефолтные пароли | прочитано 2026-12-22 | MIT (сайт/wiki) |
| S11 | [Альт Мобильный 11.0 — первый стабильный релиз](https://altmobile.org/notes/11/alt-mobile-11.0/) | Ветка p11, Phosh 0.49.0, состав и предупреждения релиза; на дату проверки также доступен 11.0.1 | прочитано 2026-12-22 | MIT (сайт/wiki) |
| S12 | [Nura Wiki: Unlocking Bootloaders](https://wiki.nura.eco/wiki/Unlocking_Bootloaders) | Xiaomi: привязка аккаунта, ожидание, стирание userdata | oldid 107886, правка 2026-09-27 | CC BY-SA 4.0 |
| S13 | [Nura Wiki: Porting to a new device](https://wiki.nura.eco/wiki/Porting_to_a_new_device) | Разделение downstream/mainline, устройство пакетов, требования к Nura-порту | правка 2026-10-07, прочитано 2026-12-22 | CC BY-SA 4.0 |
| S14 | [Nura docs: Device categorization](https://gitlab.nura.eco/nura/docs.nura.eco/-/blob/ac96b431724873986607d8caac970aae20c6836a/docs/policies-and-processes/development/device-categorization.md) | Archived-порты не показываются в `pmbootstrap init`, но могут быть выбраны вручную по codename с предупреждением | commit `ac96b431724873986607d8caac970aae20c6836a`, прочитано 2026-12-22 | не проверялась |
| S15 | [mkimage-profiles](https://altlinux.space/mkimage-profiles/mkimage-profiles) | Метапрофиль ALT: цель `vm/alt-mobile-phosh-def.img.xz`, ветка `next`, commit `84450a369c5b9f1d92618409ad1689da63fa3185`; ветки `p11` в репозитории нет | commit 2026-03-18; `next` HEAD `c00127491161e5b7d55bf1e4d3982159d98a2b7a` на 2026-12-18; проверено 2026-12-22 | GPL-2.0-or-later (COPYING) |
| S16 | [ALT Mobile 11.0, образы aarch64](https://ftp.altlinux.org/pub/distributions/ALTLinux/p11/images/mobile/aarch64/) | `alt-mobile-phosh-def-11.0-aarch64.img.xz` (1756102804 байт), официальный `B2SUM` и вычисленный SHA256 `89b414820b6e3e5dfee464464af2816abe177bff0ae780733bfd6e7b22c858cf` | файл 2026-03-21 12:52 UTC; проверено 2026-12-22 | не проверялась (в образе пакеты разных лицензий) |
| S17 | [ALT p11 cloud, aarch64](https://ftp.altlinux.org/pub/distributions/ALTLinux/p11/images/cloud/aarch64/) | `alt-p11-cloud-aarch64.qcow2` (628424704 байт) и `SHA256SUMS`; SHA256 `a9bfdf392cea5f60be6c0eb2335e3f19546fff67096448e172447cc1e527a73e` | файл 2026-10-14; проверено 2026-12-22 | не проверялась |
| S18 | [ALT p11, архивный срез 2026-03-21](https://ftp.altlinux.org/pub/distributions/archive/p11/date/2026/03/21/) | Срез пакетов p11 для воспроизведения 11.0; индексы `aarch64/base/pkglist.classic.xz` и `noarch/base/pkglist.classic.xz` и их SHA256 — в `docs/build-environment.md` | индексы 2026-03-20; проверено 2026-12-22 | — |
| S19 | [Архив Сизифа](https://www.altlinux.org/%D0%90%D1%80%D1%85%D0%B8%D0%B2_%D0%A1%D0%B8%D0%B7%D0%B8%D1%84%D0%B0) | Формат `sources.list` для датированных архивных срезов p11 | прочитано 2026-12-22 | CC-BY-SA-3.0 |
| S20 | [gcc-aarch64-linux-gnu 13.2.1-alt1 (p11, x86_64)](https://beta.packages.altlinux.org/en/p11/binary/gcc-aarch64-linux-gnu/x86_64/) | Версия кросс-компилятора и наличие `binutils-aarch64-linux-gnu` 2.41-alt1 в x86_64-срезе 2026-03-21 | карточка на 2026-12-22 | LGPL/GPL с GCC-exception (см. страницу) |
| S21 | [ALT Platform 11.0: монтирование ФС внутри hasher](https://docs.altlinux.org/ru-RU/platform/11.0/html-single/alt-platform/) | Для сборки нужен `allowed_mountpoints=/proc` в `/etc/hasher-priv/system` | прочитано 2026-12-22 | см. сайт документации |
| S22 | [device-xiaomi-raphael APKBUILD](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/device-xiaomi-raphael/APKBUILD), [modules-initfs](https://gitlab.nura.eco/nura/pmaports/-/raw/cfbc1de3c7de56251800d53d20afcf92c313aa12/device/archived/device-xiaomi-raphael/modules-initfs) | Зависимости 7-r0, SHA512 входов, кандидаты для initramfs | S02, проверено 2026-12-22 | MIT по APKBUILD, лицензии firmware отдельно |
| S23 | [linux-downstream](https://github.com/qaz6750/linux-downstream/tree/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31), [DTS](https://github.com/qaz6750/linux-downstream/blob/1c2fe67fb1618b04732a1811c7a21d8ad3fabd31/arch/arm64/boot/dts/qcom/sm8150-xiaomi-raphael.dts) | Версия, сборка DTB, USB, зарядка и Goodix. [Пути и SHA256](../configs/nura-baseline.json), [разбор](nura-baseline.md) | 1c2fe67fb1618b04732a1811c7a21d8ad3fabd31, проверено 2026-12-22 | Linux GPL-2.0-only, DTS и проверенные DTSI BSD-3-Clause |
| S24 | [Fastboot TGZ Xiaomi](https://bn.d.miui.com/V12.5.6.0.RFKCNXM/raphael_images_V12.5.6.0.RFKCNXM_20211025.0000.00_11.0_cn_b9074ff524.tgz), [Recovery ZIP Xiaomi](https://cdnorg.d.miui.com/V12.5.6.0.RFKCNXM/miui_RAPHAEL_V12.5.6.0.RFKCNXM_f5fe3b4a6f_11.0.zip), [каталог](https://xmfirmwareupdater.com/miui/raphael/stable/V12.5.6.0.RFKCNXM/) | Сток China, файлы и [SHA256](device-info.md), MD5 TGZ `b9074ff524bd88d55f97630bae366428`, ZIP `f5fe3b4a6f5cc947e08cc5af6db81b0d` | V12.5.6.0.RFKCNXM, проверка локальных архивов 2026-12-22 | проприетарные компоненты, локально |
| S25 | [OrangeFox для raphael](https://orangefox.download/release/620177b16a44bc7384192986), [foxstart.sh](https://gitlab.com/OrangeFox/vendor/recovery/-/blob/e367fbbb32961efa4b2279adc70375353eaf2670/FoxExtras/sbin/foxstart.sh#L163-280) | R11.1_4, MD5 recovery.img `86aa89bd7030812b283ac14f2bc59e56`, переменные orangefox.cfg. Ревизия скрипта близка по времени к релизу, связь с бинарником не доказана | 2022-02-07, скрипт e367fbb…, проверено 2026-12-22 | условия распространения образа не проверены |
| S26 | [LineageOS raphael](https://github.com/LineageOS/lineage_wiki/blob/f5ad0c6d0a922bf754314c53bc68cb2fc8b32a3d/_data/devices/raphael_variant1.yml), [инструкция](https://lineageos.github.io/lineage_wiki/devices/raphael/install/variant1/) | Варианты региона модели Mi 9T Pro, вход в recovery и fastboot кнопками | f5ad0c6d0a922bf754314c53bc68cb2fc8b32a3d, проверено 2026-12-22 | CC BY-SA 3.0 |
| S27 | [Android boot header](https://source.android.com/docs/core/architecture/bootloader/boot-image-header), [таблица DTBO](https://source.android.com/docs/core/architecture/dto/partitions) | Проверка полей v1 и DTBO v0 | прочитано 2026-12-22 | CC BY 4.0, примеры Apache-2.0 |
| S28 | [adb](https://android.googlesource.com/platform/packages/modules/adb/+/refs/heads/main/docs/user/adb.1.md), [fastboot](https://android.googlesource.com/platform/system/core/+/refs/heads/main/fastboot/README.md) | Выбор транспорта, режим bootloader, чтение переменных и загрузка из памяти | main, прочитано 2026-12-22, локальные platform-tools 37.0.1-15733141 | AOSP, лицензии отдельных файлов |
| S29 | [omaxiaomi9t](https://github.com/drresist/omaxiaomi9t) | Локальный Git-объект, `device/raphael/{NOTES,BUILD}.md`, baseline.txt, boot.py, image.py, shim.S и профиль UDC. Локальные out/stock, out/raphael-udc и out/trials/udc, доступность SHA на сервере не предполагается | 502241359027a11fd5a020a2d6d5809f8b61a11e, 2026-12-22 | shim MIT, конфигурации GPL-2.0-only, заводские данные отдельно |
| S30 | [AOSP init](https://android.googlesource.com/platform/system/core/+/f269312466621dcb636225fc4c80eb636649a3ee/init/builtins.cpp) | Путь запроса recovery при ошибке enablefilecrypto, причина ошибки не установлена | f269312466621dcb636225fc4c80eb636649a3ee, проверено 2026-12-22 | Apache-2.0 |
| S31 | [Обезличенный отчёт](reports/stage-3.md), [диагностика](../scripts/device_info.py) | Прямые измерения OrangeFox, fastboot, CDC ACM и возврат. Суммы логов в отчёте | 2026-12-22 18:02–18:04 UTC | собственные наблюдения |
| S32 | Стоковый `images/boot.img` из Fastboot TGZ V12.5.6.0.RFKCNXM (S24), [TGZ](https://bn.d.miui.com/V12.5.6.0.RFKCNXM/raphael_images_V12.5.6.0.RFKCNXM_20211025.0000.00_11.0_cn_b9074ff524.tgz) | Встроенный `goodix_gt9886_cfg_f11.bin` (в `/vendor/firmware` его нет): boot v1, page 4096, kernel_size 43958745, ramdisk_size 0, `UNCOMPRESSED_IMG`; cfg на offset 25629332 (file offset 25633428), 1730 байт, checksum `0xc7`, 2 пакета `normandy` `cfg_type=1` `pid=9886` `sensor_id=1/0` по 855 байт. SHA256 boot `a7577d1df492027894a96c27c03331d0d8b73b20c518709f1fead0023c396ca6`, cfg `fb574709bfab642c134bcaa9c76edd3b01b91a5daeef90f04a5c730d09f057c7`. Извлечение: `artifacts/stage8/tools/extract_stock_cfg.py` (детерминировано 2×) → `artifacts/stage8/firmware/goodix_gt9886_cfg_f11.bin` | TGZ SHA256 `06a6fcf463ce598adfe45a7f7c743bf28bf3b71eeb5e1c9a22aeec0f00c7d0f9`; проверено 2026-12-23 | проприетарные компоненты, локально |
| S33 | Тот же стоковый `images/boot.img` (S32) | Appended FDT #0 (499823 байта) — factory `base-0.dtb` для SM8150 v2, SHA256 `2a1ec87b98bf1c63f6f0a0fc3c5755b5503a701fb3b69184613069bb06d58db4`; восстановлен в `artifacts/stage8/firmware/base-0.dtb` (ранее в Git/на диске не хранился) | проверено 2026-12-23 | проприетарные компоненты, локально |
| S34 | [Xiaomi_Kernel_OpenSource, raphael-p-oss](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/663db50e195a8a54c8565ac4ab0c6d9ba7d80db0), [GengWei1997/firmware-xiaomi-raphael](https://github.com/GengWei1997/firmware-xiaomi-raphael/tree/137fd064), [dabao1955/pmos_firmware_xiaomi_raphael](https://github.com/dabao1955/pmos_firmware_xiaomi_raphael/tree/cf9d303a) | Публичные альтернативы cfg для сравнения, **не использованы**: OSS `.ihex` декодируется в 1730 байт SHA256 `35f340a82045519f58372bb3d441173c496128e01b7d43faea753d6a53602992` (совпадает с GengWei1997), отличается от стокового 33 байтами; dabao1955 — 1830 байт SHA256 `a5d7ab4a4e732aa643a6abc8c2d6735ee632d89caf0f5d75f7951c635bedc6a6`, происхождение не подтверждено (`pmaports` `firmware-xiaomi-raphael` тянет именно его). Используется стоковый `fb5747…` | commit `663db50e195a8a54c8565ac4ab0c6d9ba7d80db0`, `137fd064…`, `cf9d303a…`; проверено 2026-12-23 | GPL-2.0 (OSS), лицензии остальных не проверялись |

| S35 | [SMB5 v4 1/2](https://lkml.iu.edu/2608.2/07900.html), [SMB5 v4 2/2](https://lkml.iu.edu/2608.2/07902.html) (Robin Snyders / Casey Connolly) | Upstream-серия SMB5: убраны записи Type-C/VBUS из SMB5 init, порядок USBIN probe, ICL 500 мА, `ICL_STATUS` SMB5 `0x108`, без `*16`, шаги float/fast, charge status. Локально применяется как `kernel/patches/0003-qcom-smbx-backport-smb5-upstream.patch`; на 2026-12-23 в mainline `linux` master SMB5 ещё нет | v4 — август 2026 (проверено 2026-12-23); v3 — 2026-08-13; v2 — 2026-08-12 | публичный архив; патчи для Linux — GPL-2.0 |
| S36 | Регистры SMB5 и локальный патч `kernel/patches/0004-qcom-smbx-smb5-usbin-fixes.patch` | `USBIN_LOAD_CFG 0x65→0x365` (запись шла в `0x1065`) и явный сброс `SUSPEND_ON_COLLAPSE_USBIN_BIT` (bit7) в маске AICL-опций: на test5/test6 `110b=52`, `1380=d4`, на test7 `110b=95`, `1380=54`, зарядка пошла; далее подтверждена на длительном окне с хабом (capacity 53→55). Патч локальный, в upstream не входит; применяется поверх S35 | дата 2026-12-23, проверено регистрами test5–test7 и `diagnostics-charge-hub/` | собственные наблюдения; производный от Linux GPL-2.0 |
| S37 | Локальный патч `kernel/patches/0005-goodix-ts-stability.patch` | Goodix GT9886: `pmx_ts_active` вместо `default`, `msleep(300)` в power-on, 3 retry cfg/hw init, `ts_err` → `pr_err`, фикс формата `ts_err`. Ядро `Image-goodix` SHA256 `99e2e85d57c4e927242e1c55e0fbb1dfff9f299ad970bf9d3c4404b49cb927ad`; test8 A — холодный touch fail (`r:-22`, doze disable FAILED). В upstream не отправлялся | 2026-12-23; проверено `coldstart8/A/08-touch.txt` | собственные наблюдения; производный от Linux GPL-2.0 |
| S38 | Локальный патч `kernel/patches/0006-goodix-ts-power-sequence.patch` | Goodix GT9886: `devm_gpio_request` для 54/98/100/122, reset low при включении rail, `vdd`→`avdd` 10/5 мс, 300 мс power-on, reset 10 мс low → 100 мс high, power-off settle, retry через power-cycle, проверка rc doze. Ядро `Image-goodix2` SHA256 `b175fd34d20e78c99dfc43606c5504208f4086ecad211208797899d271226187`; test9 A fail, test10 A ok (с DTB S40), test10 B fail. В upstream не отправлялся | 2026-12-23; проверено `coldstart9/A/08-touch.txt`, `coldstart10/A`, `coldstart10/B/08-touch.txt` | собственные наблюдения; производный от Linux GPL-2.0 |
| S39 | Локальный патч `kernel/patches/0007-goodix-ts-robust-init.patch` | Goodix GT9886: паузы 50/20/50 мс, reset 20/300 мс, retry 6 с backoff 200–1000 мс, опрос PID 10×50 мс. Ядро `Image-goodix3` SHA256 `4c68e883bda2a20706d1697dfce2aa429bf3e0453e4eea4031b6163995da4b03`; test11 A — холодный touch fail (`IC not ready after 10 polls (500 ms)` ×6, `r:-11`, doze disable FAILED, gpio122 low); проблему не вылечил. В upstream не отправлялся | 2026-12-23; проверено `coldstart11/A/08-touch.txt` | собственные наблюдения; производный от Linux GPL-2.0 |
| S40 | Оверлей `&tp_active` в [kernel/raphael-p0.dts](../kernel/raphael-p0.dts) | `pins = "gpio122", "gpio54", "gpio98", "gpio100";` — исправляет mux 98/100 (test9: `UNCLAIMED`; test10 A: pin 54/98/100/122 → `0-005d`), DTB SHA256 `798f59e3a71c96259351ef4a26b6bd870b2f442dc1c263d40a283596a4f4d3e6` (test10/test11). Позже оверлей откачен к стоковому (только `gpio122`/`gpio54`), DTB `915e0824…` (test12); `798f59e3…` — `raphael-p0.dtb.prev4`. Локальное изменение DTS, в upstream не отправлялось | 2026-12-23; проверено `coldstart9/A/08-touch.txt:99-105`, `coldstart10/A/08-touch.txt`; откат — test12 | собственные наблюдения; DTS — BSD-3-Clause/GPL-2.0 |
| S41 | Стоковый OrangeFox recovery R11.1_4 (локальный backup `recovery.img`) и его dmesg `artifacts/stage8/recovery-dmesg/` | В том же случае (IC не готов/doze) recovery запускает Goodix firmware update: `get reg and cfg from cfg_bin FAILED, update fw then retry`, `Firmware needs to be updated`, `goodix_load_isp`, flash subsystem 1…10, `Firmware update successfully`, `PID:9886, VID:0x03 0x04 0x02 0x27` (`dmesg.txt:1368,1379,1457,1477,1507,1508-1679,1685,1768`). Стоковый `goodix_gt9886_fw_f11.bin` извлечён из `.rodata` kernel recovery (offset 21732340; проверено чтением backup): 88320 Б, SHA256 `aa09641ea29d090d4a726eced20d0c206ae5f5a13ef98335353bbf50c6744d36`, VID `03 04 02 27`, checksum `0x2c5c`; хранится `artifacts/stage8/firmware/goodix_gt9886_fw_f11.stock.bin` (вне Git). Используется в initramfs `ea6e8b3f…` | 2026-12-23; проверено чтением backup и `test12/` | проприетарные компоненты, локально |
| S42 | [Xiaomi_Kernel_OpenSource, raphael-p-oss](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/663db50e195a8a54c8565ac4ab0c6d9ba7d80db0) | Публичная альтернатива fw (ihex), **не использована**: VID 13, SHA256 `06c5188ed7acbc2daf672e701832de6eda5fce8f0eb651ae80bb83af75677e09` (локальная копия `artifacts/stage8/firmware/goodix_gt9886_fw_f11.bin`). Для cfg использована та же ревизия (S34) | commit `663db50e195a8a54c8565ac4ab0c6d9ba7d80db0`; проверено 2026-12-23 | GPL-2.0 (OSS) |
| S43 | Стоковый MIUI TGZ V12.5.6.0.RFKCNXM (S24/S32) | Стоковая альтернатива fw из TGZ, **не использована**: VID 23, SHA256 `e33a660d…`; выбран стоковый `aa0964…` (VID `03 04 02 27`) из recovery (S41) | проверено 2026-12-23 | проприетарные компоненты, локально |
| S44 | [full.config](../kernel/config/full.config), [configs/stage4.json](../configs/stage4.json), [0007-goodix-ts-robust-init.patch](../kernel/patches/0007-goodix-ts-robust-init.patch), [raphael-p0.dts](../kernel/raphael-p0.dts) | Решение холодной нестабильности Goodix: `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y` (full.config SHA256 `37dae74bcbc0fd255d60e959f1e36ffdf9dbdbf37d596b47190aff2acef9b819`, `configs/stage4.json` обновлён; `olddefconfig` даёт `UPDATE=y`, собирается `goodix_gtx8_update.o`, `build-goodix4.log:57,153`, `RC=0`); в `0007` при `UPDATE=y` `GOODIX_CFG_RETRY_TIMES=1` (SHA256 `55fa0ce30303726e2ccfddc35b5a0751f4c4ea1cafd54040cda7d8c4fe3c61ca`); `&tp_active` откачен (DTB `915e0824…`); initramfs `ea6e8b3f…` (cfg+fw); образ test12 `ce4f284c…`. Результат: cold A/B/C 3/3 SSH и `input3` 3/3, `touch-warm` — физическое касание; статус touchscreen `pass` | 2026-12-23; проверено `test12/`, `test12/B|C/`, `test12/touch-warm/` | собственные наблюдения; производный от Linux GPL-2.0 |
| S45 | Официальный образ ALT Mobile 11.0 `alt-mobile-phosh-def-11.0-aarch64.img.xz` (S16), профиль `def` (S15); артефакт сборки этапа 1 `artifacts/stage1/built/alt-mobile-phosh-def-20261222-aarch64.img` | Основа rootfs этапа 9: 9.26 GiB raw, MBR p1 EFI + p2 ext4 9.0 GiB, 1716 пакетов, Phosh 0.49/Phoc 0.49/Phrog/greetd/Stevia/PipeWire/Mesa/NetworkManager/sshd. Адаптация in-place (hdiutil/debugfs/tune2fs): метка `ALT-RAPHAEL`, пользователь `raphael` UID 1000, SSH-ключ, `ttyGS0`, NM `usb0` unmanaged, Goodix cfg/fw, модули `6.16.9-alt-raphael`, phosh software drop-in. Эталон `.img.xz` SHA256 `7636f831328e5058894ed7e58851feb12891183a04806b005a40cac4016809c8` не изменялся; raw SHA256 до `226506249234709b057110ce8bca4b6016d2e9df1e665b4d8031b2f64b96a5cf`, после `775848c1b205c4a37ce4cc22a3217035bc1e4edb9f486402ac23e96be2c84481` | сборка этапа 1 от 2026-12-22; адаптация 2026-12-23; `artifacts/stage9/rootfs-changes.txt`, `e2fsck.txt` | пакеты разных лицензий (см. S16); собственные изменения — по лицензии репозитория |
| S46 | Локальные логи этапа 9 (`artifacts/stage9/`), [reports/stage-9.md](reports/stage-9.md), [hardware-support.md](hardware-support.md) | rootfs-on-UFS (запись только `/dev/sda31`, SHA256 p2 `2a24dcb6…` совпал), `boot.img` `ea2ab4c3…`, root-search initramfs `ce8fe378…`; Phosh 3/3 (`62e4755d…`, `99c3c6d3…`, `771a8c47…`; повтор `dbf5c510…`), DRM 1080×2340 pixman, touch 4 угла/жесты, Stevia, яркость `partial` (`Failed to set gamma for DSI-1`), P0 без деградации; открыты cmdline `root=` (fallback нашёл sda31) и аномалии самовыхода boot1/test5 | 2026-12-23; `artifacts/stage9/cycle/`, `sessions/B|C/`, `ui-tests*` | собственные наблюдения; ядро — GPL-2.0 |
| S47 | Upstream-коммит `99b2c531e0e797119ae1b9195a8764ee98b00e65` (Bluetooth: btqca: fix WCN3998 ROM version calculation) и локальный бэкпорт [0008-bluetooth-btqca-fix-wcn3998-rom-version.patch](../kernel/patches/0008-bluetooth-btqca-fix-wcn3998-rom-version.patch) | Для `QCA_WCN3998` `rom_ver = ((soc_ver & 0x0000f000) >> 7) | (soc_ver & 0xf)` → `qca/crbtfw21.tlv` вместо `crbtfw01.tlv`; в mainline на 2026-12-23 нет. `btqca.ko` пересобран в QEMU-госте (`artifacts/stage11/kernel/build-btqca.log`, 41192 Б, SHA256 `4db305b32dbc6f6152e4156996457e317e478d305f31e80fc267ddc0a7773a5a`); URL upstream-коммита в шапке патча не зафиксирован | 2026-12-23; проверено `build-btqca.log`, `guest-after.txt` | бэкпорт производный от Linux GPL-2.0 |
| S48 | [linux-msm/tqftpserv](https://github.com/linux-msm/tqftpserv), tag v1.2 commit `b6bb92d40cfffe28621abcf7bfaa6d99beea46cb` | Поддержка `/readonly/vendor/firmware/...` (коммит `e3533ef11513b48cd39387a8fa37f636e4f4b4e3`); собран в ALT p11 builder guest (meson 1.9.1, ninja 1.12.2, gcc 13.2.1): `/usr/bin/tqftpserv` 68072 Б, SHA256 `f360cffa514c4bc85af23ebb590614f72ac16e9023e6a4a17f6f5ef482b852cf`; заменяет ALT 1.1.1, который отвергал `/readonly` (`invalid path ... rejecting`). Запись — `artifacts/stage12/rootfs-update2/MANIFEST.txt`, `artifacts/stage12/live2/` | v1.2, сборка и проверка 2026-12-23 | GPL-2.0 (linux-msm) |
| S49 | [linux-firmware, `ath10k/WCN3990/hw1.0/board-2.bin`](https://git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git/plain/ath10k/WCN3990/hw1.0/board-2.bin) | `board-2.bin` 893528 Б, SHA256 `c49d2f1894de6edc0ab0c8c9a17ca0328703747c49b6e9428f1de501c2c02c1d`; запись `bus=snoc,qmi-board-id=ff,qmi-chip-id=30224,variant=Xiaomi_raphael`, blob 26328 Б SHA256 `88b7167f123d869d9985c1162acf5d60e61926d19dd7b5a87e2d5773db295367` побайтно совпадает со стоковым `BD_F11GL.BIN` из `NON-HLOS.bin` (S24). Установлен raw, `board-2.bin.xz` → `.xz.bak` (`artifacts/stage13/rootfs-update3/MANIFEST.txt`, `artifacts/stage13/live/02-board2.txt`) | скачан 2026-12-23; проверено `cmp` с стоковым `BD_F11GL.BIN` | linux-firmware (binary redistributable); сток — проприетарный, локально |
| S50 | [ALT p11, ветка `branch/aarch64/RPMS.classic`](http://ftp.altlinux.org/pub/distributions/ALTLinux/p11/branch/aarch64/RPMS.classic/) | Пакеты `rmtfs` 1.2-alt1 (`9e9270be…`), `pd-mapper` 1.1-alt1 (`1230f560…`), `tqftpserv` 1.1.1-alt1 (`a397b2db…`), `libqrtr1` 1.2-alt1 (`cbcc6065…`); исходные RPM — `artifacts/stage12/rpms/`; изначально поставлены stage12, `tqftpserv` позже заменён на v1.2 (S48); `pd-mapper.service` отключён (`inactive/disabled`, в ядре `qcom_pd_mapper`) | скачано 2026-12-23; `artifacts/stage12/rootfs-update/MANIFEST.txt`, `artifacts/stage12/live/` | пакеты ALT (разные лицензии); исходники linux-msm — GPL-2.0 |
| S51 | Стоковый V12.5.6.0.RFKCNXM (S24): `NON-HLOS.bin` SHA256 `7a3183eb7840629154e34585b04bd7b16dc760c76894b3a53768228dd3c3aa77`; `BTFM.bin`; `vendor.raw` | Извлечены: GPU `a640_gmu.bin` (`3ff0c027…`) и `a640_zap.*`; ADSP `adsp.mbn` + `b00..b13`; MPSS `modem.mbn` (`912a5258…`) + `b00..b31` без `b16`/`b21` (BSS, `p_filesz=0`); WLAN `wlanmdsp.mbn` 4054436 Б SHA256 `be4a444f3c3261e3785edc14c2fe549e2bb0ba8008f20434d4087ab1ef1dc208`; Bluetooth `crbtfw21.tlv` (`46a09f53…`, 229812 Б), `qca/raphael/crnv21.bin` (`148255b1…`, 4710 Б); BDF `BD_F11GL.BIN` 26328 Б SHA256 `88b7167f123d869d9985c1162acf5d60e61926d19dd7b5a87e2d5773db295367` (== blob `Xiaomi_raphael` в S49). Манифесты: `artifacts/stage10/rootfs-firmware/MANIFEST.txt`, `artifacts/stage11/rootfs-update/MANIFEST.txt`, `artifacts/stage12/rootfs-update2/MANIFEST.txt`, `artifacts/stage13/firmware/BD_F11GL.BIN.stock` | извлечение и проверка 2026-12-23 | проприетарные компоненты, локально |
| S52 | Внешние кейсы BDF/WCN3990 (справочно, **не использованы** как доказательство): [gts6l-mainline-linux WIFI.md](https://github.com/Bentlybro/gts6l-mainline-linux/blob/master/docs/WIFI.md), [guacamole_nura](https://github.com/emilyastranova/guacamole_nura), [cheip-os LG mh2lm](https://github.com/cheipstudio-cmyk/cheip-os/blob/main/devices/lg-mh2lm/README.md), [howtocuddle/xiaomi_raphael](https://github.com/howtocuddle/xiaomi_raphael) | Сравнение подходов: generic `board-2.bin` без device-variant даёт неверный BDF и WLFW/WCSS-ошибки; рабочие порты используют BDF устройства или variant + `/readonly` tqftpserv. Наши ссылки/даты — 2026-12-23; сторонние репозитории не проверялись на лицензии | доступ 2026-12-23 | не проверялись; для сравнения |
| S53 | Локальные логи этапов 10–13 (`artifacts/stage10..13/`), [reports/stage-10.md](reports/stage-10.md), [hardware-support.md](hardware-support.md) | P1: `kernel/raphael-p1.dts` (DTB `447c52cf…` → `8a706c48…` → `6a4333ee…` → `0ef87aa1…`), `boot.img` stage10–13 (`cef5a75a…`, `6ed0ae48…`, `406b8073…`, `cdc8e4d2…`; `Image-goodix4` `5c0cbcb5…`, initramfs `ce8fe378…`), stage13 boot_id `69fa4dec…`; **Wi‑Fi `pass`** (`stage13/cycle/04-wifi.txt`: `wlan0` UP connected канал 36, `WLAN.HL.3.0.c2-00350`; до фикса WLFW-краш `WCSS_WLAN1_GDSCR.PWR_ON` на generic BDF, `stage12/cycle/02-dmesg.txt`), **Bluetooth `pass`** (`stage12/cycle/04-bt.txt`: HCI 5.1, `crbtfw21.tlv` + `crnv21.bin`, скан 12), **GPU `pass`** (`stage10/p1-live/02-gpu-after.txt`: GLES2/OpenGL ES 3.2/Mesa 25.2.8, `freedreno`/`FD640`, GMU v2.0.261), **battery `pass`** (96–97 %, `Charging`), **звук `partial`** (stage10 card0/TFA9874, speaker-test rc=0; баг `tfa987x_setup_dcdc()`; stage13 SLIM QMI `-110`, no soundcards), **яркость `partial`** (`brightness` write/`actual_brightness` EINVAL, `Failed to set gamma DSI-1`), **кнопки `partial`** (`KEY_POWER`, `KEY_VOLUMEDOWN` 4; `KEY_VOLUMEUP` 0 при IRQ 4); UCM2 файлы (`2c7f1608…`, `1e24791a…`); аномалии: WCSS-краш → зависание, kworker Oops `qcom_slim_ngd_ssr_pdr_notify` (`tainted=640`); P2/P3 `untested`/`deferred` | 2026-12-23; `artifacts/stage10..13/cycle/`, `live*/`, `p1-live/`, `rootfs-update*/` | собственные наблюдения; ядро — GPL-2.0 |

Примечание к S01: шаблон `Infobox device` не признаёт значение
`category=archived`, поэтому страница попадает в `Pages with invalid category`,
а не в `Category:Archived`. Архивный статус подтверждается самим полем,
каталогом `device/archived` и комментарием `# Archived: unmaintained` в
APKBUILD, а не одной лишь категорией.

### SHA256 закреплённых файлов

Вычислены 2026-12-22 для файлов по URL выше (для архивного снимка S02–S06).

| Файл | SHA256 |
|---|---|
| `device/archived/device-xiaomi-raphael/deviceinfo` | `ff0f67c3aea643e5d5aa61c67b78f325e45749ebe8febb73ace51f9b7b4cf1fb` |
| `device/archived/linux-xiaomi-raphael/APKBUILD` | `bf4a5f2cfb3810785ecf2f39858da9162f3fef2734390372f732eeebf8d605b0` |
| `device/archived/linux-xiaomi-raphael/config-xiaomi-raphael.aarch64` | `8eff6d86c6909418485d90614e25c8873d9e84c56effbc5a945ee859ddf4d788` |
| `device/archived/device-xiaomi-raphael/kernel-cmdline.conf` | `e9ee12f919b478628812bb7d3bef867f522f2de773cef4b686bdb07eec47ae95` |
| `qcom.yaml` на commit `c912c0c…` | `64cee0d8ae88551eaee932ab0ce9d6e73001f21f5132e7ef7106632e58213c5a` |

Wiki-страницы и сайт ALT Mobile — изменяемые источники: для них фиксируются
oldid/дата обращения, а не SHA256. Перед следующим использованием их нужно
перечитать.

## Состояние проверки

- Подтверждено по источникам выше: архивный статус raphael, источник и версия
  baseline-ядра, параметры deviceinfo, отсутствие mainline DTS в master на
  дату снимка, требования ALT Mobile к архитектуре сборки.
- Путь A с диагностическим образом подтверждён на этапе 3.
  Остаются открытыми работоспособность Android, версия загрузчика,
  воспроизводимость сборки ALT, лицензии firmware и тесты железа под ALT.
- На этапе 4 архив linux-downstream проверен по SHA512 из APKBUILD,
  а собранное ядро и DTB дважды дали одинаковые SHA256. Это проверка
  сборки, не загрузки на устройстве.
- На этапе 5 консольный rootfs ALT Mobile 11.0 из закреплённого среза p11
  дошёл до multi-user в QEMU/HVF; список пакетов совпал с этапом 1.
- На этапе 6 собран `boot.img` v1 по проверенным адресам raphael; shim
  и OMR1 проверены локально и в QEMU, на устройстве не запускались.
- На этапе 8 (2026-12-23) provenance `goodix_gt9886_cfg_f11.bin`
  подтверждён по стоковому `boot.img` V12.5.6.0.RFKCNXM (SHA `fb5747…`),
  factory `base-0.dtb` восстановлен из его appended FDT #0 (SHA `2a1ec87b…`);
  публичные альтернативы cfg (S34) не использованы. Root cause зарядки
  установлен: backport S35 (0003) и локальный S36 (0004); на test7
  зарядка пошла, окно с хабом подтвердило штатную зарядку (capacity
  53→55, ток до 652 мА) — статус `pass`. Холодная нестабильность Goodix
  решена штатным firmware update: `CONFIG_TOUCHSCREEN_GOODIX_GTX8_UPDATE=y`
  (S44), стоковый `goodix_gt9886_fw_f11.bin` (S41, VID `03 04 02 27`,
  `aa0964…`, из `.rodata` OrangeFox recovery, offset 21732340), retry=1
  в `0007` при `UPDATE=y`; альтернативы fw MiCode OSS VID 13 (S42) и
  MIUI TGZ VID 23 (S43) не использованы; `&tp_active` откачен (S40).
  test12 cold A/B/C: SSH 3/3, `input3` 3/3 (A/C fw update ~19.3 с, B без
  update), возвраты 4/4 SHA; `touch-warm` — физическое касание (6813
  событий `event3`). 30-минутный smoke (`diagnostics-smoke7/`) пройден
  без thermal trip/panic/watchdog на test7 (оговорка: до Goodix
  fw-update). Статусы P0: загрузка/память/USB/SSH/зарядка/thermal —
  `pass`; экран — `pass` P0 (яркость — P1/`untested`); touchscreen —
  `pass`. Этап 8 закрыт 2026-12-23 по критериям (фиксация — после
  подтверждения пользователем), следующий — этап 9 (UI).
- На этапе 9 (2026-12-23) официальный образ этапа 1 адаптирован in-place
  (S45) и записан только в `/dev/sda31` (SHA256 p2 `2a24dcb6…` совпал);
  Phosh-сессия 3/3 (+ boot2), touch 4 угла/жесты, клавиатура Stevia,
  ориентация, P0 не деградировал, скриншоты/логи и visual-review PASS
  (S46). Яркость `partial` (артефакты, `Failed to set gamma for DSI-1`);
  GPU/Freedreno — `untested`/`deferred` (pixman), Wi-Fi/звук/батарея и
  P2/P3 — `untested`. Открыты: cmdline `root=LABEL=ALT-RAPHAEL` не дошёл
  до `/proc/cmdline` (root найден fallback; `/dev/sda31`), аномалия
  самовыхода boot1 в fastboot ~12 мин (и test5 → OrangeFox), `reboot` из
  RAM-ALT загрузил MIUI (OrangeFox сверен вручную, 4/4 SHA). Этап 9
  закрыт 2026-12-23 с оговорками (фиксация — после подтверждения
  пользователем); следующий — этап 10 (P1–P3).
- На этапе 10 (2026-12-23) выполнен частичный P1; этап в работе
  (`partial`): Wi‑Fi/BT/GPU/battery status — `pass`, звук/яркость/кнопки
  — `partial`, P2/P3 — `untested`/`deferred` (S47–S53). Root cause
  Wi‑Fi — generic `board-2.bin` без `Xiaomi_raphael` (WLFW-краш
  `WCSS_WLAN1_GDSCR.PWR_ON`); исправлено board-2 + calibration-variant
  (S49, S51). Root cause BT — btqca просил `crbtfw01.tlv`, бэкпорт
  `99b2c531…` (S47), `crnv21.bin` из стока (S51), `local-bd-address` в
  p1 DTS. GPU — `a640_gmu.bin`/`a640_zap.*` (S51), GLES2/FD640.
  Userspace: ALT p11 rmtfs/tqftpserv/libqrtr (S50), tqftpserv v1.2
  (S48); `pd-mapper.service` отключён (`qcom_pd_mapper` в ядре);
  UCM2-профиль установлен, не проверен. Открыты: звук (SLIM race/баг
  DCDC), яркость (`EINVAL`/gamma), `KEY_VOLUMEUP` (0 событий), P2/P3.
- Статусы железа в [hardware-support.md](hardware-support.md) — пересказ WIP
  wiki, а не результаты наших тестов.

## Что обновить перед следующим использованием

1. Проверить, не появился ли raphael в поддерживаемых устройствах Nura/ALT.
2. Проверить, не принята ли mainline DTS-серия и какие у неё сейчас версии.
3. Перепроверить актуальную ветку ALT Mobile и версии пакетов; зафиксировать
   commit `mkimage-profiles` и digest среды сборки.
4. Перед повторным использованием сверять устройство с [карточкой](device-info.md).
