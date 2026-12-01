# 랜드스토커 실기기 패치 v1.3

메가드라이브 ARPG 『랜드스토커 - 황제의 보물 (Landstalker - Koutei no Zaihou)』 **2013년 한글 패치판(v20130927)**의 치명적 버그들을 수정하여, **Analogue Pocket (openFPGA)**, 실기, 플래시카트, 정확도 높은 에뮬레이터에서 정상 구동되도록 만든 **BPS 델타 패치**입니다.

🌐 **웹 패처 & 안내 페이지: https://sprknd.github.io/landstalker-fix-analoguepocket/**
(브라우저에서 바로 패치할 수 있고, 롬은 서버로 전송되지 않습니다)

> ⚠️ 이 저장소는 **롬 파일을 포함하지 않습니다.** 직접 보유한 롬에 패치를 적용해 주세요.

---

## 1. 패치 파일

[v1.3 릴리스](https://github.com/sprknd/landstalker-fix-analoguepocket/releases/tag/v1.3)에서 받을 수 있습니다. 저장소의 `patches/` 폴더에도 같은 파일이 있습니다.

| 패치 파일 | 조작 방식 | 결과 CRC32 | 결과 MD5 | 헤더 체크섬 |
| :--- | :--- | :---: | :---: | :---: |
| [`Landstalker-JK-Fixed-AltControls-v1.3.bps`](https://github.com/sprknd/landstalker-fix-analoguepocket/releases/tag/v1.3) | **개선 조작 (추천)**: ↑ ↗, → ↘, ↓ ↙, ← ↖ 로 방향 고정 | `5DD26D8D` | `32f88a59ed30a91c4483e309c6dcb39b` | `0xE753` |
| [`Landstalker-JK-Fixed-v1.3.bps`](https://github.com/sprknd/landstalker-fix-analoguepocket/releases/tag/v1.3) | **원작 조작**: 버그 수정만 적용 | `CA7E0C15` | `f9f95d013d6dd767774c1194eac4d5b7` | `0xCE9F` |

## 2. 필요한 베이스 롬

2013년 한글 패치(제작: Cyzero)가 적용된 롬이 필요합니다. **일본판 원본 롬에는 바로 적용되지 않습니다.**

| 항목 | 값 |
| :--- | :--- |
| 파일 예시 | `Landstalker - Koutei no Zaihou (J-K v20130927).md` |
| 크기 | 2,490,368 bytes |
| CRC32 | `E6540237` |
| MD5 | `7bf934a8cb994905cb84f72bfd013731` |
| SHA-1 | `af6b4f01ce54291c73bce13618dc15e81c68e5e4` |

BPS 포맷은 원본과 결과의 CRC32를 내장하고 있어 잘못된 롬에 적용하면 자동으로 거부됩니다.

## 3. 패치 적용 방법

### 방법 A: 웹 패처 (가장 쉬움)
1. https://sprknd.github.io/landstalker-fix-analoguepocket/#patcher 접속
2. 베이스 롬 선택 → 조작 방식 선택 → **패치 적용하기**

### 방법 B: Rom Patcher JS / Floating IPS (Flips)
1. [v1.3 릴리스](https://github.com/sprknd/landstalker-fix-analoguepocket/releases/tag/v1.3)에서 원하는 `.bps` 파일을 다운로드
2. [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) 또는 Flips에서 ROM = 베이스 롬, Patch = `.bps` 지정 후 적용

### 방법 C: 명령줄 (Python 3, 추가 설치 불필요)
```bash
python3 tools/bps.py apply "Landstalker - Koutei no Zaihou (J-K v20130927).md" \
  patches/Landstalker-JK-Fixed-AltControls-v1.3.bps \
  "Landstalker - Koutei no Zaihou (J-K Fixed AltControls v1.3).md"
```

### Analogue Pocket에 넣기
패치된 `.md` 파일을 SD 카드의 Genesis 코어 롬 폴더(예: `Assets/genesis/common/`)에 복사한 뒤 openFPGA Genesis 코어(ericlewis, Spiritualized 등)로 실행합니다. 세이브(`.sav`)는 파일명만 맞추면 버전 간 호환됩니다.

---

## 4. 해결된 주요 버그

1. **Analogue Pocket / 실기 부팅 블랙스크린 및 프리징 (SRAM 매퍼 충돌)**
   2MB 초과 카트리지에서 `$A130F1`이 상시 SRAM 모드로 켜져 있어 폰트/대사 롬 영역 접근 시 다운되던 문제를, 세이브와 로드 순간에만 SRAM을 여닫는 트랜잭션 핸들러(`0x1FFB00` 블록)로 재구축하여 해결. 리셋 벡터(`0x0005E4`) 복구 및 대사 렌더러 내 뱅크 전환 잔재 제거.
2. **호수의 신전(맵 305) 세이브 로드 프리징 (장소명 렌더링 무한 루프)**
   문자열 90번 "호수의 신전" 길이 바이트 오타(`0x0B`→`0x0C`)와 "등대의 동굴" 누락 공백 수정. 홀수 길이 문자열에서 `dbra` 종료 조건을 건너뛰던 폰트 출력 루틴(`0x223000`)을 글자 수 단위 카운터로 방어적 재작성.
3. **세이브 슬롯 "복사하기" 미동작 (SRAM 쓰기 금지 플래그)**
   `$A130F1 = #$01`로 쓰기 보호 비트를 해제하고 SRAM→SRAM 복사를 레지스터 버퍼링으로 안정화.
4. **개선 조작 (AltControls 버전)**
   방향 점프 테이블(`0x001930`)을 재작성하여 축 잠금 없이 단일 십자키로 쿼터뷰 4대각선 이동.

## 5. 버전 이력

- **v1.3**: 세이브 "복사하기" 결함 수정 (쓰기 보호 해제, 복사 루프 버퍼링)
- **v1.2**: 호수의 신전 프리징 해결, 한글 폰트 렌더러 재설계, Alternate Controls 적용
- **v1.1**: 리셋 벡터 복구 및 `$A130F1` SRAM 트랜잭션 핸들러 최초 구축
- **v1.0 (20130927)**: 2013년 배포된 오리지널 한글 패치 (베이스 롬)

## 6. 기술 문서

GitHub Page에서도 볼 수 있습니다.

- [분석 및 수정 종합 보고서](docs/ANALYSIS_AND_FIX_REPORT.md), [웹에서 보기](https://sprknd.github.io/landstalker-fix-analoguepocket/report.html?doc=ANALYSIS_AND_FIX_REPORT)
- [조작 개선 (AltControls) 보고서](docs/CONTROLS_IMPROVEMENT_REPORT.md), [웹에서 보기](https://sprknd.github.io/landstalker-fix-analoguepocket/report.html?doc=CONTROLS_IMPROVEMENT_REPORT)

## 7. 세이브 변환 유틸리티 (`convert_save.py`)

openFPGA 코어 간 세이브 규격 차이(ericlewis 64KB 패킹 ↔ Spiritualized 128KB 인터리브)를 자동 감지하여 상호 변환합니다.

```bash
python3 convert_save.py "savefile.sav"
```

## 8. 저장소 구조

```text
├── patches/                 # BPS 델타 패치 (v1.3, 2종)
├── tools/bps.py             # 의존성 없는 BPS 적용/생성 도구
├── convert_save.py          # ericlewis <-> Spiritualized 세이브 변환기
└── docs/                    # GitHub Pages (웹 패처) + 기술 보고서
```

## 크레딧 & 고지

- 원작 © SEGA / Climax Entertainment
- 2013 한글 패치: Cyzero님
- Alternate Controls 방식 참고: Jon Najar, M.I.J.E.T.
- 비공식 팬 패치입니다. 롬 파일은 배포하지 않으며, 정품을 소유한 분이 직접 덤프한 롬에만 사용해 주세요.
