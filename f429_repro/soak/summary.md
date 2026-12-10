# MODE 4 soak 요약

- 판정: **PASS**
- 마지막 seq: 90558 (응답 줄 기준 90558, 펌웨어 기준 약 25.16 시간 = 1초 주기 요청 수) → 펌웨어 24시간 도달: 예
- 시작 배너: 1회 (1이어야 정상, 2 이상이면 재부팅)
- 응답 줄: 67919 / 기대 67919 (seq%4==0 제외)
- 빠진 seq: 0 []
- 중복 seq: 0 [] / 있어선 안 될 seq%4==0: 0 / 역순: 0
- JSON 파싱 실패: 0
- 폴트·훅·assert·[ERR]·알 수 없는 줄: 0
- [MEM] 줄: 18112 (기대 18112, boot 1 + 5초마다)
- [MEM] 값 (최소 / 최대 / 처음 → 끝)
  - stackFreeMin(words): 108 / 116 / 116 → 108
  - heapFree(B): 13624 / 13624 / 13624 → 13624
  - heapMinEver(B): 13624 / 13624 / 13624 → 13624
- Renode 경고/오류: 4건
  - 1회: flash_controller: Unhandled write to offset N. Unhandled bits: [N] when writing value N. Tags: ICEN (N).
  - 1회: flash_controller: Unhandled write to offset N. Unhandled bits: [N] when writing value N. Tags: DCEN (N).
  - 1회: flash_controller: Unhandled write to offset N. Unhandled bits: [N] when writing value N. Tags: PRFTEN (N).
  - 1회: nvic: Trying to set the priority for interrupt N to N, but it should be maskable with N
