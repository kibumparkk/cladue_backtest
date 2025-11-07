"""
결과 시각화 모듈
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# 한글 폰트 설정
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False


class ResultVisualizer:
    """백테스팅 결과 시각화"""

    def __init__(self, results_df=None):
        """
        Parameters:
        -----------
        results_df : pd.DataFrame
            최적화 결과 데이터프레임
        """
        self.results_df = results_df

    def plot_equity_curve(self, equity_curve, initial_capital, save_path=None):
        """
        자산 곡선 플롯

        Parameters:
        -----------
        equity_curve : list or array
            자산 곡선 데이터
        initial_capital : float
            초기 자본금
        save_path : str, optional
            저장 경로
        """
        plt.figure(figsize=(14, 7))
        plt.plot(equity_curve, linewidth=2, label='Portfolio Value')
        plt.axhline(y=initial_capital, color='r', linestyle='--', label='Initial Capital')
        plt.title('Equity Curve - Turtle Trading Strategy on BTC', fontsize=16, fontweight='bold')
        plt.xlabel('Trading Days', fontsize=12)
        plt.ylabel('Portfolio Value ($)', fontsize=12)
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()

    def plot_drawdown(self, equity_curve, save_path=None):
        """
        낙폭(Drawdown) 플롯

        Parameters:
        -----------
        equity_curve : list or array
            자산 곡선 데이터
        save_path : str, optional
            저장 경로
        """
        equity_array = np.array(equity_curve)
        running_max = np.maximum.accumulate(equity_array)
        drawdown = (equity_array - running_max) / running_max * 100

        plt.figure(figsize=(14, 7))
        plt.fill_between(range(len(drawdown)), drawdown, 0, color='red', alpha=0.3)
        plt.plot(drawdown, color='darkred', linewidth=1.5)
        plt.title('Drawdown Over Time', fontsize=16, fontweight='bold')
        plt.xlabel('Trading Days', fontsize=12)
        plt.ylabel('Drawdown (%)', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()

    def plot_parameter_heatmap(self, param1, param2, metric='sharpe_ratio', save_path=None):
        """
        파라미터별 성과 히트맵

        Parameters:
        -----------
        param1 : str
            X축 파라미터
        param2 : str
            Y축 파라미터
        metric : str
            표시할 메트릭
        save_path : str, optional
            저장 경로
        """
        if self.results_df is None:
            print("결과 데이터가 없습니다.")
            return

        # 피벗 테이블 생성
        pivot_table = self.results_df.pivot_table(
            values=metric,
            index=param2,
            columns=param1,
            aggfunc='mean'
        )

        plt.figure(figsize=(12, 8))
        sns.heatmap(pivot_table, annot=True, fmt='.3f', cmap='RdYlGn', center=0)
        plt.title(f'{metric.replace("_", " ").title()} by {param1} and {param2}',
                  fontsize=14, fontweight='bold')
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()

    def plot_metrics_distribution(self, save_path=None):
        """
        주요 메트릭 분포 플롯

        Parameters:
        -----------
        save_path : str, optional
            저장 경로
        """
        if self.results_df is None:
            print("결과 데이터가 없습니다.")
            return

        fig, axes = plt.subplots(2, 2, figsize=(15, 10))

        # Total Return 분포
        axes[0, 0].hist(self.results_df['total_return'] * 100, bins=30, edgecolor='black', alpha=0.7)
        axes[0, 0].set_title('Total Return Distribution', fontweight='bold')
        axes[0, 0].set_xlabel('Total Return (%)')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].axvline(self.results_df['total_return'].mean() * 100, color='red',
                           linestyle='--', label='Mean')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)

        # Sharpe Ratio 분포
        axes[0, 1].hist(self.results_df['sharpe_ratio'], bins=30, edgecolor='black',
                        alpha=0.7, color='green')
        axes[0, 1].set_title('Sharpe Ratio Distribution', fontweight='bold')
        axes[0, 1].set_xlabel('Sharpe Ratio')
        axes[0, 1].set_ylabel('Frequency')
        axes[0, 1].axvline(self.results_df['sharpe_ratio'].mean(), color='red',
                           linestyle='--', label='Mean')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)

        # Max Drawdown 분포
        axes[1, 0].hist(self.results_df['max_drawdown'] * 100, bins=30, edgecolor='black',
                        alpha=0.7, color='red')
        axes[1, 0].set_title('Max Drawdown Distribution', fontweight='bold')
        axes[1, 0].set_xlabel('Max Drawdown (%)')
        axes[1, 0].set_ylabel('Frequency')
        axes[1, 0].axvline(self.results_df['max_drawdown'].mean() * 100, color='darkred',
                           linestyle='--', label='Mean')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)

        # Win Rate 분포
        axes[1, 1].hist(self.results_df['win_rate'] * 100, bins=30, edgecolor='black',
                        alpha=0.7, color='blue')
        axes[1, 1].set_title('Win Rate Distribution', fontweight='bold')
        axes[1, 1].set_xlabel('Win Rate (%)')
        axes[1, 1].set_ylabel('Frequency')
        axes[1, 1].axvline(self.results_df['win_rate'].mean() * 100, color='darkblue',
                           linestyle='--', label='Mean')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()

    def plot_top_strategies(self, n=10, metric='sharpe_ratio', save_path=None):
        """
        상위 N개 전략 비교

        Parameters:
        -----------
        n : int
            표시할 전략 수
        metric : str
            정렬 기준 메트릭
        save_path : str, optional
            저장 경로
        """
        if self.results_df is None:
            print("결과 데이터가 없습니다.")
            return

        top_n = self.results_df.nlargest(n, metric).copy()
        top_n['strategy_id'] = range(1, len(top_n) + 1)

        fig, axes = plt.subplots(2, 2, figsize=(16, 10))

        # Sharpe Ratio
        axes[0, 0].barh(top_n['strategy_id'], top_n['sharpe_ratio'], color='green', alpha=0.7)
        axes[0, 0].set_xlabel('Sharpe Ratio')
        axes[0, 0].set_ylabel('Strategy Rank')
        axes[0, 0].set_title('Top Strategies by Sharpe Ratio', fontweight='bold')
        axes[0, 0].invert_yaxis()
        axes[0, 0].grid(True, alpha=0.3)

        # Total Return
        axes[0, 1].barh(top_n['strategy_id'], top_n['total_return'] * 100, color='blue', alpha=0.7)
        axes[0, 1].set_xlabel('Total Return (%)')
        axes[0, 1].set_ylabel('Strategy Rank')
        axes[0, 1].set_title('Top Strategies by Total Return', fontweight='bold')
        axes[0, 1].invert_yaxis()
        axes[0, 1].grid(True, alpha=0.3)

        # Max Drawdown
        axes[1, 0].barh(top_n['strategy_id'], top_n['max_drawdown'] * 100, color='red', alpha=0.7)
        axes[1, 0].set_xlabel('Max Drawdown (%)')
        axes[1, 0].set_ylabel('Strategy Rank')
        axes[1, 0].set_title('Top Strategies - Max Drawdown', fontweight='bold')
        axes[1, 0].invert_yaxis()
        axes[1, 0].grid(True, alpha=0.3)

        # Win Rate
        axes[1, 1].barh(top_n['strategy_id'], top_n['win_rate'] * 100, color='purple', alpha=0.7)
        axes[1, 1].set_xlabel('Win Rate (%)')
        axes[1, 1].set_ylabel('Strategy Rank')
        axes[1, 1].set_title('Top Strategies - Win Rate', fontweight='bold')
        axes[1, 1].invert_yaxis()
        axes[1, 1].grid(True, alpha=0.3)

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
