# backtest/backtester.py

import pandas as pd
from dataclasses import dataclass

@dataclass
class BacktestResult:
    equity_curve: pd.Series
    trades: pd.DataFrame
    stats: dict


def run_long_only_backtest(
    df: pd.DataFrame,
    initial_capital: float = 10000.0,
    trading_cost_bp: float = 10.0,  # basis points, 10 bp = 0.1%
) -> BacktestResult:
    """
    df must have columns: 'price', 'position' (0 or 1).
    Simple long/cash backtest with proportional trading costs.
    """
    data = df.copy()

    # Shift position by 1 day so today's close is applied to yesterday's signal
    # (avoid look-ahead bias)
    data["position_shifted"] = data["position"].shift(1).fillna(0)

    # Returns of the asset
    data["ret"] = data["price"].pct_change().fillna(0.0)

    # Strategy return = asset return * position_prev_day
    data["strategy_ret_gross"] = data["ret"] * data["position_shifted"]

    # Turnover = abs(change in position)
    data["turnover"] = data["position_shifted"].diff().abs().fillna(
        data["position_shifted"].abs()
    )

    # Transaction costs proportional to turnover
    trading_cost_rate = trading_cost_bp / 10000.0
    data["transaction_cost"] = data["turnover"] * trading_cost_rate

    # Net daily return
    data["strategy_ret_net"] = data["strategy_ret_gross"] - data["transaction_cost"]

    # Equity curve
    data["equity"] = initial_capital * (1.0 + data["strategy_ret_net"]).cumprod()

    # Simple trade log: where position changes
    trade_mask = data["turnover"] > 0
    trades = data.loc[trade_mask, ["price", "position_shifted", "turnover"]].copy()
    trades.rename(columns={"position_shifted": "new_position"}, inplace=True)

    # Basic stats
    equity = data["equity"]
    total_return = equity.iloc[-1] / equity.iloc[0] - 1.0
    annual_factor = 252  # trading days in a year
    daily_ret = data["strategy_ret_net"]
    annual_return = (1 + daily_ret.mean()) ** annual_factor - 1
    annual_vol = daily_ret.std() * (annual_factor ** 0.5)
    sharpe = annual_return / annual_vol if annual_vol > 0 else float("nan")
    max_drawdown = _max_drawdown(equity)

    stats = {
        "initial_capital": initial_capital,
        "final_equity": float(equity.iloc[-1]),
        "total_return": float(total_return),
        "annual_return": float(annual_return),
        "annual_vol": float(annual_vol),
        "sharpe": float(sharpe),
        "max_drawdown": float(max_drawdown),
        "n_trades": int(trades.shape[0]),
    }

    return BacktestResult(
        equity_curve=equity,
        trades=trades,
        stats=stats,
    )


def _max_drawdown(equity: pd.Series) -> float:
    """
    Max drawdown as a fraction (e.g., 0.25 = 25%).
    """
    roll_max = equity.cummax()
    drawdown = equity / roll_max - 1.0
    return drawdown.min()
