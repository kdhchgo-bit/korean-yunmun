# korean-yunmun

한국어와 영어 텍스트에서 AI 특유의 번역투, 상투구, 기계적 리듬, 과장, 포맷팅 습관을 제거하고 사람이 쓴 것처럼 자연스럽게 윤문하는 통합 스킬입니다.

`im-not-ai`, `anti-slop`, `anti-ai-slop-writing`, `humanizer` 저장소의 규칙을 하나로 통합하고, 아래 2종은 예외 없이 전면 금지합니다.

- **HB-1:** 가운뎃점(중간점) 나열 0회 (`기획·운영·관리` 같은 압축 나열 금지)
- **HB-2:** `~가 아닌 ~` / `~가 아니라 ~` / `Not X, but Y` 부정 대조 구문 0회

## 구성

```text
.
├── SKILL.md                # 코어 규칙 + 패턴 분류표 + 교정 레시피 + 금지 사전 + 출처 기록 (통합 단일 파일)
└── scripts/
    └── verify_yunmun.py    # 자동 검증 게이트 (HB-1/HB-2, 변경률, S1, 서법 보존)
```

## 사용법

1. `SKILL.md`의 Workflow 4단계(스캔 → 교정 → 검증 → 출력)를 따릅니다.
2. 윤문 후 검증 스크립트를 실행합니다.

```bash
python scripts/verify_yunmun.py --before original.txt --after edited.txt
```

판정 기준:

- `HB-1` 중간점 나열 잔존: 0건 필수
- `HB-2` 부정 대조 잔존: 0건 필수
- 문자 변경률: 30% 이하 권장, 50% 이상이면 폐기 후 보수 강도로 재시도
- 사실/수치/날짜/고유명사/인용/서법(당위·추측) 변조: 0건

자세한 규칙, 예시, 체크리스트는 `SKILL.md`를 보세요.

## 통합 출처

- https://github.com/epoko77-ai/im-not-ai
- https://github.com/miqdadbadjuber/anti-slop
- https://github.com/jalaalrd/anti-ai-slop-writing
- https://github.com/blader/humanizer

각 원천 저장소의 라이선스를 확인하고 이용해 주세요. 이 저장소의 `SKILL.md`와 스크립트는 MIT License를 따릅니다.

## 라이선스

MIT License. 자세한 내용은 `LICENSE` 파일을 보세요.
