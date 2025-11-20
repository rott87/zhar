#!/bin/bash
# Wrapper скрипт за cargo команди с Python 3.14 съвместимост

set -e

# Задаване на environment variable за Python 3.14 съвместимост
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1

# Изпълняване на cargo командата с всички аргументи
cargo "$@"

