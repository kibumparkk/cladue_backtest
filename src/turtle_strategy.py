"""
터틀 트레이딩 전략 구현
"""
import pandas as pd
import numpy as np


class TurtleStrategy:
    """
    터틀 트레이딩 전략

    주요 파라미터:
    - entry_period: 진입 시그널 기간 (기본: 20일, 범위: 10-60)
    - exit_period: 청산 시그널 기간 (기본: 10일, 범위: 5-30)
    - atr_period: ATR 계산 기간 (기본: 20일)
    - risk_per_trade: 거래당 리스크 비율 (기본: 0.02 = 2%)
    - max_units: 최대 추가 진입 유닛 수 (기본: 4)
    - unit_add_atr: 추가 진입 ATR 배수 (기본: 0.5)
    """

    def __init__(self,
                 entry_period=20,
                 exit_period=10,
                 atr_period=20,
                 risk_per_trade=0.02,
                 max_units=4,
                 unit_add_atr=0.5):
        self.entry_period = entry_period
        self.exit_period = exit_period
        self.atr_period = atr_period
        self.risk_per_trade = risk_per_trade
        self.max_units = max_units
        self.unit_add_atr = unit_add_atr

    def calculate_signals(self, data):
        """
        매매 시그널 계산

        Parameters:
        -----------
        data : pd.DataFrame
            가격 데이터 (high, low, close 포함)

        Returns:
        --------
        pd.DataFrame
            시그널이 추가된 데이터
        """
        df = data.copy()

        # Donchian Channel 계산
        df['entry_high'] = df['high'].rolling(window=self.entry_period).max()
        df['entry_low'] = df['low'].rolling(window=self.entry_period).min()
        df['exit_high'] = df['high'].rolling(window=self.exit_period).max()
        df['exit_low'] = df['low'].rolling(window=self.exit_period).min()

        # ATR 계산
        df['h-l'] = df['high'] - df['low']
        df['h-pc'] = abs(df['high'] - df['close'].shift(1))
        df['l-pc'] = abs(df['low'] - df['close'].shift(1))
        df['tr'] = df[['h-l', 'h-pc', 'l-pc']].max(axis=1)
        df['atr'] = df['tr'].rolling(window=self.atr_period).mean()

        # 진입 시그널
        df['long_entry'] = df['close'] > df['entry_high'].shift(1)
        df['short_entry'] = df['close'] < df['entry_low'].shift(1)

        # 청산 시그널
        df['long_exit'] = df['close'] < df['exit_low'].shift(1)
        df['short_exit'] = df['close'] > df['exit_high'].shift(1)

        # 중간 계산 컬럼 제거
        df.drop(['h-l', 'h-pc', 'l-pc', 'tr'], axis=1, inplace=True)

        return df

    def get_params(self):
        """현재 파라미터 반환"""
        return {
            'entry_period': self.entry_period,
            'exit_period': self.exit_period,
            'atr_period': self.atr_period,
            'risk_per_trade': self.risk_per_trade,
            'max_units': self.max_units,
            'unit_add_atr': self.unit_add_atr
        }
