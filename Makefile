SHELL := /bin/sh
.DEFAULT_GOAL := help

.PHONY: help validate doctor stage1-verify stage1-inputs stage1-build stage4-verify stage5-verify stage6-verify stage7-verify kernel-toolchain-info

help:
	@printf '%s\n' \
		'ALT Mobile raphael — доступные цели:' \
		'  make validate — проверить документы, манифесты и тесты' \
		'  make doctor   — показать состояние хоста для будущей сборки' \
		'  make stage1-verify — проверить манифест этапа 1' \
		'  make stage1-inputs — скачать и проверить входы этапа 1' \
		'  make stage1-build — собрать def-профиль на Linux aarch64' \
		'  make stage4-verify — проверить манифест этапа 4' \
		'  make stage5-verify — проверить манифест этапа 5' \
		'  make stage6-verify — проверить boot.img и манифест этапа 6' \
		'  make stage7-verify — проверить манифест и отчёт этапа 7' \
		'  make kernel-toolchain-info — показать кросс-тулчейн ядра' \
		'  make help     — эта справка' \
		'См. docs/build-environment.md.'

validate:
	@python3 scripts/validate_docs.py
	@python3 scripts/validate_stage1.py
	@python3 scripts/validate_stage4.py
	@python3 scripts/validate_stage5.py
	@python3 scripts/validate_stage6.py
	@python3 scripts/validate_stage7.py
	@python3 -B -m unittest discover -s tests

doctor:
	@sh scripts/doctor.sh

stage1-verify:
	@python3 scripts/validate_stage1.py

stage1-inputs:
	@python3 scripts/stage1/fetch_inputs.py

stage1-build:
	@sh scripts/stage1/build_def.sh

stage4-verify:
	@python3 scripts/validate_stage4.py

stage5-verify:
	@python3 scripts/validate_stage5.py

stage6-verify:
	@python3 scripts/validate_stage6.py

stage7-verify:
	@python3 scripts/validate_stage7.py

kernel-toolchain-info:
	@python3 -c 'import json; print(json.dumps(json.load(open("configs/stage1.json"))["kernel_cross_toolchain"], ensure_ascii=False, indent=2))'
