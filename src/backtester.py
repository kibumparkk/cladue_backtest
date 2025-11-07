"""
백테스팅 엔진
"""
import pandas as pd
import numpy as np


class Backtester:
    """터틀 트레이딩 전략 백테스팅 엔진"""

    def __init__(self, initial_capital=100000, commission=0.001):
        """
        Parameters:
        -----------
        initial_capital : float
            초기 자본금
        commission : float
            거래 수수료 비율 (0.001 = 0.1%)
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.trades = []
        self.equity_curve = []

    def run(self, data, strategy):
        """
        백테스트 실행

        Parameters:
        -----------
        data : pd.DataFrame
            시그널이 포함된 가격 데이터
        strategy : TurtleStrategy
            터틀 전략 객체

        Returns:
        --------
        dict
            백테스트 결과 (수익률, 샤프 비율, MDD 등)
        """
        df = data.copy()

        # 초기화
        capital = self.initial_capital
        position = 0  # 포지션 (양수: 롱, 음수: 숏, 0: 노포지션)
        units = 0  # 현재 유닛 수
        entry_price = 0
        last_unit_price = 0

        equity = []
        daily_returns = []

        for i in range(len(df)):
            if i < strategy.atr_period:
                equity.append(capital)
                daily_returns.append(0)
                continue

            row = df.iloc[i]
            current_price = row['close']
            atr = row['atr']

            # 포지션이 없을 때
            if position == 0:
                # 롱 진입
                if row['long_entry'] and not np.isnan(atr):
                    unit_size = (capital * strategy.risk_per_trade) / atr
                    position = unit_size
                    units = 1
                    entry_price = current_price
                    last_unit_price = current_price
                    capital -= current_price * unit_size * (1 + self.commission)

                    self.trades.append({
                        'date': df.index[i],
                        'type': 'LONG_ENTRY',
                        'price': current_price,
                        'size': unit_size,
                        'units': units
                    })

                # 숏 진입
                elif row['short_entry'] and not np.isnan(atr):
                    unit_size = (capital * strategy.risk_per_trade) / atr
                    position = -unit_size
                    units = 1
                    entry_price = current_price
                    last_unit_price = current_price
                    capital += current_price * unit_size * (1 - self.commission)

                    self.trades.append({
                        'date': df.index[i],
                        'type': 'SHORT_ENTRY',
                        'price': current_price,
                        'size': unit_size,
                        'units': units
                    })

            # 롱 포지션
            elif position > 0:
                # 추가 진입 (피라미딩)
                if (units < strategy.max_units and
                    current_price >= last_unit_price + (strategy.unit_add_atr * atr) and
                    not np.isnan(atr)):
                    unit_size = (capital * strategy.risk_per_trade) / atr
                    position += unit_size
                    units += 1
                    last_unit_price = current_price
                    capital -= current_price * unit_size * (1 + self.commission)

                    self.trades.append({
                        'date': df.index[i],
                        'type': 'LONG_ADD',
                        'price': current_price,
                        'size': unit_size,
                        'units': units
                    })

                # 청산
                if row['long_exit']:
                    capital += current_price * position * (1 - self.commission)

                    self.trades.append({
                        'date': df.index[i],
                        'type': 'LONG_EXIT',
                        'price': current_price,
                        'size': position,
                        'units': 0
                    })

                    position = 0
                    units = 0
                    entry_price = 0
                    last_unit_price = 0

            # 숏 포지션
            elif position < 0:
                # 추가 진입 (피라미딩)
                if (units < strategy.max_units and
                    current_price <= last_unit_price - (strategy.unit_add_atr * atr) and
                    not np.isnan(atr)):
                    unit_size = (capital * strategy.risk_per_trade) / atr
                    position -= unit_size
                    units += 1
                    last_unit_price = current_price
                    capital += current_price * unit_size * (1 - self.commission)

                    self.trades.append({
                        'date': df.index[i],
                        'type': 'SHORT_ADD',
                        'price': current_price,
                        'size': unit_size,
                        'units': units
                    })

                # 청산
                if row['short_exit']:
                    capital -= current_price * abs(position) * (1 + self.commission)

                    self.trades.append({
                        'date': df.index[i],
                        'type': 'SHORT_EXIT',
                        'price': current_price,
                        'size': position,
                        'units': 0
                    })

                    position = 0
                    units = 0
                    entry_price = 0
                    last_unit_price = 0

            # 현재 자산 계산
            current_equity = capital
            if position > 0:
                current_equity += current_price * position
            elif position < 0:
                current_equity += (entry_price - current_price) * abs(position) + entry_price * abs(position)

            equity.append(current_equity)

            # 일간 수익률
            if len(equity) > 1:
                daily_return = (equity[-1] - equity[-2]) / equity[-2]
                daily_returns.append(daily_return)
            else:
                daily_returns.append(0)

        # 결과 계산
        self.equity_curve = equity
        final_capital = equity[-1]
        total_return = (final_capital - self.initial_capital) / self.initial_capital

        # 샤프 비율 (연율화, 무위험 수익률 0 가정)
        daily_returns_array = np.array(daily_returns)
        if len(daily_returns_array) > 0 and np.std(daily_returns_array) > 0:
            sharpe_ratio = np.mean(daily_returns_array) / np.std(daily_returns_array) * np.sqrt(252)
        else:
            sharpe_ratio = 0

        # MDD (Maximum Drawdown)
        equity_array = np.array(equity)
        running_max = np.maximum.accumulate(equity_array)
        drawdown = (equity_array - running_max) / running_max
        max_drawdown = np.min(drawdown)

        # 승률
        winning_trades = 0
        total_trades = 0

        for i in range(len(self.trades)):
            if 'EXIT' in self.trades[i]['type']:
                total_trades += 1
                # 이전 진입 거래들 찾기
                entry_prices = []
                j = i - 1
                while j >= 0 and 'EXIT' not in self.trades[j]['type']:
                    entry_prices.append(self.trades[j]['price'])
                    j -= 1

                if len(entry_prices) > 0:
                    avg_entry = np.mean(entry_prices)
                    exit_price = self.trades[i]['price']

                    if 'LONG' in self.trades[i]['type']:
                        if exit_price > avg_entry:
                            winning_trades += 1
                    elif 'SHORT' in self.trades[i]['type']:
                        if exit_price < avg_entry:
                            winning_trades += 1

        win_rate = winning_trades / total_trades if total_trades > 0 else 0

        return {
            'total_return': total_return,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': total_trades,
            'final_capital': final_capital,
            'equity_curve': equity
        }

    def get_trades(self):
        """거래 내역 반환"""
        return pd.DataFrame(self.trades)
