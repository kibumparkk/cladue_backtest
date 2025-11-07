# 암호화폐 포트폴리오 전략 백테스팅

BTC, ETH, ADA, XRP 암호화폐에 대해 여러 트레이딩 전략을 적용하고 동일 비중 포트폴리오 성과를 비교하는 백테스팅 도구입니다.

## 지원 전략

1. **Turtle Trading (터틀 트레이딩)**
   - 20일 최고가 돌파 시 매수
   - 10일 최저가 하향 돌파 시 매도
   - Donchian Channel 기반 전략

2. **RSI55 전략**
   - RSI > 55 매수 신호
   - RSI < 45 매도 신호

3. **SMA30 전략**
   - 가격 > SMA30 매수 신호
   - 가격 < SMA30 매도 신호

## 지원 종목

- BTC (Bitcoin)
- ETH (Ethereum)
- ADA (Cardano)
- XRP (Ripple)

## 설치 방법

```bash
pip install -r requirements.txt
```

## 사용 방법

```bash
python crypto_portfolio_strategy.py
```

## 출력 결과

스크립트를 실행하면 다음과 같은 결과를 얻을 수 있습니다:

1. **콘솔 출력**: 각 전략별 개별 종목 및 포트폴리오 성과 지표
   - 총 수익률 (Total Return)
   - 연간 수익률 (Annual Return)
   - 최대 낙폭 (Maximum Drawdown)
   - 샤프 비율 (Sharpe Ratio)

2. **차트 파일**:
   - `crypto_portfolio_comparison.png`: 전략별 자산 곡선 비교
   - `portfolio_metrics_comparison.png`: 포트폴리오 성과 지표 비교

3. **CSV 파일**:
   - `portfolio_strategy_summary.csv`: 포트폴리오 전략 요약 테이블

## 기능

- 3년간의 암호화폐 과거 데이터 다운로드 (yfinance 사용)
- 각 전략에 대한 개별 종목 백테스팅
- 동일 비중 포트폴리오 백테스팅
- 수익률, 최대 낙폭, 샤프 비율 등 성과 지표 계산
- 시각화 차트 생성

## 주의사항

- 이 도구는 교육 및 연구 목적으로만 사용되어야 합니다
- 과거 성과가 미래 수익을 보장하지 않습니다
- 실제 투자 시에는 전문가의 조언을 구하세요