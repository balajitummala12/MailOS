#!/data/data/com.termux/files/usr/bin/bash
set -eu
cd "$(dirname "$0")"
pkg install -y python python-pip python-cryptography rust clang make pkg-config openssl libffi
python -m venv --system-site-packages .venv
export CARGO_BUILD_JOBS=1
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest
bash start-termux.sh
