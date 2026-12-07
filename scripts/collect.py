import json, os, sys, datetime
from pathlib import Path
import requests
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
TODAY = datetime.datetime.now(datetime.timezone.utc).isoformat()


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except FileNotFoundError:
        return default


def collect_kosis():
    key = os.getenv('KOSIS_API_KEY')
    cfg = load_json(ROOT / 'config/kosis_tables.json', {'tables': []})
    if not key:
        print('KOSIS_API_KEY 미설정: KOSIS 수집 생략')
        return []
    output = []
    for table in cfg.get('tables', []):
        params = {
            'method': 'getList', 'apiKey': key,
            'userStatsId': table['userStatsId'],
            'prdSe': table.get('prdSe', 'Y'), 'format': 'json',
            'startPrdDe': table.get('startPrdDe', '2016'),
            'endPrdDe': table.get('endPrdDe', str(datetime.date.today().year)),
        }
        response = requests.get('https://kosis.kr/openapi/statisticsData.do', params=params, timeout=60)
        response.raise_for_status()
        try:
            rows = response.json()
        except ValueError:
            raise RuntimeError(f"KOSIS 응답을 JSON으로 해석할 수 없습니다: {table.get('name', table['userStatsId'])}")
        if isinstance(rows, dict) and rows.get('err'):
            raise RuntimeError(f"KOSIS 오류: {rows}")
        output.append({'source':'KOSIS', 'table':table.get('name', table['userStatsId']), 'unit':table.get('unit','원자료 단위'), 'rows':rows})
    return output


def collect_egen():
    key = os.getenv('EGEN_API_KEY')
    if not key:
        print('EGEN_API_KEY 미설정: E-GEN 수집 생략')
        return []
    endpoint = 'https://apis.data.go.kr/B552657/ErmctInfoInqireService/getEgytListInfoInqire'
    rows, page = [], 1
    while page <= 30:
        r = requests.get(endpoint, params={'serviceKey':key, 'pageNo':page, 'numOfRows':100, '_type':'json'}, timeout=60)
        r.raise_for_status()
        payload = r.json()
        body = payload.get('response', {}).get('body', {})
        items = body.get('items', {}).get('item', [])
        if isinstance(items, dict): items = [items]
        if not items: break
        rows.extend(items)
        total = int(body.get('totalCount', len(rows)))
        if len(rows) >= total: break
        page += 1
    return [{'source':'E-GEN', 'dataset':'전국 응급의료기관 정보', 'collected_at':TODAY, 'rows':rows}]


def main():
    # GitHub cron uses UTC. Run the scheduled collection only on the first day in Korea.
    if os.getenv('GITHUB_EVENT_NAME') == 'schedule' and datetime.datetime.now(ZoneInfo('Asia/Seoul')).day != 1:
        print('한국시간 매월 1일이 아니므로 예약 수집을 건너뜁니다.')
        return
    result = {'generated_at':TODAY, 'sources':[], 'notes':[
      '집계 통계와 기관 공개정보만 포함합니다. 환자 개인식별정보는 수집하지 않습니다.',
      'KOSIS 통계표 설정이 없거나 API 키가 없으면 해당 자료는 비어 있을 수 있습니다.',
      'E-GEN은 기관·시설 공개정보이며, 실시간 병상정보 등은 API 제공 범위와 응답 시점에 따라 달라집니다.'
    ]}
    result['sources'].extend(collect_kosis())
    result['sources'].extend(collect_egen())
    (DATA/'latest.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"수집 완료: {sum(len(x.get('rows', [])) for x in result['sources'])} rows / {len(result['sources'])} datasets")

if __name__ == '__main__':
    try: main()
    except Exception as exc:
        print(f'수집 실패: {exc}', file=sys.stderr)
        raise
