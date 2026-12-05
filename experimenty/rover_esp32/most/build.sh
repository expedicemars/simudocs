#!/bin/bash
# Sestaví most pro Windows (most.exe) a Linux (most-linux). Potřeba: Go 1.22+.
set -euo pipefail
cd "$(dirname "$0")"
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags "-s -w" -o most.exe .
GOOS=linux   GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags "-s -w" -o most-linux .
echo "hotovo: most.exe, most-linux"
