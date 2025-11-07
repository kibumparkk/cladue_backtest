"""
터틀 트레이딩 전략 BTC 백테스팅 및 파라미터 최적화 메인 스크립트
"""
import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
from datetime import datetime

from src.data_loader_simple import BTCDataLoader
from src.turtle_strategy import TurtleStrategy
from src.backtester import Backtester
from src.optimizer import ParameterOptimizer
from src.visualizer import ResultVisualizer


def main():
    print("=" * 80)
    print("터틀 트레이딩 전략 - BTC 백테스팅 및 파라미터 최적화")
    print("=" * 80)
    print()

    # 1. 데이터 로드
    print("[1/6] BTC 데이터 다운로드 중...")
    loader = BTCDataLoader('BTC-USD')
    data = loader.download_data(period='5y')  # 최근 5년 데이터
    data = loader.add_indicators()
    print(f"   - 데이터 기간: {data.index[0].strftime('%Y-%m-%d')} ~ {data.index[-1].strftime('%Y-%m-%d')}")
    print(f"   - 총 데이터 포인트: {len(data):,}개")
    print()

    # 2. 파라미터 최적화
    print("[2/6] 파라미터 최적화 시작...")
    initial_capital = 100000
    commission = 0.001

    optimizer = ParameterOptimizer(
        data=data,
        initial_capital=initial_capital,
        commission=commission
    )

    # 최적화 실행 (그리드 서치)
    best_params, results_df = optimizer.optimize(
        entry_periods=[10, 20, 30, 40, 55],
        exit_periods=[5, 10, 15, 20],
        atr_periods=[14, 20, 30],
        risk_levels=[0.01, 0.02, 0.03],
        max_units_list=[2, 4, 6],
        unit_add_atrs=[0.5, 1.0],
        metric='sharpe_ratio'  # Sharpe Ratio 기준으로 최적화
    )

    print()
    print("[3/6] 최적화 완료!")
    print(f"   - 테스트된 전략 수: {len(results_df):,}개")
    print()

    # 3. 최적 파라미터 출력
    print("=" * 80)
    print("최적 파라미터 (Sharpe Ratio 기준)")
    print("=" * 80)
    print(f"진입 기간 (Entry Period):        {best_params['entry_period']}일")
    print(f"청산 기간 (Exit Period):         {best_params['exit_period']}일")
    print(f"ATR 기간 (ATR Period):           {best_params['atr_period']}일")
    print(f"거래당 리스크 (Risk per Trade):  {best_params['risk_per_trade']*100:.1f}%")
    print(f"최대 유닛 수 (Max Units):        {best_params['max_units']}개")
    print(f"추가진입 ATR (Unit Add ATR):     {best_params['unit_add_atr']}x")
    print()
    print("=" * 80)
    print("백테스팅 성과 지표")
    print("=" * 80)
    print(f"총 수익률 (Total Return):        {best_params['total_return']*100:,.2f}%")
    print(f"샤프 비율 (Sharpe Ratio):        {best_params['sharpe_ratio']:.3f}")
    print(f"최대 낙폭 (Max Drawdown):        {best_params['max_drawdown']*100:.2f}%")
    print(f"승률 (Win Rate):                 {best_params['win_rate']*100:.2f}%")
    print(f"총 거래 횟수 (Total Trades):     {best_params['total_trades']:,}회")
    print(f"최종 자산 (Final Capital):       ${best_params['final_capital']:,.2f}")
    print(f"초기 자산 (Initial Capital):     ${initial_capital:,.2f}")
    print("=" * 80)
    print()

    # 4. 통계 분석
    print("[4/6] 전체 결과 통계 분석...")
    print()
    print("전체 테스트 결과 요약:")
    print("-" * 80)

    stats = results_df.describe()

    print(f"총 수익률 평균: {results_df['total_return'].mean()*100:.2f}% "
          f"(최소: {results_df['total_return'].min()*100:.2f}%, "
          f"최대: {results_df['total_return'].max()*100:.2f}%)")

    print(f"샤프 비율 평균: {results_df['sharpe_ratio'].mean():.3f} "
          f"(최소: {results_df['sharpe_ratio'].min():.3f}, "
          f"최대: {results_df['sharpe_ratio'].max():.3f})")

    print(f"최대 낙폭 평균: {results_df['max_drawdown'].mean()*100:.2f}% "
          f"(최소: {results_df['max_drawdown'].min()*100:.2f}%, "
          f"최대: {results_df['max_drawdown'].max()*100:.2f}%)")

    print(f"승률 평균: {results_df['win_rate'].mean()*100:.2f}% "
          f"(최소: {results_df['win_rate'].min()*100:.2f}%, "
          f"최대: {results_df['win_rate'].max()*100:.2f}%)")
    print("-" * 80)
    print()

    # 5. 상위 전략 출력
    print("[5/6] 상위 10개 전략 (Sharpe Ratio 기준):")
    print()
    top_10 = results_df.nlargest(10, 'sharpe_ratio')

    print(f"{'순위':<6}{'진입기간':<10}{'청산기간':<10}{'ATR':<8}{'리스크':<10}"
          f"{'유닛':<8}{'수익률':<12}{'샤프':<10}{'MDD':<12}{'승률':<10}")
    print("-" * 100)

    for idx, (i, row) in enumerate(top_10.iterrows(), 1):
        print(f"{idx:<6}{row['entry_period']:<10}{row['exit_period']:<10}"
              f"{row['atr_period']:<8}{row['risk_per_trade']*100:<9.1f}%"
              f"{row['max_units']:<8}{row['total_return']*100:<11.2f}%"
              f"{row['sharpe_ratio']:<10.3f}{row['max_drawdown']*100:<11.2f}%"
              f"{row['win_rate']*100:<9.2f}%")
    print()

    # 6. 시각화
    print("[6/6] 결과 시각화 생성 중...")
    visualizer = ResultVisualizer(results_df)

    # 자산 곡선
    visualizer.plot_equity_curve(
        best_params['equity_curve'],
        initial_capital,
        save_path='equity_curve.png'
    )

    # 낙폭 차트
    visualizer.plot_drawdown(
        best_params['equity_curve'],
        save_path='drawdown.png'
    )

    # 메트릭 분포
    visualizer.plot_metrics_distribution(save_path='metrics_distribution.png')

    # 파라미터 히트맵
    visualizer.plot_parameter_heatmap(
        'entry_period',
        'exit_period',
        metric='sharpe_ratio',
        save_path='heatmap_entry_exit.png'
    )

    # 상위 전략 비교
    visualizer.plot_top_strategies(
        n=10,
        metric='sharpe_ratio',
        save_path='top_strategies.png'
    )

    print("   - 시각화 완료! (equity_curve.png, drawdown.png 등 생성됨)")
    print()

    # 7. 결과 저장
    results_df.to_csv('optimization_results.csv', index=False)
    print("최적화 결과가 'optimization_results.csv'에 저장되었습니다.")
    print()

    # 최적 파라미터로 재실행하여 거래 내역 저장
    strategy = TurtleStrategy(
        entry_period=best_params['entry_period'],
        exit_period=best_params['exit_period'],
        atr_period=best_params['atr_period'],
        risk_per_trade=best_params['risk_per_trade'],
        max_units=best_params['max_units'],
        unit_add_atr=best_params['unit_add_atr']
    )
    signal_data = strategy.calculate_signals(data)
    backtester = Backtester(initial_capital=initial_capital, commission=commission)
    backtester.run(signal_data, strategy)
    trades_df = backtester.get_trades()
    trades_df.to_csv('best_strategy_trades.csv', index=False)
    print("최적 전략의 거래 내역이 'best_strategy_trades.csv'에 저장되었습니다.")
    print()

    print("=" * 80)
    print("분석 완료!")
    print("=" * 80)


if __name__ == '__main__':
    main()
