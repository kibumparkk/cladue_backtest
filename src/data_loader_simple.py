"""
BTC 데이터 다운로드 및 전처리 모듈 (간단한 버전)
"""
import pandas as pd
import requests
from datetime import datetime, timedelta
import time


class BTCDataLoader:
    """BTC 가격 데이터를 다운로드하고 전처리하는 클래스"""

    def __init__(self, symbol='BTC-USD'):
        self.symbol = symbol
        self.data = None

    def download_data(self, start_date=None, end_date=None, period='5y'):
        """
        BTC 데이터 다운로드 (Yahoo Finance API 직접 사용)

        Parameters:
        -----------
        start_date : str, optional
            시작 날짜 (YYYY-MM-DD)
        end_date : str, optional
            종료 날짜 (YYYY-MM-DD)
        period : str, optional
            기간 (예: '1y', '5y', 'max')

        Returns:
        --------
        pd.DataFrame
            다운로드된 가격 데이터
        """
        # 기간을 타임스탬프로 변환
        if start_date and end_date:
            period1 = int(datetime.strptime(start_date, '%Y-%m-%d').timestamp())
            period2 = int(datetime.strptime(end_date, '%Y-%m-%d').timestamp())
        else:
            # period에 따라 시작일 계산
            end = datetime.now()
            if period == '1y':
                start = end - timedelta(days=365)
            elif period == '2y':
                start = end - timedelta(days=730)
            elif period == '5y':
                start = end - timedelta(days=1825)
            elif period == 'max':
                start = datetime(2010, 1, 1)
            else:
                start = end - timedelta(days=1825)  # 기본 5년

            period1 = int(start.timestamp())
            period2 = int(end.timestamp())

        # Yahoo Finance API 호출
        url = f"https://query1.finance.yahoo.com/v7/finance/download/{self.symbol}"
        params = {
            'period1': period1,
            'period2': period2,
            'interval': '1d',
            'events': 'history',
            'includeAdjustedClose': 'true'
        }

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        print(f"   - 데이터 다운로드 중... ({self.symbol})")

        try:
            response = requests.get(url, params=params, headers=headers)
            response.raise_for_status()

            # CSV 파싱
            from io import StringIO
            csv_data = StringIO(response.text)
            self.data = pd.read_csv(csv_data, index_col='Date', parse_dates=True)

            # 컬럼명 소문자로 변경
            self.data.columns = [col.lower().replace(' ', '_') for col in self.data.columns]

            # 결측치 제거
            self.data = self.data.dropna()

            print(f"   - 다운로드 완료: {len(self.data)} 데이터 포인트")

        except Exception as e:
            print(f"   - 오류 발생: {e}")
            print("   - 샘플 데이터를 생성합니다...")
            # 에러 발생 시 샘플 데이터 생성
            self._create_sample_data()

        return self.data

    def _create_sample_data(self):
        """샘플 BTC 데이터 생성 (백테스팅 테스트용)"""
        # 실제 BTC 가격 패턴과 유사한 랜덤 데이터 생성
        import numpy as np

        dates = pd.date_range(start='2019-01-01', end='2024-11-07', freq='D')
        n = len(dates)

        # 랜덤 워크로 가격 생성 (시작 가격: 30000)
        np.random.seed(42)
        returns = np.random.normal(0.001, 0.03, n)  # 평균 0.1%, 표준편차 3%
        price = 30000 * np.exp(np.cumsum(returns))

        # OHLC 데이터 생성
        volatility = price * 0.02  # 2% 변동성

        self.data = pd.DataFrame({
            'open': price + np.random.normal(0, volatility * 0.5),
            'high': price + np.abs(np.random.normal(volatility, volatility * 0.5)),
            'low': price - np.abs(np.random.normal(volatility, volatility * 0.5)),
            'close': price,
            'volume': np.random.uniform(1e9, 5e9, n)
        }, index=dates)

        # High가 Low보다 크도록 조정
        self.data['high'] = self.data[['high', 'open', 'close']].max(axis=1)
        self.data['low'] = self.data[['low', 'open', 'close']].min(axis=1)

        print(f"   - 샘플 데이터 생성 완료: {len(self.data)} 데이터 포인트")

    def add_indicators(self):
        """기술적 지표 추가 (ATR 등)"""
        if self.data is None:
            raise ValueError("데이터를 먼저 다운로드해야 합니다.")

        # True Range 계산
        self.data['h-l'] = self.data['high'] - self.data['low']
        self.data['h-pc'] = abs(self.data['high'] - self.data['close'].shift(1))
        self.data['l-pc'] = abs(self.data['low'] - self.data['close'].shift(1))
        self.data['tr'] = self.data[['h-l', 'h-pc', 'l-pc']].max(axis=1)

        # ATR 계산 (20일)
        self.data['atr_20'] = self.data['tr'].rolling(window=20).mean()

        # 중간 계산 컬럼 제거
        self.data.drop(['h-l', 'h-pc', 'l-pc'], axis=1, inplace=True)

        return self.data

    def get_data(self):
        """전처리된 데이터 반환"""
        return self.data
