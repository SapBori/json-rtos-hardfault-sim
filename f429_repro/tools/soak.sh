#!/usr/bin/env bash
# MODE 4 soak test: Renode 가상 시간 24시간 실행 -> soak/ 에 로그 저장 -> 요약 생성
# 사용: make MODE=4 && tools/soak.sh      (f429_repro 폴더에서)
set -eu
cd "$(dirname "$0")/.."
ROOT="$PWD"
ELF="$ROOT/build/mode4/f429_repro.elf"
OUT="$ROOT/soak"
[ -f "$ELF" ] || { echo "먼저 make MODE=4"; exit 1; }
mkdir -p "$OUT"
rm -f "$OUT/uart.log" "$OUT/renode.log"

{ echo "start: $(date -Is)"; renode --version 2>/dev/null | head -1; sha256sum "$ELF"; } > "$OUT/run_info.txt"
renode --console --disable-gui \
    -e "\$bin=@$ELF; \$uartlog=@$OUT/uart.log; \$renodelog=@$OUT/renode.log; include @$ROOT/renode/f429_soak.resc"
echo "end:   $(date -Is)" >> "$OUT/run_info.txt"

cat "$OUT/run_info.txt"
python3 tools/soak_report.py "$OUT"
