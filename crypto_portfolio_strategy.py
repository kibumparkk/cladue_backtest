"""
암호화폐 포트폴리오 전략 비교 스크립트
- 전략: Turtle Trading, RSI55, SMA30
- 종목: BTC, ETH, ADA, XRP
- 동일 비중 포트폴리오 전략 비교
"""

import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# 한글 폰트 설정
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False


class CryptoStrategyBacktest:
    """암호화폐 전략 백테스팅 클래스"""

    def __init__(self, symbols, start_date, end_date, initial_capital=10000):
        """
        Args:
            symbols: 거래할 암호화폐 티커 리스트
            start_date: 백테스팅 시작일
            end_date: 백테스팅 종료일
            initial_capital: 초기 자본금
        """
        self.symbols = symbols
        self.start_date = start_date
        self.end_date = end_date
        self.initial_capital = initial_capital
        self.data = {}

    def download_data(self):
        """암호화폐 데이터 다운로드"""
        print("암호화폐 데이터 다운로드 중...")
        for symbol in self.symbols:
            ticker = f"{symbol}-USD"
            print(f"  {symbol} 다운로드 중...")
            df = yf.download(ticker, start=self.start_date, end=self.end_date, progress=False)
            if not df.empty:
                self.data[symbol] = df
            else:
                print(f"  경고: {symbol} 데이터를 가져올 수 없습니다.")
        print(f"총 {len(self.data)}개 종목 데이터 다운로드 완료\n")

    def calculate_indicators(self, df):
        """기술적 지표 계산"""
        # SMA
        df['SMA20'] = df['Close'].rolling(window=20).mean()
        df['SMA30'] = df['Close'].rolling(window=30).mean()
        df['SMA50'] = df['Close'].rolling(window=50).mean()

        # RSI
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))

        # ATR (Turtle Trading용)
        high_low = df['High'] - df['Low']
        high_close = np.abs(df['High'] - df['Close'].shift())
        low_close = np.abs(df['Low'] - df['Close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        df['TR'] = ranges.max(axis=1)
        df['ATR'] = df['TR'].rolling(window=20).mean()

        # Donchian Channel (Turtle Trading용)
        df['Highest20'] = df['High'].rolling(window=20).max()
        df['Lowest20'] = df['Low'].rolling(window=20).min()
        df['Highest10'] = df['High'].rolling(window=10).max()
        df['Lowest10'] = df['Low'].rolling(window=10).min()

        return df

    def turtle_trading_strategy(self, symbol):
        """터틀 트레이딩 전략"""
        df = self.data[symbol].copy()
        df = self.calculate_indicators(df)

        position = 0  # 0: 없음, 1: 롱
        entry_price = 0
        equity = self.initial_capital
        equity_curve = []

        for i in range(len(df)):
            if i < 20:  # 충분한 데이터가 없으면 스킵
                equity_curve.append(equity)
                continue

            current_price = df['Close'].iloc[i]
            highest_20 = df['Highest20'].iloc[i-1]
            lowest_10 = df['Lowest10'].iloc[i-1]

            # 진입 신호: 20일 최고가 돌파
            if position == 0 and current_price > highest_20:
                position = 1
                entry_price = current_price

            # 청산 신호: 10일 최저가 하향 돌파
            elif position == 1 and current_price < lowest_10:
                position = 0
                returns = (current_price - entry_price) / entry_price
                equity = equity * (1 + returns)

            # 포지션이 있을 때 평가 손익 반영
            if position == 1:
                current_equity = equity * (current_price / entry_price)
                equity_curve.append(current_equity)
            else:
                equity_curve.append(equity)

        return pd.Series(equity_curve, index=df.index)

    def rsi55_strategy(self, symbol):
        """RSI 55 전략 (RSI > 55 매수, RSI < 45 매도)"""
        df = self.data[symbol].copy()
        df = self.calculate_indicators(df)

        position = 0
        entry_price = 0
        equity = self.initial_capital
        equity_curve = []

        for i in range(len(df)):
            if i < 14:  # RSI 계산을 위한 최소 데이터
                equity_curve.append(equity)
                continue

            current_price = df['Close'].iloc[i]
            rsi = df['RSI'].iloc[i]

            # 진입 신호: RSI > 55
            if position == 0 and rsi > 55:
                position = 1
                entry_price = current_price

            # 청산 신호: RSI < 45
            elif position == 1 and rsi < 45:
                position = 0
                returns = (current_price - entry_price) / entry_price
                equity = equity * (1 + returns)

            # 포지션이 있을 때 평가 손익 반영
            if position == 1:
                current_equity = equity * (current_price / entry_price)
                equity_curve.append(current_equity)
            else:
                equity_curve.append(equity)

        return pd.Series(equity_curve, index=df.index)

    def sma30_strategy(self, symbol):
        """SMA30 전략 (가격 > SMA30 매수, 가격 < SMA30 매도)"""
        df = self.data[symbol].copy()
        df = self.calculate_indicators(df)

        position = 0
        entry_price = 0
        equity = self.initial_capital
        equity_curve = []

        for i in range(len(df)):
            if i < 30:  # SMA30 계산을 위한 최소 데이터
                equity_curve.append(equity)
                continue

            current_price = df['Close'].iloc[i]
            sma30 = df['SMA30'].iloc[i]

            # 진입 신호: 가격 > SMA30
            if position == 0 and current_price > sma30:
                position = 1
                entry_price = current_price

            # 청산 신호: 가격 < SMA30
            elif position == 1 and current_price < sma30:
                position = 0
                returns = (current_price - entry_price) / entry_price
                equity = equity * (1 + returns)

            # 포지션이 있을 때 평가 손익 반영
            if position == 1:
                current_equity = equity * (current_price / entry_price)
                equity_curve.append(current_equity)
            else:
                equity_curve.append(equity)

        return pd.Series(equity_curve, index=df.index)

    def calculate_metrics(self, equity_curve):
        """성과 지표 계산"""
        # 수익률
        total_return = (equity_curve.iloc[-1] / equity_curve.iloc[0] - 1) * 100

        # 연간 수익률
        days = (equity_curve.index[-1] - equity_curve.index[0]).days
        annual_return = ((equity_curve.iloc[-1] / equity_curve.iloc[0]) ** (365 / days) - 1) * 100

        # 최대 낙폭 (Maximum Drawdown)
        cummax = equity_curve.cummax()
        drawdown = (equity_curve - cummax) / cummax * 100
        max_drawdown = drawdown.min()

        # 샤프 비율
        returns = equity_curve.pct_change().dropna()
        if returns.std() > 0:
            sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252)
        else:
            sharpe_ratio = 0

        return {
            'Total Return (%)': total_return,
            'Annual Return (%)': annual_return,
            'Max Drawdown (%)': max_drawdown,
            'Sharpe Ratio': sharpe_ratio,
            'Final Equity': equity_curve.iloc[-1]
        }

    def equal_weight_portfolio(self, strategy_func):
        """동일 비중 포트폴리오 전략"""
        portfolio_equity = None

        for symbol in self.data.keys():
            equity_curve = strategy_func(symbol)

            # 각 종목에 동일 비중 할당
            if portfolio_equity is None:
                portfolio_equity = equity_curve / len(self.data)
            else:
                portfolio_equity = portfolio_equity + (equity_curve / len(self.data))

        return portfolio_equity

    def run_all_strategies(self):
        """모든 전략 실행 및 비교"""
        results = {}
        equity_curves = {}

        print("=" * 80)
        print("전략별 성과 분석")
        print("=" * 80)

        # 각 전략에 대해 개별 종목 및 포트폴리오 백테스팅
        strategies = {
            'Turtle Trading': self.turtle_trading_strategy,
            'RSI55': self.rsi55_strategy,
            'SMA30': self.sma30_strategy
        }

        for strategy_name, strategy_func in strategies.items():
            print(f"\n[{strategy_name} 전략]")
            print("-" * 80)

            # 개별 종목 백테스팅
            for symbol in self.data.keys():
                equity_curve = strategy_func(symbol)
                metrics = self.calculate_metrics(equity_curve)

                key = f"{strategy_name}_{symbol}"
                results[key] = metrics
                equity_curves[key] = equity_curve

                print(f"{symbol:6s} | 수익률: {metrics['Total Return (%)']:8.2f}% | "
                      f"연간수익률: {metrics['Annual Return (%)']:7.2f}% | "
                      f"MDD: {metrics['Max Drawdown (%)']:7.2f}% | "
                      f"Sharpe: {metrics['Sharpe Ratio']:6.2f}")

            # 동일 비중 포트폴리오
            portfolio_equity = self.equal_weight_portfolio(strategy_func)
            portfolio_metrics = self.calculate_metrics(portfolio_equity)

            key = f"{strategy_name}_Portfolio"
            results[key] = portfolio_metrics
            equity_curves[key] = portfolio_equity

            print(f"{'Portfolio':6s} | 수익률: {portfolio_metrics['Total Return (%)']:8.2f}% | "
                  f"연간수익률: {portfolio_metrics['Annual Return (%)']:7.2f}% | "
                  f"MDD: {portfolio_metrics['Max Drawdown (%)']:7.2f}% | "
                  f"Sharpe: {portfolio_metrics['Sharpe Ratio']:6.2f}")

        return results, equity_curves

    def plot_comparison(self, equity_curves):
        """전략 비교 차트 생성"""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))

        # 1. Turtle Trading 전략 비교
        ax1 = axes[0, 0]
        for symbol in self.data.keys():
            key = f"Turtle Trading_{symbol}"
            if key in equity_curves:
                normalized = equity_curves[key] / equity_curves[key].iloc[0] * 100
                ax1.plot(normalized.index, normalized, label=symbol, alpha=0.7)

        portfolio_key = "Turtle Trading_Portfolio"
        if portfolio_key in equity_curves:
            normalized = equity_curves[portfolio_key] / equity_curves[portfolio_key].iloc[0] * 100
            ax1.plot(normalized.index, normalized, label='Portfolio', linewidth=2.5, color='black')

        ax1.set_title('Turtle Trading Strategy', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Normalized Equity (Initial = 100)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        # 2. RSI55 전략 비교
        ax2 = axes[0, 1]
        for symbol in self.data.keys():
            key = f"RSI55_{symbol}"
            if key in equity_curves:
                normalized = equity_curves[key] / equity_curves[key].iloc[0] * 100
                ax2.plot(normalized.index, normalized, label=symbol, alpha=0.7)

        portfolio_key = "RSI55_Portfolio"
        if portfolio_key in equity_curves:
            normalized = equity_curves[portfolio_key] / equity_curves[portfolio_key].iloc[0] * 100
            ax2.plot(normalized.index, normalized, label='Portfolio', linewidth=2.5, color='black')

        ax2.set_title('RSI55 Strategy', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Normalized Equity (Initial = 100)')
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        # 3. SMA30 전략 비교
        ax3 = axes[1, 0]
        for symbol in self.data.keys():
            key = f"SMA30_{symbol}"
            if key in equity_curves:
                normalized = equity_curves[key] / equity_curves[key].iloc[0] * 100
                ax3.plot(normalized.index, normalized, label=symbol, alpha=0.7)

        portfolio_key = "SMA30_Portfolio"
        if portfolio_key in equity_curves:
            normalized = equity_curves[portfolio_key] / equity_curves[portfolio_key].iloc[0] * 100
            ax3.plot(normalized.index, normalized, label='Portfolio', linewidth=2.5, color='black')

        ax3.set_title('SMA30 Strategy', fontsize=12, fontweight='bold')
        ax3.set_xlabel('Date')
        ax3.set_ylabel('Normalized Equity (Initial = 100)')
        ax3.legend()
        ax3.grid(True, alpha=0.3)

        # 4. 포트폴리오 전략 비교
        ax4 = axes[1, 1]
        for strategy in ['Turtle Trading', 'RSI55', 'SMA30']:
            portfolio_key = f"{strategy}_Portfolio"
            if portfolio_key in equity_curves:
                normalized = equity_curves[portfolio_key] / equity_curves[portfolio_key].iloc[0] * 100
                ax4.plot(normalized.index, normalized, label=strategy, linewidth=2)

        ax4.set_title('Portfolio Strategy Comparison', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Date')
        ax4.set_ylabel('Normalized Equity (Initial = 100)')
        ax4.legend()
        ax4.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig('crypto_portfolio_comparison.png', dpi=300, bbox_inches='tight')
        print("\n차트가 'crypto_portfolio_comparison.png'로 저장되었습니다.")
        plt.close()

        # 성과 지표 비교 차트
        self.plot_metrics_comparison(equity_curves)

    def plot_metrics_comparison(self, equity_curves):
        """성과 지표 비교 차트"""
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))

        strategies = ['Turtle Trading', 'RSI55', 'SMA30']
        portfolio_metrics = {
            'Total Return (%)': [],
            'Annual Return (%)': [],
            'Max Drawdown (%)': [],
            'Sharpe Ratio': []
        }

        for strategy in strategies:
            portfolio_key = f"{strategy}_Portfolio"
            if portfolio_key in equity_curves:
                metrics = self.calculate_metrics(equity_curves[portfolio_key])
                portfolio_metrics['Total Return (%)'].append(metrics['Total Return (%)'])
                portfolio_metrics['Annual Return (%)'].append(metrics['Annual Return (%)'])
                portfolio_metrics['Max Drawdown (%)'].append(metrics['Max Drawdown (%)'])
                portfolio_metrics['Sharpe Ratio'].append(metrics['Sharpe Ratio'])

        # 수익률 비교
        ax1 = axes[0, 0]
        ax1.bar(strategies, portfolio_metrics['Total Return (%)'], color=['#2E86AB', '#A23B72', '#F18F01'])
        ax1.set_title('Total Return Comparison', fontweight='bold')
        ax1.set_ylabel('Total Return (%)')
        ax1.grid(True, alpha=0.3, axis='y')

        # 연간 수익률 비교
        ax2 = axes[0, 1]
        ax2.bar(strategies, portfolio_metrics['Annual Return (%)'], color=['#2E86AB', '#A23B72', '#F18F01'])
        ax2.set_title('Annual Return Comparison', fontweight='bold')
        ax2.set_ylabel('Annual Return (%)')
        ax2.grid(True, alpha=0.3, axis='y')

        # 최대 낙폭 비교
        ax3 = axes[1, 0]
        ax3.bar(strategies, portfolio_metrics['Max Drawdown (%)'], color=['#2E86AB', '#A23B72', '#F18F01'])
        ax3.set_title('Maximum Drawdown Comparison', fontweight='bold')
        ax3.set_ylabel('Max Drawdown (%)')
        ax3.grid(True, alpha=0.3, axis='y')

        # 샤프 비율 비교
        ax4 = axes[1, 1]
        ax4.bar(strategies, portfolio_metrics['Sharpe Ratio'], color=['#2E86AB', '#A23B72', '#F18F01'])
        ax4.set_title('Sharpe Ratio Comparison', fontweight='bold')
        ax4.set_ylabel('Sharpe Ratio')
        ax4.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        plt.savefig('portfolio_metrics_comparison.png', dpi=300, bbox_inches='tight')
        print("성과 지표 비교 차트가 'portfolio_metrics_comparison.png'로 저장되었습니다.")
        plt.close()


def main():
    """메인 함수"""
    print("=" * 80)
    print("암호화폐 포트폴리오 전략 비교 백테스팅")
    print("=" * 80)
    print("전략: Turtle Trading, RSI55, SMA30")
    print("종목: BTC, ETH, ADA, XRP")
    print("=" * 80)

    # 설정
    symbols = ['BTC', 'ETH', 'ADA', 'XRP']
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*3)  # 3년 데이터
    initial_capital = 10000

    print(f"\n백테스팅 기간: {start_date.strftime('%Y-%m-%d')} ~ {end_date.strftime('%Y-%m-%d')}")
    print(f"초기 자본금: ${initial_capital:,}\n")

    # 백테스팅 실행
    backtest = CryptoStrategyBacktest(symbols, start_date, end_date, initial_capital)
    backtest.download_data()

    if len(backtest.data) == 0:
        print("데이터를 다운로드할 수 없습니다. 프로그램을 종료합니다.")
        return

    results, equity_curves = backtest.run_all_strategies()

    # 결과 시각화
    print("\n" + "=" * 80)
    print("차트 생성 중...")
    print("=" * 80)
    backtest.plot_comparison(equity_curves)

    # 포트폴리오 전략 요약
    print("\n" + "=" * 80)
    print("포트폴리오 전략 요약")
    print("=" * 80)

    portfolio_summary = []
    for strategy in ['Turtle Trading', 'RSI55', 'SMA30']:
        key = f"{strategy}_Portfolio"
        if key in results:
            metrics = results[key]
            portfolio_summary.append({
                'Strategy': strategy,
                'Total Return (%)': metrics['Total Return (%)'],
                'Annual Return (%)': metrics['Annual Return (%)'],
                'Max Drawdown (%)': metrics['Max Drawdown (%)'],
                'Sharpe Ratio': metrics['Sharpe Ratio']
            })

    df_summary = pd.DataFrame(portfolio_summary)
    print(df_summary.to_string(index=False))

    # CSV로 저장
    df_summary.to_csv('portfolio_strategy_summary.csv', index=False)
    print("\n포트폴리오 요약이 'portfolio_strategy_summary.csv'로 저장되었습니다.")

    print("\n" + "=" * 80)
    print("백테스팅 완료!")
    print("=" * 80)


if __name__ == "__main__":
    main()
