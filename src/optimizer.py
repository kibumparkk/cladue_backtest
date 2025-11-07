"""
파라미터 최적화 모듈
"""
import numpy as np
import pandas as pd
from itertools import product
from tqdm import tqdm
from src.turtle_strategy import TurtleStrategy
from src.backtester import Backtester


class ParameterOptimizer:
    """그리드 서치를 통한 파라미터 최적화"""

    def __init__(self, data, initial_capital=100000, commission=0.001):
        """
        Parameters:
        -----------
        data : pd.DataFrame
            가격 데이터
        initial_capital : float
            초기 자본금
        commission : float
            거래 수수료
        """
        self.data = data
        self.initial_capital = initial_capital
        self.commission = commission
        self.results = []

    def optimize(self,
                 entry_periods=None,
                 exit_periods=None,
                 atr_periods=None,
                 risk_levels=None,
                 max_units_list=None,
                 unit_add_atrs=None,
                 metric='sharpe_ratio'):
        """
        그리드 서치를 통한 파라미터 최적화

        Parameters:
        -----------
        entry_periods : list
            진입 기간 리스트
        exit_periods : list
            청산 기간 리스트
        atr_periods : list
            ATR 기간 리스트
        risk_levels : list
            리스크 레벨 리스트
        max_units_list : list
            최대 유닛 수 리스트
        unit_add_atrs : list
            추가 진입 ATR 배수 리스트
        metric : str
            최적화 기준 ('sharpe_ratio', 'total_return', 'win_rate')

        Returns:
        --------
        dict
            최적 파라미터와 결과
        """
        # 기본값 설정
        if entry_periods is None:
            entry_periods = [10, 20, 30, 40, 55]
        if exit_periods is None:
            exit_periods = [5, 10, 15, 20]
        if atr_periods is None:
            atr_periods = [14, 20, 30]
        if risk_levels is None:
            risk_levels = [0.01, 0.02, 0.03]
        if max_units_list is None:
            max_units_list = [2, 4, 6]
        if unit_add_atrs is None:
            unit_add_atrs = [0.5, 1.0]

        # 모든 조합 생성
        param_combinations = list(product(
            entry_periods,
            exit_periods,
            atr_periods,
            risk_levels,
            max_units_list,
            unit_add_atrs
        ))

        print(f"총 {len(param_combinations)}개의 파라미터 조합을 테스트합니다...")

        best_result = None
        best_metric_value = -np.inf

        # 각 조합에 대해 백테스트 실행
        for params in tqdm(param_combinations, desc="최적화 진행"):
            entry_period, exit_period, atr_period, risk, max_units, unit_add_atr = params

            # exit_period는 entry_period보다 작아야 함
            if exit_period >= entry_period:
                continue

            try:
                # 전략 생성
                strategy = TurtleStrategy(
                    entry_period=entry_period,
                    exit_period=exit_period,
                    atr_period=atr_period,
                    risk_per_trade=risk,
                    max_units=max_units,
                    unit_add_atr=unit_add_atr
                )

                # 시그널 계산
                signal_data = strategy.calculate_signals(self.data)

                # 백테스트 실행
                backtester = Backtester(
                    initial_capital=self.initial_capital,
                    commission=self.commission
                )
                result = backtester.run(signal_data, strategy)

                # 결과 저장
                result_dict = {
                    'entry_period': entry_period,
                    'exit_period': exit_period,
                    'atr_period': atr_period,
                    'risk_per_trade': risk,
                    'max_units': max_units,
                    'unit_add_atr': unit_add_atr,
                    'total_return': result['total_return'],
                    'sharpe_ratio': result['sharpe_ratio'],
                    'max_drawdown': result['max_drawdown'],
                    'win_rate': result['win_rate'],
                    'total_trades': result['total_trades'],
                    'final_capital': result['final_capital']
                }
                self.results.append(result_dict)

                # 최적 결과 업데이트
                metric_value = result[metric]
                if metric_value > best_metric_value:
                    best_metric_value = metric_value
                    best_result = result_dict.copy()
                    best_result['equity_curve'] = result['equity_curve']

            except Exception as e:
                # 에러 발생 시 스킵
                continue

        return best_result, pd.DataFrame(self.results)

    def get_results_df(self):
        """결과를 DataFrame으로 반환"""
        return pd.DataFrame(self.results)
