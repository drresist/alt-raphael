# Журнал источников и снимок версий

Снимок от 2026-12-22. Это живой журнал: перед использованием факта нужно
проверить, не изменился ли источник, и обновить строку. В таблице фиксируются
именно те ревизии/коммиты, на которые опирались решения.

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
- Не подтверждено и требует проверки на устройстве/в работе: работает ли
  `fastboot boot` на этом экземпляре, фактическая ревизия железа и панели,
  актуальные версии MIUI/HyperOS и загрузчика, воспроизводимость сборки,
  лицензии отдельных firmware-файлов, реальные статусы железа.
- Статусы железа в [hardware-support.md](hardware-support.md) — пересказ WIP
  wiki, а не результаты наших тестов.

## Что обновить перед следующим использованием

1. Проверить, не появился ли raphael в поддерживаемых устройствах Nura/ALT.
2. Проверить, не принята ли mainline DTS-серия и какие у неё сейчас версии.
3. Перепроверить актуальную ветку ALT Mobile и версии пакетов; зафиксировать
   commit `mkimage-profiles` и digest среды сборки.
4. Если получено устройство — зафиксировать его модель, прошивку и загрузчик
   в `docs/device-info.md` (не в этом журнале и без персональных данных).
