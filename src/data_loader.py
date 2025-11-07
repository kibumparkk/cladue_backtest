"""
BTC 데이터 다운로드 및 전처리 모듈
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


class BTCDataLoader:
    """BTC 가격 데이터를 다운로드하고 전처리하는 클래스"""

    def __init__(self, symbol='BTC-USD'):
        self.symbol = symbol
        self.data = None

    def download_data(self, start_date=None, end_date=None, period='5y'):
        """
        BTC 데이터 다운로드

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
        if start_date and end_date:
            self.data = yf.download(self.symbol, start=start_date, end=end_date, progress=False)
        else:
            self.data = yf.download(self.symbol, period=period, progress=False)

        # 컬럼명 소문자로 변경
        self.data.columns = [col.lower() for col in self.data.columns]

        return self.data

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
