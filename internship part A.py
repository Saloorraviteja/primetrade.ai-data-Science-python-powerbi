

import pandas as pd

# Load datasets
historical = pd.read_csv(r"C:\Users\91832\Downloads\historical_data.csv")
sentiment = pd.read_csv(r"C:\Users\91832\Downloads\fear_greed_index.csv")

# Display basic info
summary = {
    "historical_rows": historical.shape[0],
    "historical_columns": historical.shape[1],
    "sentiment_rows": sentiment.shape[0],
    "sentiment_columns": sentiment.shape[1],
}

# Convert timestamps
historical['Timestamp IST'] = pd.to_datetime(historical['Timestamp IST'], errors='coerce')
historical['Timestamp IST'] = historical['Timestamp IST'].dt.date

# Convert sentiment date
# try multiple formats safely
sentiment['date'] = pd.to_datetime(sentiment['date'], errors='coerce').dt.date

# Clean column names
historical.columns = historical.columns.str.strip()
sentiment.columns = sentiment.columns.str.strip()

# Convert Timestamp IST → date
historical['Timestamp IST'] = pd.to_datetime(historical['Timestamp IST'])
historical['date'] = historical['Timestamp IST'].dt.date

# Convert sentiment date
sentiment['date'] = pd.to_datetime(sentiment['date']).dt.date

sentiment_daily = sentiment.groupby('date').first().reset_index()

# Merge datasets
merged = historical.merge(sentiment_daily[['date','classification']], on='date', how='left')

print("Merge Successful ✅")
print(merged.head())

print(historical.columns)

# Create metrics
merged['win'] = merged['Closed PnL'] > 0

daily_metrics = merged.groupby(['date','classification']).agg(
    total_pnl=('Closed PnL','sum'),
    avg_pnl=('Closed PnL','mean'),
    win_rate=('win','mean'),
    trades=('Account','count'),
    avg_size=('Size USD','mean')
).reset_index()

# Compare Fear vs Greed
comparison = merged.groupby('classification').agg(
    total_pnl=('Closed PnL','sum'),
    avg_pnl=('Closed PnL','mean'),
    win_rate=('win','mean'),
    trades=('Account','count'),
    avg_size=('Size USD','mean')
)

summary, comparison.head(), daily_metrics.head()


win_rate = merged.groupby('classification')['win'].mean()
trades_per_day = merged.groupby(['date','classification']).size().reset_index(name='trades')

avg_size = merged.groupby('classification')['Size USD'].mean()
print(avg_size)

print(win_rate)

performance = merged.groupby('classification').agg({

    'Closed PnL':'mean',
    'Size USD':'mean',
    'win':'mean',
    'Account':'count'

}).rename(columns={
    'Closed PnL':'avg_pnl',
    'Size USD':'avg_trade_size',
    'win':'win_rate',
    'Account':'total_trades'
})

print(performance)

merged.to_csv("C:/Users/91832/Downloads/merged_trader_sentiment.csv", index=False)


