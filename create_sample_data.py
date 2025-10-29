#!/usr/bin/env python3
"""
샘플 데이터 생성 스크립트
실제 업비트 API가 차단된 환경에서 테스트용 샘플 데이터를 생성합니다.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os


def create_sample_candle_data(ticker: str, days: int = 365):
    """샘플 일봉 데이터를 생성합니다."""

    # 시작 날짜
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    # 날짜 범위 생성
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')

    # 초기 가격 설정 (티커에 따라 다르게)
    if 'BTC' in ticker:
        base_price = 50000000  # 5천만원
    elif 'ETH' in ticker:
        base_price = 3000000   # 3백만원
    elif 'XRP' in ticker:
        base_price = 1000      # 1천원
    else:
        base_price = 10000     # 1만원

    # 랜덤 워크로 가격 생성
    np.random.seed(hash(ticker) % 2**32)  # 티커별로 다른 시드

    prices = []
    current_price = base_price

    for _ in range(len(date_range)):
        # 일일 변동률 -5% ~ +5%
        change_pct = np.random.uniform(-0.05, 0.05)
        current_price = current_price * (1 + change_pct)
        prices.append(current_price)

    # OHLCV 데이터 생성
    data = []
    for i, (date, close_price) in enumerate(zip(date_range, prices)):
        # High, Low, Open 생성
        daily_volatility = 0.02  # 2% 일일 변동성
        high = close_price * (1 + np.random.uniform(0, daily_volatility))
        low = close_price * (1 - np.random.uniform(0, daily_volatility))

        if i == 0:
            open_price = close_price
        else:
            open_price = prices[i-1]  # 전일 종가로 시작

        # 거래량 생성 (랜덤)
        volume = np.random.uniform(1000, 100000)

        data.append({
            'datetime': date.strftime('%Y-%m-%d %H:%M:%S'),
            'open': round(open_price, 2),
            'high': round(high, 2),
            'low': round(low, 2),
            'close': round(close_price, 2),
            'volume': round(volume, 4)
        })

    return pd.DataFrame(data)


def main():
    """메인 함수"""
    print("=" * 60)
    print("샘플 데이터 생성기")
    print("=" * 60)

    # 출력 디렉토리 생성
    output_dir = "./syms"
    os.makedirs(output_dir, exist_ok=True)
    print(f"\n출력 디렉토리: {output_dir}")

    # 주요 코인 샘플 생성
    sample_tickers = [
        'KRW-BTC',
        'KRW-ETH',
        'KRW-XRP',
        'KRW-ADA',
        'KRW-DOGE'
    ]

    print(f"\n{len(sample_tickers)}개의 샘플 데이터를 생성합니다...\n")

    for i, ticker in enumerate(sample_tickers, 1):
        print(f"[{i}/{len(sample_tickers)}] {ticker} 생성 중...", end=' ')

        # 샘플 데이터 생성
        df = create_sample_candle_data(ticker, days=1000)

        # 파일명 생성
        symbol = ticker.replace('KRW-', '')
        filepath = os.path.join(output_dir, f"{symbol}.csv")

        # CSV로 저장
        df.to_csv(filepath, index=False)
        print(f"완료! ({len(df)}개 레코드, {filepath})")

    print(f"\n{'='*60}")
    print("샘플 데이터 생성 완료!")
    print(f"데이터 저장 위치: {output_dir}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
