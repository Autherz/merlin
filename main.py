import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
import vectorbt as vbt
import numpy as np

def fetch_data(ticker: str, start_date: str) -> pd.DataFrame:
    """Downloads historical stock data for a given ticker."""
    print(f"Fetching data for {ticker}...")
    df = yf.download(ticker, start=start_date)
    
    if df.empty:
        raise ValueError(f"No data found for ticker: {ticker}")
        
    df = df[['Close']].copy()
    df['Return'] = df['Close'].pct_change()
    return df

def fetch_data_multi(tickers: list, start_date: str) -> pd.DataFrame:
    """Downloads historical stock data for a given ticker."""
    print(f"Fetching data for {tickers}...")
    df = yf.download(tickers, start=start_date)
    
    if df.empty:
        raise ValueError(f"No data found for ticker: {tickers}")
        
    df = df[['Close']].copy()
    return df

def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Calculates technical indicators for the dataframe."""
    df['SMA20'] = df['Close'].rolling(window=20).mean()
    df['SMA50'] = df['Close'].rolling(window=50).mean()
    df['Vol30'] = df['Return'].rolling(window=30).std()
    return df

def plot_moving_averages(df: pd.DataFrame, ticker: str):
    """Plots Close Price alongside 20 and 50-day SMAs."""
    plt.figure(figsize=(12, 6))
    plt.plot(df['Close'], label='Close Price', color='black', linewidth=1.5)
    plt.plot(df['SMA20'], label='SMA 20', color='#3498db', linestyle='--')
    plt.plot(df['SMA50'], label='SMA 50', color='#e74c3c', linestyle='--')
    
    plt.title(f'{ticker} Stock Price & Moving Averages', fontsize=14)
    plt.xlabel('Date')
    plt.ylabel('Price (USD)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    filename = f"{ticker.replace('-', '_').lower()}_moving_averages.png"
    plt.savefig(filename)
    print(f"Saved plot to {filename}")
    plt.close()

def plot_returns_distribution(df: pd.DataFrame, ticker: str):
    """Plots a histogram of daily returns."""
    plt.figure(figsize=(10, 6))
    df['Return'].hist(bins=50, color='#2ecc71', edgecolor='white', alpha=0.7)
    plt.title(f'{ticker} Daily Returns Distribution', fontsize=14)
    plt.xlabel('Daily Return Percentage')
    plt.ylabel('Frequency')
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    filename = f"{ticker.replace('-', '_').lower()}_returns_distribution.png"
    plt.savefig(filename)
    print(f"Saved plot to {filename}")
    plt.close()

def plot_volatility(df: pd.DataFrame, ticker: str):
    """Plots the 30-day rolling volatility."""
    plt.figure(figsize=(12, 6))
    plt.plot(df['Vol30'], label='30-Day Volatility', color='#f39c12', linewidth=2)
    plt.title(f'{ticker} 30-Day Rolling Volatility', fontsize=14)
    plt.xlabel('Date')
    plt.ylabel('Standard Deviation')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    filename = f"{ticker.replace('-', '_').lower()}_volatility.png"
    plt.savefig(filename)
    print(f"Saved plot to {filename}")
    plt.close()

def null_check(df: pd.DataFrame):
    """Checks for null values in the dataframe."""
    print(df.isnull().sum())

def fill_null(df: pd.DataFrame):
    """Fills null values in the dataframe."""
    return df.ffill()

def null_drop(df: pd.DataFrame):
    """Drops null values from the dataframe."""
    return df.dropna()
def corr(df: pd.DataFrame):
    """Calculates the correlation matrix of the dataframe."""
    return df.corr()


def main():
    # Configuration
    TICKERS = ['AAPL', 'BTC-USD', 'TSLA', 'GC=F', 'NVDA']
    START_DATE = '2023-01-01'

    data = yf.download('ETH-USD', start='2020-01-01', end='2024-01-01')['Close']
    
    train_data = data['2020-01-01':'2022-12-31']
    test_data = data['2023-01-01':]
    
    print(f"Train Days: {len(train_data)}")
    print(f"Test Days: {len(test_data)}")

    windows = np.arange(10, 100, 5)

    sma = vbt.MA.run(train_data, windows)
    
    entries = sma.ma_crossed_above(train_data)
    exits = sma.ma_crossed_below(train_data)

    pf_train = vbt.Portfolio.from_signals(train_data, entries, exits, freq='1D')

    performance = pf_train.total_return()
    
    best_window = performance.idxmax()[0]
    print(f"The Best Window in Training is: {best_window}")

    sma_test = vbt.MA.run(test_data, window=best_window)

    entries_test = sma_test.ma_crossed_above(test_data)
    exits_test = sma_test.ma_crossed_below(test_data)
    
    pf_test = vbt.Portfolio.from_signals(test_data, entries_test, exits_test, freq='1D')
    print(f"Test Peroid (2023): {pf_test.total_return().item() * 100:.2f}%")
    print(f"Benchmark (Buy&Hold): {vbt.Portfolio.from_holding(test_data).total_return().item() * 100:.2f}%")
    print(pf_test.total_return())
    print(pf_test.total_return().item())
if __name__ == "__main__":
    main()
