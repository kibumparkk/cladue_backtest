#!/usr/bin/env python3
"""
Upbit KRW Market Daily Candle Data Fetcher
업비트에서 모든 KRW 마켓의 일봉 데이터를 전체 기간으로 가져와 저장합니다.
"""

import pyupbit
import time
import os
from datetime import datetime
import pandas as pd


class UpbitDataFetcher:
    """업비트 데이터 가져오기 클래스"""

    def __init__(self, output_dir: str = "./syms"):
        self.output_dir = output_dir

    def get_krw_markets(self):
        """KRW 마켓 목록을 가져옵니다."""
        print("KRW 마켓 목록 가져오는 중...")
        tickers = pyupbit.get_tickers(fiat="KRW")

        if tickers is None:
            print("마켓 목록을 가져오는데 실패했습니다.")
            return []

        print(f"총 {len(tickers)}개의 KRW 마켓을 발견했습니다.")
        return tickers

    def fetch_all_daily_candles(self, ticker: str):
        """특정 마켓의 모든 일봉 데이터를 가져옵니다."""
        print(f"  {ticker} 데이터 가져오는 중...", end='', flush=True)

        try:
            # pyupbit.get_ohlcv는 최대 200일치만 가져오므로 전체 기간을 가져오기 위해 반복
            # count=10000으로 설정하여 최대한 많은 데이터 가져오기
            df = pyupbit.get_ohlcv(ticker, interval="day", count=10000)

            if df is None or df.empty:
                print(" 데이터 없음")
                return None

            print(f" 완료! (총 {len(df)}개)")
            return df

        except Exception as e:
            print(f" 에러 발생: {e}")
            return None

    def save_to_csv(self, ticker: str, df):
        """데이터를 CSV 파일로 저장합니다."""
        if df is None or df.empty:
            print(f"  {ticker}: 저장할 데이터가 없습니다.")
            return

        # 데이터프레임 복사 및 정리
        df_copy = df.copy()

        # 인덱스(datetime)를 컬럼으로 변환
        df_copy.reset_index(inplace=True)

        # 컬럼명 변경 (pyupbit는 open, high, low, close, volume 등을 제공)
        # index 컬럼명이 다를 수 있으므로 확인
        if 'index' in df_copy.columns:
            df_copy.rename(columns={'index': 'datetime'}, inplace=True)

        # 필요한 컬럼만 선택
        columns_to_keep = ['datetime', 'open', 'high', 'low', 'close', 'volume']

        # value 컬럼이 있다면 포함
        if 'value' in df_copy.columns:
            columns_to_keep.append('value')

        # 존재하는 컬럼만 선택
        available_columns = [col for col in columns_to_keep if col in df_copy.columns]
        df_copy = df_copy[available_columns]

        # 파일명 생성 (KRW-BTC -> BTC.csv)
        symbol = ticker.replace('KRW-', '')
        filepath = os.path.join(self.output_dir, f"{symbol}.csv")

        # CSV로 저장
        df_copy.to_csv(filepath, index=False)
        print(f"  {ticker} 저장 완료: {filepath}")

    def run(self):
        """메인 실행 함수"""
        # 출력 디렉토리 생성
        os.makedirs(self.output_dir, exist_ok=True)
        print(f"출력 디렉토리: {self.output_dir}")

        # KRW 마켓 목록 가져오기
        print("\n1. KRW 마켓 목록 가져오기...")
        krw_markets = self.get_krw_markets()

        if not krw_markets:
            print("마켓 목록을 가져올 수 없어 종료합니다.")
            return

        # 각 마켓의 데이터 가져오기
        print(f"\n2. 각 마켓의 일봉 데이터 가져오기...")
        total = len(krw_markets)
        success_count = 0
        fail_count = 0

        for idx, ticker in enumerate(krw_markets, 1):
            print(f"\n[{idx}/{total}] {ticker}")

            try:
                # 모든 일봉 데이터 가져오기
                df = self.fetch_all_daily_candles(ticker)

                # CSV로 저장
                if df is not None and not df.empty:
                    self.save_to_csv(ticker, df)
                    success_count += 1
                else:
                    fail_count += 1

                # API 제한 방지를 위한 딜레이
                time.sleep(0.2)

            except Exception as e:
                print(f"  에러 발생: {e}")
                fail_count += 1
                continue

        print(f"\n\n{'='*60}")
        print("모든 작업 완료!")
        print(f"성공: {success_count}개, 실패: {fail_count}개")
        print(f"데이터 저장 위치: {self.output_dir}")
        print(f"{'='*60}")


def main():
    """메인 함수"""
    print("=" * 60)
    print("Upbit KRW Market Daily Candle Data Fetcher")
    print("업비트 KRW 마켓 일봉 데이터 다운로더")
    print("=" * 60)

    fetcher = UpbitDataFetcher(output_dir="./syms")
    fetcher.run()


if __name__ == "__main__":
    main()
