SHELL := /bin/sh
.DEFAULT_GOAL := help

.PHONY: help validate doctor

help:
	@printf '%s\n' \
		'ALT Mobile raphael — доступные цели:' \
		'  make validate — проверить документацию и локальные ссылки' \
		'  make doctor   — показать состояние хоста для будущей сборки' \
		'  make help     — эта справка' \
		'Полный набор целей сборки появится вместе со средой сборки.'

validate:
	@python3 scripts/validate_docs.py

doctor:
	@sh scripts/doctor.sh
