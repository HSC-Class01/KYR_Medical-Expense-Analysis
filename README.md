# 응급의료 데이터 분석 대시보드

대한민국 응급의료 수요·중증응급질환·의료자원(시설/인력/장비)을 공식 공개자료로 수집하고 분석하는 프로젝트입니다.

## 대시보드
GitHub Pages 배포 주소: https://hsc-class01.github.io/KYR_Medical-Expense-Analysis/

## 데이터 출처 및 범위
- 국립중앙의료원 응급의료통계포털: 응급실 이용, 주요 중증응급질환, 시설·인력·장비 통계
- KOSIS 국가통계포털 OpenAPI: 응급의료현황통계 표 자료
- 공공데이터포털/국립중앙의료원 E-GEN API: 전국 응급의료기관 및 실시간 시설정보(제공 항목·호출한도 내)

공식 통계포털은 https://e-medis.nemc.or.kr/portal/main/indexPage.do 이며, 통계표별 수록연도·정의·단위가 다를 수 있습니다. 원자료의 정의를 보존하고 서로 다른 통계의 단순 합산을 피합니다.

## 최초 설정
1. GitHub 저장소 Settings → Secrets and variables → Actions → New repository secret에서 `KOSIS_API_KEY`를 등록합니다.
2. E-GEN API도 사용하려면 `EGEN_API_KEY`를 등록합니다. 공공데이터포털에서 국립중앙의료원 전국 응급의료기관 정보 조회 서비스 활용 신청 후 발급받은 인증키를 사용합니다.
3. `config/kosis_tables.json`에 KOSIS에서 등록한 통계표의 `userStatsId`, `prdSe`, `startPrdDe`, `endPrdDe`를 입력합니다. KOSIS OpenAPI는 인증키와 통계표 등록/선택이 필요합니다.
4. Actions 탭에서 `Monthly data refresh`를 수동 실행해 첫 수집을 확인합니다.

## 자동 업데이트
매월 1일 02:00 KST에 수집되도록 UTC 기준 매월 말일 17:00에 예약 실행하며, 월말이 아닌 날짜의 실행은 스크립트가 자동으로 건너뜁니다. Actions에서 수동 실행도 가능합니다.

## 현재 반영된 데이터
- `data/emergency_visits_2025.json`: 국립중앙의료원 응급의료통계포털 간편통계에서 내려받은 2025년 월별 응급실 이용(시도별) JSON. 전국 및 18개 지역의 전체 이용 건수, 진료외방문, 월별 수치 포함.
- DOA 값은 제공된 원자료에서 비어 있어 `null`로 보존했으며, 임의로 0 처리하지 않았습니다.
- 이 파일은 업로드된 통계 스냅샷입니다. e-MEDIS 사이트에서 매월 자동 갱신되는 API 연동은 별도 공개 API 확인 전까지 설정된 것으로 간주하지 않습니다.

## 분석 지표
- 지역별 응급실 이용량 및 연도/월별 추이
- 중증응급질환 관련 통계(원자료에 제공되는 정의와 분류 기준 유지)
- 응급의료기관·시설·인력·장비 현황
- 인구 기준 보정 지표는 인구 데이터가 함께 확보된 경우에만 산출
- 지역별 수요-자원 비교는 같은 연도·지역 단위가 일치하는 지표만 비교

## 권한
현재 저장소는 공개 저장소이며 GitHub 연결에서 관리자/쓰기 권한이 확인되었습니다. GitHub Actions가 파일을 커밋하고 Pages에 배포하도록 `Settings → Actions → General → Workflow permissions`에서 `Read and write permissions`를 선택하고, `Settings → Pages`의 Source를 `GitHub Actions`로 설정해야 합니다. 조직 정책이 이를 제한하면 조직 관리자 승인이 필요할 수 있습니다.

## 데이터·개인정보 원칙
개인 식별 가능 환자정보는 수집하지 않습니다. 집계 통계와 기관 공개정보만 사용하며, API 키는 GitHub Secrets에 저장하고 코드/데이터에 포함하지 않습니다. API 이용약관·호출량·출처표시 조건을 준수합니다.
