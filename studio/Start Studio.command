#!/bin/sh
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null 2>&1; then
  echo "Install Python 3.10 or newer from https://www.python.org/downloads/ and open this file again."
  read -r answer
  exit 1
fi
python3 server.py
