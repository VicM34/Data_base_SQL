#!/usr/bin/env bash
# run_utf8.sh для Linux/Mac
export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8
export LC_ALL=ru_RU.UTF-8
export LANG=ru_RU.UTF-8
poetry run python main.py
