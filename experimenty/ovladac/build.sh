#!/bin/bash
# Sestaví ovladač pro Windows (OvladacRoveru.exe) a pro Linux (ovladac-linux). Potřeba: Go 1.22+.
set -euo pipefail
cd "$(dirname "$0")"
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags "-s -w" -o OvladacRoveru.exe .
GOOS=linux   GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags "-s -w" -o ovladac-linux .
echo "hotovo: OvladacRoveru.exe, ovladac-linux"
