"""
Technical Indicators Module
Uses the 'ta' library as an alternative to pandas-ta
"""

import pandas as pd
from ta import add_all_ta_features
from ta.trend import SMAIndicator, EMAIndicator, MACD, ADXIndicator
from ta.momentum import RSIIndicator, StochasticOscillator, WilliamsRIndicator
from ta.volatility import BollingerBands, AverageTrueRange
from ta.volume import OnBalanceVolumeIndicator, VolumeWeightedAveragePrice


class TechnicalIndicators:
    """
    Calculate technical indicators for forex trading
    Using 'ta' library - a pure Python alternative to pandas-ta
    """
    
    def __init__(self, df):
        """
        Initialize with a DataFrame containing OHLCV data
        
        Parameters:
        -----------
        df : pandas.DataFrame
            DataFrame with columns: Open, High, Low, Close, Volume
        """
        self.df = df.copy()
        
    def add_all_indicators(self):
        """
        Add all available technical indicators to the DataFrame
        """
        # This adds 130+ indicators automatically
        self.df = add_all_ta_features(
            self.df, 
            open="Open", 
            high="High", 
            low="Low", 
            close="Close", 
            volume="Volume",
            fillna=True
        )
        return self.df
    
    def add_trend_indicators(self):
        """
        Add trend-following indicators
        """
        try:
            # Simple Moving Averages
            if len(self.df) >= 20:
                self.df['SMA_20'] = SMAIndicator(close=self.df['Close'], window=20, fillna=True).sma_indicator()
            if len(self.df) >= 50:
                self.df['SMA_50'] = SMAIndicator(close=self.df['Close'], window=50, fillna=True).sma_indicator()
            if len(self.df) >= 200:
                self.df['SMA_200'] = SMAIndicator(close=self.df['Close'], window=200, fillna=True).sma_indicator()
            
            # Exponential Moving Averages
            if len(self.df) >= 12:
                self.df['EMA_12'] = EMAIndicator(close=self.df['Close'], window=12, fillna=True).ema_indicator()
            if len(self.df) >= 26:
                self.df['EMA_26'] = EMAIndicator(close=self.df['Close'], window=26, fillna=True).ema_indicator()
            
            # MACD
            if len(self.df) >= 26:
                macd = MACD(close=self.df['Close'], fillna=True)
                self.df['MACD'] = macd.macd()
                self.df['MACD_signal'] = macd.macd_signal()
                self.df['MACD_diff'] = macd.macd_diff()
            
            # ADX (Average Directional Index) - needs more data
            if len(self.df) >= 25:
                try:
                    adx = ADXIndicator(high=self.df['High'], low=self.df['Low'], close=self.df['Close'], fillna=True)
                    self.df['ADX'] = adx.adx()
                    self.df['ADX_pos'] = adx.adx_pos()
                    self.df['ADX_neg'] = adx.adx_neg()
                except:
                    pass  # Skip ADX if calculation fails
        except Exception as e:
            print(f"Warning: Error adding trend indicators: {e}")
        
        return self.df
    
    def add_momentum_indicators(self):
        """
        Add momentum indicators
        """
        try:
            # RSI (Relative Strength Index)
            if len(self.df) >= 14:
                self.df['RSI'] = RSIIndicator(close=self.df['Close'], window=14, fillna=True).rsi()
            
            # Stochastic Oscillator
            if len(self.df) >= 14:
                stoch = StochasticOscillator(
                    high=self.df['High'], 
                    low=self.df['Low'], 
                    close=self.df['Close'],
                    fillna=True
                )
                self.df['Stoch_K'] = stoch.stoch()
                self.df['Stoch_D'] = stoch.stoch_signal()
            
            # Williams %R
            if len(self.df) >= 14:
                self.df['Williams_R'] = WilliamsRIndicator(
                    high=self.df['High'],
                    low=self.df['Low'],
                    close=self.df['Close'],
                    fillna=True
                ).williams_r()
        except Exception as e:
            print(f"Warning: Error adding momentum indicators: {e}")
        
        return self.df
    
    def add_volatility_indicators(self):
        """
        Add volatility indicators
        """
        try:
            # Bollinger Bands
            if len(self.df) >= 20:
                bb = BollingerBands(close=self.df['Close'], fillna=True)
                self.df['BB_high'] = bb.bollinger_hband()
                self.df['BB_mid'] = bb.bollinger_mavg()
                self.df['BB_low'] = bb.bollinger_lband()
                self.df['BB_width'] = bb.bollinger_wband()
            
            # Average True Range
            if len(self.df) >= 14:
                self.df['ATR'] = AverageTrueRange(
                    high=self.df['High'],
                    low=self.df['Low'],
                    close=self.df['Close'],
                    fillna=True
                ).average_true_range()
        except Exception as e:
            print(f"Warning: Error adding volatility indicators: {e}")
        
        return self.df
    
    def add_volume_indicators(self):
        """
        Add volume-based indicators
        """
        # On-Balance Volume
        self.df['OBV'] = OnBalanceVolumeIndicator(
            close=self.df['Close'],
            volume=self.df['Volume']
        ).on_balance_volume()
        
        # Volume Weighted Average Price (if intraday data)
        try:
            self.df['VWAP'] = VolumeWeightedAveragePrice(
                high=self.df['High'],
                low=self.df['Low'],
                close=self.df['Close'],
                volume=self.df['Volume']
            ).volume_weighted_average_price()
        except:
            # VWAP may not work for all timeframes
            pass
        
        return self.df
    
    def add_common_indicators(self):
        """
        Add the most commonly used indicators for forex trading
        """
        self.add_trend_indicators()
        self.add_momentum_indicators()
        self.add_volatility_indicators()
        
        # Add volume indicators only if volume data is meaningful
        if self.df['Volume'].sum() > 0:
            self.add_volume_indicators()
        
        return self.df
    
    def get_latest_signals(self):
        """
        Get the latest indicator values as trading signals
        """
        if len(self.df) == 0:
            return None
        
        latest = self.df.iloc[-1]
        signals = {}
        
        # Price and basic info
        if 'Close' in self.df.columns:
            signals['Close'] = latest['Close']
        
        # Trend signals
        if 'SMA_20' in self.df.columns and 'SMA_50' in self.df.columns:
            signals['SMA_20'] = latest['SMA_20']
            signals['SMA_50'] = latest['SMA_50']
            signals['Price_above_SMA20'] = latest['Close'] > latest['SMA_20']
            signals['Price_above_SMA50'] = latest['Close'] > latest['SMA_50']
        
        # MACD signals
        if 'MACD' in self.df.columns and 'MACD_signal' in self.df.columns:
            signals['MACD'] = latest['MACD']
            signals['MACD_signal'] = latest['MACD_signal']
            signals['MACD_bullish'] = latest['MACD'] > latest['MACD_signal']
        
        # Momentum signals
        if 'RSI' in self.df.columns:
            signals['RSI'] = latest['RSI']
            signals['RSI_oversold'] = latest['RSI'] < 30
            signals['RSI_overbought'] = latest['RSI'] > 70
        
        # Volatility signals
        if 'BB_high' in self.df.columns and 'BB_low' in self.df.columns:
            signals['BB_high'] = latest['BB_high']
            signals['BB_low'] = latest['BB_low']
            signals['Price_near_BB_high'] = latest['Close'] > latest['BB_high'] * 0.99
            signals['Price_near_BB_low'] = latest['Close'] < latest['BB_low'] * 1.01
        
        if 'ATR' in self.df.columns:
            signals['ATR'] = latest['ATR']
        
        return signals


def example_usage():
    """
    Example of how to use the TechnicalIndicators class
    """
    # Load your forex data
    df = pd.read_csv('../data/eurusd_1d.csv')
    
    # Initialize the indicator calculator
    ti = TechnicalIndicators(df)
    
    # Option 1: Add only common indicators (recommended)
    df_with_indicators = ti.add_common_indicators()
    
    # Option 2: Add all 130+ indicators (not recommended - too many)
    # df_with_indicators = ti.add_all_indicators()
    
    # Option 3: Add specific indicator types
    # ti.add_trend_indicators()
    # ti.add_momentum_indicators()
    # df_with_indicators = ti.df
    
    # Get latest trading signals
    signals = ti.get_latest_signals()
    
    print("Latest Trading Signals:")
    for key, value in signals.items():
        print(f"  {key}: {value}")
    
    return df_with_indicators


if __name__ == "__main__":
    example_usage()
