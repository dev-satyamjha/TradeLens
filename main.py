import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Core Logic

fgi = pd.read_csv('Data/fear_greed_index.csv')
hl_trades = pd.read_csv('Data/historical_data.csv')

fgi['trade_date'] = pd.to_datetime(fgi['date']).dt.date
hl_trades['Timestamp IST'] = pd.to_datetime(hl_trades['Timestamp IST'], format='%d-%m-%Y %H:%M', errors='coerce')
hl_trades['trade_date'] = hl_trades['Timestamp IST'].dt.date

df = pd.merge(hl_trades, fgi, on='trade_date', how='left')
df = df.dropna(subset=['classification'])
df = df.sort_values(['Account', 'Timestamp IST'])

df['win'] = df['Closed PnL'] > 0
df['loss'] = df['Closed PnL'] < 0
df['Cum_PnL'] = df.groupby('Account')['Closed PnL'].cumsum()
df['Peak_PnL'] = df.groupby('Account')['Cum_PnL'].cummax()
df['Drawdown'] = df['Cum_PnL'] - df['Peak_PnL']

metrics = df.groupby('Account').agg(
    trades=('Trade ID', 'count'),
    win_rate=('win', 'mean'),
    net_pnl=('Closed PnL', 'sum'),
    gross_profit=('Closed PnL', lambda x: x[x > 0].sum()),
    gross_loss=('Closed PnL', lambda x: abs(x[x < 0].sum())),
    avg_win=('Closed PnL', lambda x: x[x > 0].mean() if len(x[x > 0]) > 0 else 0),
    avg_loss=('Closed PnL', lambda x: abs(x[x < 0].mean()) if len(x[x < 0]) > 0 else 0),
    max_dd=('Drawdown', 'min')
).reset_index()

metrics['profit_factor'] = np.where(metrics['gross_loss'] == 0, np.nan, metrics['gross_profit'] / metrics['gross_loss'])
metrics['rr_ratio'] = np.where(metrics['avg_loss'] == 0, np.nan, metrics['avg_win'] / metrics['avg_loss'])

fig = make_subplots(
    rows=2, cols=2,
    subplot_titles=("Cumulative PnL by Account", "PnL Distribution by Sentiment",
                    "Trade Size vs Sentiment (Log)", "Trader Archetypes (PF vs Win Rate)"),
    vertical_spacing=0.15, horizontal_spacing=0.1
)

# Plotting
for account in df['Account'].unique():
    acc_data = df[df['Account'] == account]
    fig.add_trace(go.Scatter(x=acc_data['Timestamp IST'], y=acc_data['Cum_PnL'], mode='lines', name=f"{account[:6]}", opacity=0.7), row=1, col=1)

sentiment_pnl = df.groupby('classification', as_index=False)['Closed PnL'].sum()

color_map = {
    'Extreme Fear': '#e74c3c',
    'Fear': '#e67e22',
    'Neutral': '#95a5a6',
    'Greed': '#2ecc71',
    'Extreme Greed': '#27ae60'
}
sentiment_colors = [color_map.get(val, '#8884d8') for val in sentiment_pnl['classification']]

fig.add_trace(go.Bar(
    x=sentiment_pnl['classification'],
    y=sentiment_pnl['Closed PnL'],
    name="Net PnL",
    marker_color=sentiment_colors
), row=1, col=2)

fig.add_trace(go.Box(
    x=df['classification'],
    y=df['Size USD'],
    name="Trade Size",
    marker_color='#3498db',
    boxpoints='outliers'
), row=2, col=1)

fig.add_trace(go.Scatter(
    x=metrics['win_rate'], y=metrics['profit_factor'], mode='markers',
    marker=dict(
        size=metrics['trades'],
        sizemode='area',
        sizeref=2.*max(metrics['trades'])/(40.**2),
        sizemin=4,
        color=metrics['net_pnl'],
        colorscale='Viridis',
        showscale=True,
        colorbar=dict(title="Net PnL", x=1.02)
    ),
    text=metrics['Account'], name="Traders"
), row=2, col=2)

fig.update_yaxes(type="log", row=2, col=1)
fig.update_layout(
    height=900,
    autosize=True,
    title_text="TradeLens: Web3 Quant Dashboard",
    template="plotly_dark",
    hovermode="closest",
    showlegend=False
)

fig.write_html('Results/Web3_quant_dashboard.html')
print("-"*25)
print("Fear_greed_index:")
print(f"Number of rows: {fgi.shape[0]}\nNumber of cols: {fgi.shape[1]}")
print("-"*25)
print("Historical Data:")
print(f"Number of rows: {hl_trades.shape[0]}\nNumber of cols: {hl_trades.shape[1]}")

print("-"*45)
print(" 📈 EXECUTION SUMMARY")
print("-"*45)
print(f" Total Accounts Analyzed : {len(metrics)}")
print(f" Total Trades Processed  : {metrics['trades'].sum():,}")
print(f" Aggregate Net PnL       : ${metrics['net_pnl'].sum():,.2f}")

top_trader = metrics.loc[metrics['net_pnl'].idxmax()]

print("-"*45)
print("🏆 TOP PERFORMING ACCOUNT")
print("-" * 60)
print(f" Account ID    : {top_trader['Account']}")
print(f" Net Profit    : ${top_trader['net_pnl']:,.2f}")
print(f" Win Rate      : {top_trader['win_rate']*100:.2f}%")
print(f" Profit Factor : {top_trader['profit_factor']:.2f}")
print(f" Max Drawdown  : ${top_trader['max_dd']:,.2f}")
print("-"*60)
print(" ✅ Success: Dashboard generated at 'Results/Web3_quant_dashboard.html'")
