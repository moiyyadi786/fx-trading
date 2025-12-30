import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas_ta as ta

class ForexChartVisualizer:
    """Visualize EUR/USD forex data with multiple timeframes"""
    
    def __init__(self, df):
        self.df = df.copy()
        self._calculate_indicators()
    
    def _calculate_indicators(self):
        """Calculate technical indicators"""
        # Moving averages
        self.df['SMA_20'] = ta.sma(self.df['Close'], length=20)
        self.df['SMA_50'] = ta.sma(self.df['Close'], length=50)
        self.df['EMA_20'] = ta.ema(self.df['Close'], length=20)
        
        # RSI
        self.df['RSI'] = ta.rsi(self.df['Close'], length=14)
        
        # MACD
        macd = ta.macd(self.df['Close'])
        if macd is not None:
            self.df['MACD'] = macd['MACD_12_26_9']
            self.df['MACD_signal'] = macd['MACDs_12_26_9']
            self.df['MACD_hist'] = macd['MACDh_12_26_9']
        
        # Bollinger Bands
        bbands = ta.bbands(self.df['Close'], length=20)
        if bbands is not None:
            self.df['BB_upper'] = bbands['BBU_20_2.0']
            self.df['BB_middle'] = bbands['BBM_20_2.0']
            self.df['BB_lower'] = bbands['BBL_20_2.0']
    
    def plot_candlestick_interactive(self, title="EUR/USD Price Chart"):
        """Create interactive candlestick chart with Plotly"""
        fig = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.03,
            row_heights=[0.5, 0.25, 0.25],
            subplot_titles=(title, 'RSI', 'MACD')
        )
        
        # Candlestick chart
        fig.add_trace(
            go.Candlestick(
                x=self.df['Date'],
                open=self.df['Open'],
                high=self.df['High'],
                low=self.df['Low'],
                close=self.df['Close'],
                name='EUR/USD'
            ),
            row=1, col=1
        )
        
        # Add moving averages
        fig.add_trace(
            go.Scatter(x=self.df['Date'], y=self.df['SMA_20'], 
                      name='SMA 20', line=dict(color='blue', width=1)),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(x=self.df['Date'], y=self.df['SMA_50'], 
                      name='SMA 50', line=dict(color='red', width=1)),
            row=1, col=1
        )
        
        # Add Bollinger Bands
        if 'BB_upper' in self.df.columns:
            fig.add_trace(
                go.Scatter(x=self.df['Date'], y=self.df['BB_upper'],
                          name='BB Upper', line=dict(color='gray', width=1, dash='dash')),
                row=1, col=1
            )
            fig.add_trace(
                go.Scatter(x=self.df['Date'], y=self.df['BB_lower'],
                          name='BB Lower', line=dict(color='gray', width=1, dash='dash'),
                          fill='tonexty', fillcolor='rgba(128,128,128,0.1)'),
                row=1, col=1
            )
        
        # RSI
        fig.add_trace(
            go.Scatter(x=self.df['Date'], y=self.df['RSI'], 
                      name='RSI', line=dict(color='purple', width=1)),
            row=2, col=1
        )
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
        
        # MACD
        if 'MACD' in self.df.columns:
            fig.add_trace(
                go.Scatter(x=self.df['Date'], y=self.df['MACD'], 
                          name='MACD', line=dict(color='blue', width=1)),
                row=3, col=1
            )
            fig.add_trace(
                go.Scatter(x=self.df['Date'], y=self.df['MACD_signal'], 
                          name='Signal', line=dict(color='red', width=1)),
                row=3, col=1
            )
            fig.add_trace(
                go.Bar(x=self.df['Date'], y=self.df['MACD_hist'], 
                      name='Histogram', marker_color='gray'),
                row=3, col=1
            )
        
        # Update layout
        fig.update_layout(
            height=900,
            showlegend=True,
            xaxis_rangeslider_visible=False,
            hovermode='x unified'
        )
        
        fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
        fig.update_yaxes(title_text="RSI", row=2, col=1)
        fig.update_yaxes(title_text="MACD", row=3, col=1)
        
        return fig
    
    def plot_simple_chart(self, timeframe='1d'):
        """Create simple matplotlib chart"""
        fig, axes = plt.subplots(2, 1, figsize=(14, 8), 
                                gridspec_kw={'height_ratios': [3, 1]})
        
        # Price chart
        axes[0].plot(self.df['Date'], self.df['Close'], 
                    label='Close Price', linewidth=2, color='black')
        axes[0].plot(self.df['Date'], self.df['SMA_20'], 
                    label='SMA 20', linewidth=1, color='blue', alpha=0.7)
        axes[0].plot(self.df['Date'], self.df['SMA_50'], 
                    label='SMA 50', linewidth=1, color='red', alpha=0.7)
        
        axes[0].set_title(f'EUR/USD Price Chart ({timeframe})', fontsize=14, fontweight='bold')
        axes[0].set_ylabel('Price (USD)', fontsize=12)
        axes[0].legend(loc='upper left')
        axes[0].grid(True, alpha=0.3)
        
        # Volume chart
        if 'Volume' in self.df.columns:
            axes[1].bar(self.df['Date'], self.df['Volume'], color='lightblue', alpha=0.7)
            axes[1].set_ylabel('Volume', fontsize=12)
            axes[1].set_xlabel('Date', fontsize=12)
            axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        return fig
    
    def save_chart(self, fig, filename='eurusd_chart.html'):
        """Save interactive chart as HTML"""
        fig.write_html(filename)
        print(f"Chart saved to {filename}")
    
    def show_chart(self, fig):
        """Display chart"""
        fig.show()

if __name__ == "__main__":
    from data_fetcher import ForexDataFetcher
    
    # Load or fetch data
    fetcher = ForexDataFetcher()
    df = fetcher.load_data('eurusd_daily.csv')
    
    if df is None:
        print("No data found. Fetching new data...")
        df = fetcher.fetch_yfinance(timeframe='1d', period='1y')
        fetcher.save_data(df, 'eurusd_daily.csv')
    
    if df is not None:
        visualizer = ForexChartVisualizer(df)
        fig = visualizer.plot_candlestick_interactive("EUR/USD - Daily Chart")
        visualizer.save_chart(fig, 'eurusd_chart.html')
        print("Chart created! Open eurusd_chart.html in your browser.")
