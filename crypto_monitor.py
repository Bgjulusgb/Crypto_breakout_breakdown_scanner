#!/usr/bin/env python3
"""
Advanced Crypto Breakout & Breakdown Scanner
Multi-Strategy-System mit umfangreichen Indikatoren und Gewichtungen
"""

import ccxt
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import time
import json
import logging
from collections import defaultdict
from dataclasses import dataclass, asdict
import warnings
warnings.filterwarnings('ignore')

# Logging-Konfiguration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('crypto_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class Signal:
    """Signal-Datenklasse"""
    symbol: str
    timestamp: datetime
    signal_type: str  # 'BUY', 'SELL', 'STRONG_BUY', 'STRONG_SELL'
    confidence: float  # 0-100
    price: float
    indicators: Dict
    strategies: Dict
    weighted_score: float
    reasons: List[str]


class RateLimiter:
    """Intelligentes Rate-Limiting für API-Aufrufe"""

    def __init__(self, calls_per_minute: int = 60):
        self.calls_per_minute = calls_per_minute
        self.calls = []
        self.min_delay = 60.0 / calls_per_minute

    def wait_if_needed(self):
        """Wartet wenn nötig um Rate-Limit zu respektieren"""
        now = time.time()
        self.calls = [call for call in self.calls if now - call < 60]

        if len(self.calls) >= self.calls_per_minute:
            sleep_time = 60 - (now - self.calls[0])
            if sleep_time > 0:
                logger.warning(f"Rate-Limit erreicht. Warte {sleep_time:.2f}s")
                time.sleep(sleep_time)

        self.calls.append(now)
        time.sleep(self.min_delay)


class DataCache:
    """Cache für OHLCV-Daten um API-Aufrufe zu minimieren"""

    def __init__(self, cache_duration_minutes: int = 5):
        self.cache = {}
        self.cache_duration = timedelta(minutes=cache_duration_minutes)

    def get(self, key: str) -> Optional[pd.DataFrame]:
        """Holt Daten aus dem Cache wenn noch gültig"""
        if key in self.cache:
            data, timestamp = self.cache[key]
            if datetime.now() - timestamp < self.cache_duration:
                return data
        return None

    def set(self, key: str, data: pd.DataFrame):
        """Speichert Daten im Cache"""
        self.cache[key] = (data, datetime.now())

    def clear_old(self):
        """Entfernt alte Cache-Einträge"""
        now = datetime.now()
        keys_to_remove = []
        for key, (_, timestamp) in self.cache.items():
            if now - timestamp > self.cache_duration:
                keys_to_remove.append(key)
        for key in keys_to_remove:
            del self.cache[key]


class TechnicalIndicators:
    """Umfassende technische Indikatoren-Berechnungen"""

    @staticmethod
    def calculate_rsi(data: pd.Series, period: int = 14) -> pd.Series:
        """Relative Strength Index"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    @staticmethod
    def calculate_macd(data: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """MACD Indicator"""
        exp1 = data.ewm(span=fast, adjust=False).mean()
        exp2 = data.ewm(span=slow, adjust=False).mean()
        macd = exp1 - exp2
        signal_line = macd.ewm(span=signal, adjust=False).mean()
        histogram = macd - signal_line
        return macd, signal_line, histogram

    @staticmethod
    def calculate_bollinger_bands(data: pd.Series, period: int = 20, std_dev: float = 2) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Bollinger Bands"""
        sma = data.rolling(window=period).mean()
        std = data.rolling(window=period).std()
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        return upper_band, sma, lower_band

    @staticmethod
    def calculate_stochastic(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> Tuple[pd.Series, pd.Series]:
        """Stochastic Oscillator"""
        lowest_low = low.rolling(window=period).min()
        highest_high = high.rolling(window=period).max()
        k = 100 * (close - lowest_low) / (highest_high - lowest_low)
        d = k.rolling(window=3).mean()
        return k, d

    @staticmethod
    def calculate_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Average True Range"""
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        return atr

    @staticmethod
    def calculate_ema(data: pd.Series, period: int) -> pd.Series:
        """Exponential Moving Average"""
        return data.ewm(span=period, adjust=False).mean()

    @staticmethod
    def calculate_sma(data: pd.Series, period: int) -> pd.Series:
        """Simple Moving Average"""
        return data.rolling(window=period).mean()

    @staticmethod
    def calculate_momentum(data: pd.Series, period: int = 10) -> pd.Series:
        """Momentum Indicator"""
        return data.diff(period)

    @staticmethod
    def calculate_obv(close: pd.Series, volume: pd.Series) -> pd.Series:
        """On-Balance Volume"""
        obv = (np.sign(close.diff()) * volume).fillna(0).cumsum()
        return obv

    @staticmethod
    def calculate_vwap(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
        """Volume Weighted Average Price"""
        typical_price = (high + low + close) / 3
        vwap = (typical_price * volume).cumsum() / volume.cumsum()
        return vwap

    @staticmethod
    def calculate_ichimoku(high: pd.Series, low: pd.Series, close: pd.Series) -> Dict[str, pd.Series]:
        """Ichimoku Cloud"""
        # Tenkan-sen (Conversion Line): 9-period
        period9_high = high.rolling(window=9).max()
        period9_low = low.rolling(window=9).min()
        tenkan_sen = (period9_high + period9_low) / 2

        # Kijun-sen (Base Line): 26-period
        period26_high = high.rolling(window=26).max()
        period26_low = low.rolling(window=26).min()
        kijun_sen = (period26_high + period26_low) / 2

        # Senkou Span A (Leading Span A): (Conversion Line + Base Line) / 2
        senkou_span_a = ((tenkan_sen + kijun_sen) / 2).shift(26)

        # Senkou Span B (Leading Span B): 52-period
        period52_high = high.rolling(window=52).max()
        period52_low = low.rolling(window=52).min()
        senkou_span_b = ((period52_high + period52_low) / 2).shift(26)

        # Chikou Span (Lagging Span): Close shifted back 26 periods
        chikou_span = close.shift(-26)

        return {
            'tenkan_sen': tenkan_sen,
            'kijun_sen': kijun_sen,
            'senkou_span_a': senkou_span_a,
            'senkou_span_b': senkou_span_b,
            'chikou_span': chikou_span
        }

    @staticmethod
    def calculate_adx(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Average Directional Index"""
        plus_dm = high.diff()
        minus_dm = -low.diff()
        plus_dm[plus_dm < 0] = 0
        minus_dm[minus_dm < 0] = 0

        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

        atr = tr.rolling(window=period).mean()
        plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)

        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()

        return adx

    @staticmethod
    def calculate_cci(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> pd.Series:
        """Commodity Channel Index"""
        typical_price = (high + low + close) / 3
        sma = typical_price.rolling(window=period).mean()
        mad = typical_price.rolling(window=period).apply(lambda x: np.abs(x - x.mean()).mean())
        cci = (typical_price - sma) / (0.015 * mad)
        return cci


class TradingStrategies:
    """Umfassende Trading-Strategien"""

    def __init__(self, indicators: TechnicalIndicators):
        self.indicators = indicators

    def trend_following_strategy(self, df: pd.DataFrame) -> Dict[str, float]:
        """Trend-Following Strategie mit mehreren Timeframes"""
        close = df['close']

        # Verschiedene EMAs für Trend-Erkennung
        ema_fast = self.indicators.calculate_ema(close, 9)
        ema_medium = self.indicators.calculate_ema(close, 21)
        ema_slow = self.indicators.calculate_ema(close, 50)
        ema_very_slow = self.indicators.calculate_ema(close, 200)

        current_price = close.iloc[-1]

        score = 0
        max_score = 7

        # Preis über/unter EMAs
        if current_price > ema_fast.iloc[-1]:
            score += 1
        if current_price > ema_medium.iloc[-1]:
            score += 1
        if current_price > ema_slow.iloc[-1]:
            score += 1.5
        if current_price > ema_very_slow.iloc[-1]:
            score += 1.5

        # EMA-Ausrichtung (Bullish wenn EMA9 > EMA21 > EMA50 > EMA200)
        if ema_fast.iloc[-1] > ema_medium.iloc[-1]:
            score += 1
        if ema_medium.iloc[-1] > ema_slow.iloc[-1]:
            score += 1

        # Normalisierung -1 (bearish) bis +1 (bullish)
        normalized_score = (score / max_score) * 2 - 1

        return {
            'score': normalized_score,
            'ema9': ema_fast.iloc[-1],
            'ema21': ema_medium.iloc[-1],
            'ema50': ema_slow.iloc[-1],
            'ema200': ema_very_slow.iloc[-1]
        }

    def momentum_strategy(self, df: pd.DataFrame) -> Dict[str, float]:
        """Momentum-basierte Strategie"""
        close = df['close']

        # RSI
        rsi = self.indicators.calculate_rsi(close, 14)
        rsi_value = rsi.iloc[-1]

        # MACD
        macd, signal, histogram = self.indicators.calculate_macd(close)

        # Stochastic
        stoch_k, stoch_d = self.indicators.calculate_stochastic(
            df['high'], df['low'], df['close']
        )

        # ADX für Trend-Stärke
        adx = self.indicators.calculate_adx(df['high'], df['low'], df['close'])

        score = 0
        max_score = 6

        # RSI-Bewertung
        if rsi_value < 30:
            score += 2  # Überverkauft - bullish
        elif rsi_value > 70:
            score -= 2  # Überkauft - bearish
        elif 40 < rsi_value < 60:
            score += 0.5  # Neutral Zone

        # MACD-Bewertung
        if histogram.iloc[-1] > 0 and histogram.iloc[-1] > histogram.iloc[-2]:
            score += 1.5  # Bullish Momentum
        elif histogram.iloc[-1] < 0 and histogram.iloc[-1] < histogram.iloc[-2]:
            score -= 1.5  # Bearish Momentum

        # Stochastic-Bewertung
        if stoch_k.iloc[-1] < 20:
            score += 1  # Überverkauft
        elif stoch_k.iloc[-1] > 80:
            score -= 1  # Überkauft

        # ADX für Trend-Stärke (verstärkt Score)
        trend_strength = min(adx.iloc[-1] / 50, 1) if not np.isnan(adx.iloc[-1]) else 0
        score = score * (0.5 + trend_strength * 0.5)

        # Normalisierung
        normalized_score = np.clip(score / max_score, -1, 1)

        return {
            'score': normalized_score,
            'rsi': rsi_value,
            'macd': macd.iloc[-1],
            'macd_signal': signal.iloc[-1],
            'macd_histogram': histogram.iloc[-1],
            'stoch_k': stoch_k.iloc[-1],
            'stoch_d': stoch_d.iloc[-1],
            'adx': adx.iloc[-1]
        }

    def volatility_breakout_strategy(self, df: pd.DataFrame) -> Dict[str, float]:
        """Volatilitäts-Breakout Strategie mit Bollinger Bands und ATR"""
        close = df['close']
        high = df['high']
        low = df['low']

        # Bollinger Bands
        bb_upper, bb_middle, bb_lower = self.indicators.calculate_bollinger_bands(close)

        # ATR für Volatilität
        atr = self.indicators.calculate_atr(high, low, close)

        current_price = close.iloc[-1]
        bb_width = (bb_upper.iloc[-1] - bb_lower.iloc[-1]) / bb_middle.iloc[-1]

        score = 0
        max_score = 5

        # Bollinger Band Position
        if current_price > bb_upper.iloc[-1]:
            score -= 1.5  # Über oberem Band - bearish
        elif current_price < bb_lower.iloc[-1]:
            score += 1.5  # Unter unterem Band - bullish

        # Bollinger Band Squeeze (niedrige Volatilität vor Breakout)
        if bb_width < 0.05:
            # Squeeze detected - Potenzial für Breakout
            price_position = (current_price - bb_lower.iloc[-1]) / (bb_upper.iloc[-1] - bb_lower.iloc[-1])
            score += (price_position - 0.5) * 2

        # ATR-Trend (steigende Volatilität)
        atr_change = (atr.iloc[-1] - atr.iloc[-5]) / atr.iloc[-5] if atr.iloc[-5] > 0 else 0
        if atr_change > 0.1:
            # Steigende Volatilität
            if current_price > bb_middle.iloc[-1]:
                score += 1  # Bullish Breakout
            else:
                score -= 1  # Bearish Breakdown

        # Band Touch Reversal
        touches_lower = (close.iloc[-3:] <= bb_lower.iloc[-3:] * 1.01).sum()
        touches_upper = (close.iloc[-3:] >= bb_upper.iloc[-3:] * 0.99).sum()

        if touches_lower >= 2:
            score += 1.5  # Multiple Touches am unteren Band
        if touches_upper >= 2:
            score -= 1.5  # Multiple Touches am oberen Band

        normalized_score = np.clip(score / max_score, -1, 1)

        return {
            'score': normalized_score,
            'bb_upper': bb_upper.iloc[-1],
            'bb_middle': bb_middle.iloc[-1],
            'bb_lower': bb_lower.iloc[-1],
            'bb_width': bb_width,
            'atr': atr.iloc[-1],
            'atr_change': atr_change
        }

    def volume_analysis_strategy(self, df: pd.DataFrame) -> Dict[str, float]:
        """Volume-basierte Analyse"""
        close = df['close']
        volume = df['volume']
        high = df['high']
        low = df['low']

        # OBV
        obv = self.indicators.calculate_obv(close, volume)

        # VWAP
        vwap = self.indicators.calculate_vwap(high, low, close, volume)

        # Volume Moving Average
        volume_ma = volume.rolling(window=20).mean()

        score = 0
        max_score = 5

        # OBV Trend
        obv_slope = (obv.iloc[-1] - obv.iloc[-10]) / 10
        if obv_slope > 0:
            score += 1.5  # Steigendes OBV - bullish
        else:
            score -= 1.5  # Fallendes OBV - bearish

        # VWAP Position
        current_price = close.iloc[-1]
        if current_price > vwap.iloc[-1]:
            score += 1  # Preis über VWAP - bullish
        else:
            score -= 1  # Preis unter VWAP - bearish

        # Volume Spike
        current_volume = volume.iloc[-1]
        avg_volume = volume_ma.iloc[-1]

        if current_volume > avg_volume * 1.5:
            # Hohes Volumen - verstärkt Trend
            if close.iloc[-1] > close.iloc[-2]:
                score += 1.5  # Hohes Volumen + steigender Preis
            else:
                score -= 1.5  # Hohes Volumen + fallender Preis

        # Volume-Price Divergence
        price_change = (close.iloc[-1] - close.iloc[-10]) / close.iloc[-10]
        volume_change = (volume.iloc[-5:].mean() - volume.iloc[-15:-5].mean()) / volume.iloc[-15:-5].mean()

        if price_change > 0 and volume_change > 0:
            score += 1  # Bestätigung durch Volumen
        elif price_change > 0 and volume_change < 0:
            score -= 0.5  # Divergenz - schwacher Trend

        normalized_score = np.clip(score / max_score, -1, 1)

        return {
            'score': normalized_score,
            'obv': obv.iloc[-1],
            'obv_slope': obv_slope,
            'vwap': vwap.iloc[-1],
            'volume': current_volume,
            'volume_ma': avg_volume,
            'volume_ratio': current_volume / avg_volume if avg_volume > 0 else 1
        }

    def mean_reversion_strategy(self, df: pd.DataFrame) -> Dict[str, float]:
        """Mean Reversion Strategie"""
        close = df['close']

        # Z-Score für Mean Reversion
        sma = self.indicators.calculate_sma(close, 20)
        std = close.rolling(window=20).std()
        z_score = (close - sma) / std

        # CCI für Überkauft/Überverkauft
        cci = self.indicators.calculate_cci(df['high'], df['low'], df['close'])

        score = 0
        max_score = 4

        # Z-Score Bewertung
        current_z = z_score.iloc[-1]
        if current_z < -2:
            score += 2  # Stark überverkauft
        elif current_z < -1:
            score += 1  # Überverkauft
        elif current_z > 2:
            score -= 2  # Stark überkauft
        elif current_z > 1:
            score -= 1  # Überkauft

        # CCI Bewertung
        current_cci = cci.iloc[-1]
        if current_cci < -200:
            score += 1.5  # Stark überverkauft
        elif current_cci > 200:
            score -= 1.5  # Stark überkauft

        # Reversal Detection
        if current_z < -1.5 and close.iloc[-1] > close.iloc[-2]:
            score += 0.5  # Beginnt zu steigen nach Überverkauft
        elif current_z > 1.5 and close.iloc[-1] < close.iloc[-2]:
            score -= 0.5  # Beginnt zu fallen nach Überkauft

        normalized_score = np.clip(score / max_score, -1, 1)

        return {
            'score': normalized_score,
            'z_score': current_z,
            'cci': current_cci,
            'sma': sma.iloc[-1],
            'std': std.iloc[-1]
        }

    def ichimoku_strategy(self, df: pd.DataFrame) -> Dict[str, float]:
        """Ichimoku Cloud Strategie"""
        close = df['close']
        high = df['high']
        low = df['low']

        ichimoku = self.indicators.calculate_ichimoku(high, low, close)

        score = 0
        max_score = 6

        current_price = close.iloc[-1]
        tenkan = ichimoku['tenkan_sen'].iloc[-1]
        kijun = ichimoku['kijun_sen'].iloc[-1]
        senkou_a = ichimoku['senkou_span_a'].iloc[-1]
        senkou_b = ichimoku['senkou_span_b'].iloc[-1]

        # Preis vs Cloud
        cloud_top = max(senkou_a, senkou_b)
        cloud_bottom = min(senkou_a, senkou_b)

        if current_price > cloud_top:
            score += 2  # Über der Cloud - bullish
        elif current_price < cloud_bottom:
            score -= 2  # Unter der Cloud - bearish

        # Tenkan-Kijun Cross
        if tenkan > kijun:
            score += 1.5  # Bullish Cross
        else:
            score -= 1.5  # Bearish Cross

        # Cloud Color (Senkou A vs Senkou B)
        if senkou_a > senkou_b:
            score += 1  # Bullish Cloud
        else:
            score -= 1  # Bearish Cloud

        # Preis vs Kijun
        if current_price > kijun:
            score += 1  # Über Kijun - bullish
        else:
            score -= 1  # Unter Kijun - bearish

        # Cloud Thickness (dünne Cloud = schwacher Support/Resistance)
        cloud_thickness = abs(senkou_a - senkou_b) / current_price
        if cloud_thickness < 0.02:
            score *= 0.8  # Schwächere Signale bei dünner Cloud

        normalized_score = np.clip(score / max_score, -1, 1)

        return {
            'score': normalized_score,
            'tenkan_sen': tenkan,
            'kijun_sen': kijun,
            'senkou_a': senkou_a,
            'senkou_b': senkou_b,
            'cloud_thickness': cloud_thickness
        }


class StrategyWeightSystem:
    """Adaptives Gewichtungssystem für Strategien"""

    def __init__(self):
        # Standard-Gewichtungen
        self.base_weights = {
            'trend_following': 0.25,
            'momentum': 0.20,
            'volatility_breakout': 0.20,
            'volume_analysis': 0.15,
            'mean_reversion': 0.10,
            'ichimoku': 0.10
        }

        # Performance-Tracking für adaptive Gewichtung
        self.strategy_performance = defaultdict(lambda: {'correct': 0, 'total': 0})

    def get_weights(self, market_condition: str = 'normal') -> Dict[str, float]:
        """
        Gibt adaptive Gewichtungen basierend auf Marktbedingungen zurück

        market_condition: 'trending', 'ranging', 'volatile', 'normal'
        """
        weights = self.base_weights.copy()

        # Anpassung basierend auf Marktbedingungen
        if market_condition == 'trending':
            weights['trend_following'] = 0.35
            weights['momentum'] = 0.25
            weights['mean_reversion'] = 0.05

        elif market_condition == 'ranging':
            weights['mean_reversion'] = 0.30
            weights['volume_analysis'] = 0.25
            weights['trend_following'] = 0.15

        elif market_condition == 'volatile':
            weights['volatility_breakout'] = 0.35
            weights['volume_analysis'] = 0.25
            weights['momentum'] = 0.20

        # Normalisierung
        total = sum(weights.values())
        weights = {k: v/total for k, v in weights.items()}

        return weights

    def detect_market_condition(self, df: pd.DataFrame) -> str:
        """Erkennt die aktuelle Marktbedingung"""
        close = df['close']
        high = df['high']
        low = df['low']

        # ATR für Volatilität
        atr = TechnicalIndicators.calculate_atr(high, low, close)
        atr_change = (atr.iloc[-1] - atr.iloc[-20]) / atr.iloc[-20] if atr.iloc[-20] > 0 else 0

        # ADX für Trend-Stärke
        adx = TechnicalIndicators.calculate_adx(high, low, close)
        current_adx = adx.iloc[-1]

        # Entscheidungslogik
        if current_adx > 25 and atr_change < 0.3:
            return 'trending'
        elif current_adx < 20:
            return 'ranging'
        elif atr_change > 0.5:
            return 'volatile'
        else:
            return 'normal'

    def calculate_weighted_score(self, strategy_results: Dict, market_condition: str) -> float:
        """Berechnet gewichteten Gesamt-Score"""
        weights = self.get_weights(market_condition)

        weighted_score = 0
        for strategy_name, result in strategy_results.items():
            weight = weights.get(strategy_name, 0)
            score = result.get('score', 0)
            weighted_score += weight * score

        return weighted_score


class CryptoMonitor:
    """Hauptklasse für Crypto-Monitoring"""

    def __init__(self, config_file: str = 'config.json'):
        self.config = self.load_config(config_file)
        self.exchange = self.init_exchange()
        self.rate_limiter = RateLimiter(self.config.get('rate_limit_per_minute', 60))
        self.cache = DataCache(self.config.get('cache_duration_minutes', 5))
        self.indicators = TechnicalIndicators()
        self.strategies = TradingStrategies(self.indicators)
        self.weight_system = StrategyWeightSystem()
        self.signals_history = []

    def load_config(self, config_file: str) -> Dict:
        """Lädt Konfiguration"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning(f"Config-Datei {config_file} nicht gefunden. Verwende Standardwerte.")
            return self.get_default_config()

    def get_default_config(self) -> Dict:
        """Standard-Konfiguration"""
        return {
            'exchange': 'binance',
            'symbols': ['BTC/USDT', 'ETH/USDT', 'BNB/USDT', 'ADA/USDT', 'SOL/USDT'],
            'timeframe': '15m',
            'lookback_periods': 200,
            'rate_limit_per_minute': 60,
            'cache_duration_minutes': 5,
            'signal_threshold': 0.5,
            'strong_signal_threshold': 0.75,
            'check_interval_seconds': 300
        }

    def init_exchange(self) -> ccxt.Exchange:
        """Initialisiert CCXT Exchange"""
        exchange_id = self.config.get('exchange', 'binance')

        try:
            exchange_class = getattr(ccxt, exchange_id)
            exchange = exchange_class({
                'enableRateLimit': True,
                'options': {'defaultType': 'spot'}
            })
            logger.info(f"Exchange {exchange_id} erfolgreich initialisiert")
            return exchange
        except Exception as e:
            logger.error(f"Fehler beim Initialisieren von {exchange_id}: {e}")
            raise

    def fetch_ohlcv_safe(self, symbol: str, timeframe: str, limit: int) -> Optional[pd.DataFrame]:
        """
        Holt OHLCV-Daten sicher mit Caching und Rate-Limiting
        """
        cache_key = f"{symbol}_{timeframe}_{limit}"

        # Versuche aus Cache zu laden
        cached_data = self.cache.get(cache_key)
        if cached_data is not None:
            logger.debug(f"Cache-Hit für {symbol}")
            return cached_data

        # Rate-Limiting
        self.rate_limiter.wait_if_needed()

        try:
            # Daten von Exchange holen
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)

            if not ohlcv or len(ohlcv) < 50:
                logger.warning(f"Nicht genug Daten für {symbol}: {len(ohlcv) if ohlcv else 0} Kerzen")
                return None

            # In DataFrame konvertieren
            df = pd.DataFrame(
                ohlcv,
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')

            # Im Cache speichern
            self.cache.set(cache_key, df)

            logger.info(f"Daten für {symbol} erfolgreich geladen: {len(df)} Kerzen")
            return df

        except ccxt.NetworkError as e:
            logger.error(f"Netzwerk-Fehler beim Laden von {symbol}: {e}")
            return None
        except ccxt.ExchangeError as e:
            logger.error(f"Exchange-Fehler beim Laden von {symbol}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unerwarteter Fehler beim Laden von {symbol}: {e}")
            return None

    def analyze_symbol(self, symbol: str) -> Optional[Signal]:
        """Analysiert ein Symbol mit allen Strategien"""
        timeframe = self.config.get('timeframe', '15m')
        lookback = self.config.get('lookback_periods', 200)

        # Daten laden
        df = self.fetch_ohlcv_safe(symbol, timeframe, lookback)
        if df is None or len(df) < 100:
            return None

        try:
            # Marktbedingung erkennen
            market_condition = self.weight_system.detect_market_condition(df)
            logger.info(f"{symbol}: Marktbedingung = {market_condition}")

            # Alle Strategien ausführen
            strategy_results = {
                'trend_following': self.strategies.trend_following_strategy(df),
                'momentum': self.strategies.momentum_strategy(df),
                'volatility_breakout': self.strategies.volatility_breakout_strategy(df),
                'volume_analysis': self.strategies.volume_analysis_strategy(df),
                'mean_reversion': self.strategies.mean_reversion_strategy(df),
                'ichimoku': self.strategies.ichimoku_strategy(df)
            }

            # Gewichteten Score berechnen
            weighted_score = self.weight_system.calculate_weighted_score(
                strategy_results,
                market_condition
            )

            # Konfidenz berechnen (0-100)
            confidence = abs(weighted_score) * 100

            # Signal-Typ bestimmen
            strong_threshold = self.config.get('strong_signal_threshold', 0.75)
            normal_threshold = self.config.get('signal_threshold', 0.5)

            if weighted_score >= strong_threshold:
                signal_type = 'STRONG_BUY'
            elif weighted_score >= normal_threshold:
                signal_type = 'BUY'
            elif weighted_score <= -strong_threshold:
                signal_type = 'STRONG_SELL'
            elif weighted_score <= -normal_threshold:
                signal_type = 'SELL'
            else:
                return None  # Kein Signal

            # Gründe sammeln
            reasons = self.generate_signal_reasons(strategy_results, market_condition)

            # Alle Indikatoren sammeln
            all_indicators = {}
            for strategy_name, result in strategy_results.items():
                for key, value in result.items():
                    if key != 'score':
                        all_indicators[f"{strategy_name}_{key}"] = value

            # Signal erstellen
            signal = Signal(
                symbol=symbol,
                timestamp=datetime.now(),
                signal_type=signal_type,
                confidence=confidence,
                price=df['close'].iloc[-1],
                indicators=all_indicators,
                strategies={k: v['score'] for k, v in strategy_results.items()},
                weighted_score=weighted_score,
                reasons=reasons
            )

            return signal

        except Exception as e:
            logger.error(f"Fehler bei der Analyse von {symbol}: {e}")
            return None

    def generate_signal_reasons(self, strategy_results: Dict, market_condition: str) -> List[str]:
        """Generiert lesbare Gründe für ein Signal"""
        reasons = []

        # Marktbedingung
        reasons.append(f"Marktbedingung: {market_condition}")

        # Top-3 stärkste Strategien
        sorted_strategies = sorted(
            strategy_results.items(),
            key=lambda x: abs(x[1]['score']),
            reverse=True
        )

        for strategy_name, result in sorted_strategies[:3]:
            score = result['score']
            if abs(score) > 0.3:
                direction = "Bullish" if score > 0 else "Bearish"
                strength = "Stark" if abs(score) > 0.7 else "Moderat"
                reasons.append(f"{strategy_name}: {strength} {direction} ({score:.2f})")

        # Spezifische Indikatoren
        momentum = strategy_results.get('momentum', {})
        if momentum:
            rsi = momentum.get('rsi')
            if rsi and rsi < 30:
                reasons.append(f"RSI überverkauft: {rsi:.1f}")
            elif rsi and rsi > 70:
                reasons.append(f"RSI überkauft: {rsi:.1f}")

        return reasons

    def format_signal(self, signal: Signal) -> str:
        """Formatiert ein Signal für die Ausgabe"""
        lines = [
            "=" * 80,
            f"🚨 {signal.signal_type} SIGNAL 🚨",
            f"Symbol: {signal.symbol}",
            f"Zeit: {signal.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"Preis: ${signal.price:.4f}",
            f"Konfidenz: {signal.confidence:.1f}%",
            f"Score: {signal.weighted_score:.3f}",
            "",
            "Gründe:",
        ]

        for reason in signal.reasons:
            lines.append(f"  • {reason}")

        lines.extend([
            "",
            "Strategie-Scores:",
        ])

        for strategy_name, score in signal.strategies.items():
            direction = "📈" if score > 0 else "📉"
            lines.append(f"  {direction} {strategy_name}: {score:.3f}")

        lines.append("=" * 80)

        return "\n".join(lines)

    def run_monitoring(self):
        """Hauptschleife für kontinuierliches Monitoring"""
        symbols = self.config.get('symbols', ['BTC/USDT'])
        check_interval = self.config.get('check_interval_seconds', 300)

        logger.info("=" * 80)
        logger.info("🚀 Crypto Breakout & Breakdown Scanner gestartet!")
        logger.info("=" * 80)
        logger.info(f"Überwachte Symbole: {', '.join(symbols)}")
        logger.info(f"Timeframe: {self.config.get('timeframe', '15m')}")
        logger.info(f"Check-Intervall: {check_interval}s")
        logger.info(f"Signal-Schwellwert: {self.config.get('signal_threshold', 0.5)}")
        logger.info("=" * 80)

        iteration = 0

        try:
            while True:
                iteration += 1
                logger.info(f"\n{'='*80}")
                logger.info(f"Scan #{iteration} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                logger.info(f"{'='*80}")

                signals_found = []

                for symbol in symbols:
                    logger.info(f"\nAnalysiere {symbol}...")
                    signal = self.analyze_symbol(symbol)

                    if signal:
                        signals_found.append(signal)
                        self.signals_history.append(signal)

                        # Signal ausgeben
                        print("\n" + self.format_signal(signal))

                        # Optional: Signal speichern
                        self.save_signal(signal)

                # Zusammenfassung
                logger.info(f"\n{'='*80}")
                logger.info(f"Scan #{iteration} abgeschlossen")
                logger.info(f"Signale gefunden: {len(signals_found)}")
                if signals_found:
                    buy_signals = sum(1 for s in signals_found if 'BUY' in s.signal_type)
                    sell_signals = sum(1 for s in signals_found if 'SELL' in s.signal_type)
                    logger.info(f"  📈 Kauf-Signale: {buy_signals}")
                    logger.info(f"  📉 Verkauf-Signale: {sell_signals}")
                logger.info(f"Nächster Scan in {check_interval}s")
                logger.info(f"{'='*80}\n")

                # Cache-Bereinigung
                self.cache.clear_old()

                # Warten bis zum nächsten Scan
                time.sleep(check_interval)

        except KeyboardInterrupt:
            logger.info("\n\n🛑 Monitoring gestoppt durch Benutzer")
            self.print_summary()
        except Exception as e:
            logger.error(f"\n\n❌ Kritischer Fehler: {e}")
            raise

    def save_signal(self, signal: Signal):
        """Speichert ein Signal in einer JSON-Datei"""
        try:
            filename = 'signals_history.json'

            # Existierende Signale laden
            try:
                with open(filename, 'r') as f:
                    history = json.load(f)
            except FileNotFoundError:
                history = []

            # Neues Signal hinzufügen
            signal_dict = asdict(signal)
            signal_dict['timestamp'] = signal.timestamp.isoformat()
            history.append(signal_dict)

            # Speichern (letzte 1000 Signale)
            with open(filename, 'w') as f:
                json.dump(history[-1000:], f, indent=2)

        except Exception as e:
            logger.error(f"Fehler beim Speichern des Signals: {e}")

    def print_summary(self):
        """Gibt eine Zusammenfassung aller Signale aus"""
        if not self.signals_history:
            logger.info("Keine Signale in dieser Session.")
            return

        logger.info("\n" + "=" * 80)
        logger.info("📊 SESSION ZUSAMMENFASSUNG")
        logger.info("=" * 80)
        logger.info(f"Gesamt-Signale: {len(self.signals_history)}")

        # Nach Typ gruppieren
        signal_types = {}
        for signal in self.signals_history:
            signal_types[signal.signal_type] = signal_types.get(signal.signal_type, 0) + 1

        for signal_type, count in sorted(signal_types.items()):
            logger.info(f"  {signal_type}: {count}")

        # Nach Symbol gruppieren
        logger.info("\nSignale pro Symbol:")
        symbol_counts = {}
        for signal in self.signals_history:
            symbol_counts[signal.symbol] = symbol_counts.get(signal.symbol, 0) + 1

        for symbol, count in sorted(symbol_counts.items(), key=lambda x: x[1], reverse=True):
            logger.info(f"  {symbol}: {count}")

        # Durchschnittliche Konfidenz
        avg_confidence = sum(s.confidence for s in self.signals_history) / len(self.signals_history)
        logger.info(f"\nDurchschnittliche Konfidenz: {avg_confidence:.1f}%")

        logger.info("=" * 80)


def main():
    """Hauptfunktion"""
    print("""
    ╔═══════════════════════════════════════════════════════════════════════════╗
    ║                                                                           ║
    ║        🚀 CRYPTO BREAKOUT & BREAKDOWN SCANNER 🚀                         ║
    ║                                                                           ║
    ║        Multi-Strategy Real-Time Monitoring System                        ║
    ║                                                                           ║
    ╚═══════════════════════════════════════════════════════════════════════════╝
    """)

    try:
        monitor = CryptoMonitor('config.json')
        monitor.run_monitoring()
    except KeyboardInterrupt:
        print("\n\n✅ Programm beendet.")
    except Exception as e:
        logger.error(f"❌ Kritischer Fehler: {e}")
        raise


if __name__ == "__main__":
    main()
