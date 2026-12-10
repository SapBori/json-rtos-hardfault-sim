#!/usr/bin/env python3
"""MODE 4 soak 로그 분석: soak/uart.log (+ renode.log) -> 요약(stdout, soak/summary.md) + soak/mem.csv

사용: python3 tools/soak_report.py [soak 폴더]   (기본: soak)
검사 항목
  - 재부팅(시작 배너) 횟수, 폴트·훅·assert·[ERR] 줄
  - 응답 seq 연속성: seq%4==0은 "전송 실패"로 빠지는 게 정상, 나머지는 빠짐·중복·역순 없어야 함
  - 응답 JSON 파싱 실패 줄
  - [MEM] stackFreeMin / heapFree / heapMinEver 의 최소·최대·처음·끝
  - Renode 경고 줄 종류별 개수
"""
import collections
import csv
import json
import re
import sys
from pathlib import Path

d = Path(sys.argv[1] if len(sys.argv) > 1 else "soak")
uart = (d / "uart.log").read_bytes().decode("utf-8", errors="replace").splitlines()

MEM = re.compile(r"\[MEM\] (\w+) seq=(\d+) stackFreeMin=(\d+) words heapFree=(\d+) heapMinEver=(\d+)")
BAD = ("HARD FAULT", "!!!", "[ERR]")

boots, bad, json_err, mem, seqs = 0, [], [], [], []
for no, raw in enumerate(uart, 1):
    line = raw.strip()
    if not line:
        continue
    if "repro start" in line:
        boots += 1
    elif any(b in line for b in BAD):
        bad.append((no, line))
    elif (m := MEM.search(line)):
        mem.append((m.group(1), *map(int, m.group(2, 3, 4, 5))))
    elif line.startswith("{"):
        try:
            seqs.append(json.loads(line)["seq"])
        except (ValueError, KeyError) as e:
            json_err.append((no, line, str(e)))
    else:
        bad.append((no, "알 수 없는 줄: " + line))

last = max(seqs, default=0)
last_any = max([last] + [r[1] for r in mem])   # 마지막 seq가 %4==0이면 응답 줄 없이 [MEM]만 있음
expected = [s for s in range(1, last + 1) if s % 4 != 0]
got = collections.Counter(seqs)
missing = [s for s in expected if s not in got]
dup = [s for s, c in got.items() if c > 1]
unexpected = [s for s in got if s % 4 == 0]
backward = sum(1 for a, b in zip(seqs, seqs[1:]) if b <= a)

with open(d / "mem.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["tag", "seq", "stackFreeMin_words", "heapFree", "heapMinEver"])
    w.writerows(mem)

renode = collections.Counter()
rl = d / "renode.log"
if rl.exists():
    for line in rl.read_text(errors="replace").splitlines():
        if "WARNING" in line or "ERROR" in line:
            renode[re.sub(r"0x[0-9A-Fa-f]+|\d+", "N", line.split("]", 1)[-1]).strip()] += 1


def col(i):
    v = [r[i] for r in mem]
    return f"{min(v)} / {max(v)} / {v[0]} → {v[-1]}" if v else "-"


reached = last_any >= 86399   # 펌웨어 기준 24시간 = 1초 주기 요청 86,400회 (Renode 가상 시간과 다름)
ok = reached and len(mem) == 1 + last_any // 5 and boots == 1 and not bad and not json_err and not missing and not dup and not unexpected and not backward
out = [
    "# MODE 4 soak 요약",
    "",
    f"- 판정: **{'PASS' if ok else 'FAIL'}**",
    f"- 마지막 seq: {last_any} (응답 줄 기준 {last}, 펌웨어 기준 약 {last_any / 3600:.2f} 시간 = 1초 주기 요청 수) → 펌웨어 24시간 도달: {'예' if reached else '아니오'}",
    f"- 시작 배너: {boots}회 (1이어야 정상, 2 이상이면 재부팅)",
    f"- 응답 줄: {len(seqs)} / 기대 {len(expected)} (seq%4==0 제외)",
    f"- 빠진 seq: {len(missing)} {missing[:20]}",
    f"- 중복 seq: {len(dup)} {sorted(dup)[:20]} / 있어선 안 될 seq%4==0: {len(unexpected)} / 역순: {backward}",
    f"- JSON 파싱 실패: {len(json_err)}",
    f"- 폴트·훅·assert·[ERR]·알 수 없는 줄: {len(bad)}",
    *[f"  - {no}: {txt}" for no, txt in bad[:20]],
    *[f"  - {no}: JSON 오류 {e}: {txt}" for no, txt, e in json_err[:20]],
    f"- [MEM] 줄: {len(mem)} (기대 {1 + last_any // 5}, boot 1 + 5초마다)",
    "- [MEM] 값 (최소 / 최대 / 처음 → 끝)",
    f"  - stackFreeMin(words): {col(2)}",
    f"  - heapFree(B): {col(3)}",
    f"  - heapMinEver(B): {col(4)}",
    f"- Renode 경고/오류: {sum(renode.values())}건",
    *[f"  - {c}회: {k}" for k, c in renode.most_common(10)],
]
text = "\n".join(out) + "\n"
(d / "summary.md").write_text(text)
print(text)
sys.exit(0 if ok else 1)
