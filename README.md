# 🚀 Crypto Breakout & Breakdown Scanner

Ein umfassendes Multi-Strategie-System zur Überwachung von Kryptowährungen mit Echtzeit-Signal-Generierung.

## ✨ Features

### 📊 Technische Indikatoren
Das System verwendet **15+ technische Indikatoren**:
- **RSI** (Relative Strength Index) - Überkauft/Überverkauft Zonen
- **MACD** (Moving Average Convergence Divergence) - Trend und Momentum
- **Bollinger Bands** - Volatilität und Breakouts
- **Stochastic Oscillator** - Momentum-Indikator
- **ATR** (Average True Range) - Volatilitätsmessung
- **EMA/SMA** (Exponential/Simple Moving Averages) - Trend-Erkennung
- **Volume Analysis** - Volumen-basierte Signale
- **OBV** (On-Balance Volume) - Volumen-Momentum
- **VWAP** (Volume Weighted Average Price) - Institutionelle Levels
- **Ichimoku Cloud** - Komplett Trend-System
- **ADX** (Average Directional Index) - Trend-Stärke
- **CCI** (Commodity Channel Index) - Zyklische Wendepunkte
- **Momentum Indicators** - Geschwindigkeit der Preisbewegung

### 🎯 Trading-Strategien
Das System implementiert **6 verschiedene Strategien** mit adaptiver Gewichtung:

1. **Trend Following Strategy** (25% Gewichtung)
   - Multi-Timeframe EMA-Analyse (9, 21, 50, 200 Perioden)
   - Erkennt starke Trends und Trend-Umkehrungen
   - Ideal für stark trendende Märkte

2. **Momentum Strategy** (20% Gewichtung)
   - Kombiniert RSI, MACD, Stochastic und ADX
   - Erkennt Überkauft/Überverkauft Zustände
   - Misst Trend-Stärke und Momentum-Shifts

3. **Volatility Breakout Strategy** (20% Gewichtung)
   - Bollinger Band Squeeze Detection
   - ATR-basierte Breakout-Erkennung
   - Identifiziert explosive Bewegungen

4. **Volume Analysis Strategy** (15% Gewichtung)
   - OBV Trend-Analyse
   - VWAP-Position Bewertung
   - Volume Spike Detection
   - Volume-Price Divergence

5. **Mean Reversion Strategy** (10% Gewichtung)
   - Z-Score basierte Überverkauft/Überkauft Levels
   - CCI für extreme Zustände
   - Reversal Detection

6. **Ichimoku Strategy** (10% Gewichtung)
   - Komplette Ichimoku Cloud Analyse
   - Tenkan/Kijun Cross Detection
   - Cloud Support/Resistance

### ⚖️ Adaptives Gewichtungssystem

Das System passt die Strategie-Gewichtungen automatisch an die Marktbedingungen an:

- **Trending Market** (starker Trend):
  - Trend Following: 35%
  - Momentum: 25%
  - Mean Reversion: 5%

- **Ranging Market** (Seitwärtsbewegung):
  - Mean Reversion: 30%
  - Volume Analysis: 25%
  - Trend Following: 15%

- **Volatile Market** (hohe Volatilität):
  - Volatility Breakout: 35%
  - Volume Analysis: 25%
  - Momentum: 20%

### 🎯 Signal-Generierung

Das System generiert **4 Signal-Typen**:
- **STRONG_BUY** - Sehr starkes Kauf-Signal (Score ≥ 0.75)
- **BUY** - Kauf-Signal (Score ≥ 0.5)
- **SELL** - Verkauf-Signal (Score ≤ -0.5)
- **STRONG_SELL** - Sehr starkes Verkauf-Signal (Score ≤ -0.75)

Jedes Signal enthält:
- **Konfidenz-Score** (0-100%)
- **Gewichteter Gesamt-Score** (-1 bis +1)
- **Aktuelle Marktbedingung**
- **Detaillierte Gründe** für das Signal
- **Alle Strategie-Scores**
- **Alle Indikator-Werte**

### 🔒 Sicherheit & Stabilität

- **Rate-Limiting**: Respektiert Exchange-Limits (60 Calls/Minute)
- **Data Caching**: Minimiert API-Aufrufe (5 Minuten Cache)
- **Error Handling**: Robuste Fehlerbehandlung für Netzwerk-/Exchange-Fehler
- **Data Validation**: Überprüft Datenqualität und -vollständigkeit
- **Logging**: Umfassendes Logging aller Aktivitäten

## 🚀 Installation

### 1. Voraussetzungen
- Python 3.8 oder höher
- pip (Python Package Manager)

### 2. Dependencies installieren
```bash
pip install -r requirements.txt
```

Die Requirements beinhalten:
- **ccxt** - Unified Crypto Exchange API
- **numpy** - Numerische Berechnungen
- **pandas** - Datenanalyse und -manipulation

## ⚙️ Konfiguration

Bearbeite `config.json` für deine Bedürfnisse:

```json
{
  "exchange": "binance",
  "symbols": [
    "BTC/USDT",
    "ETH/USDT",
    "BNB/USDT"
  ],
  "timeframe": "15m",
  "lookback_periods": 200,
  "rate_limit_per_minute": 60,
  "cache_duration_minutes": 5,
  "signal_threshold": 0.5,
  "strong_signal_threshold": 0.75,
  "check_interval_seconds": 300
}
```

### Konfigurationsparameter

- **exchange**: Exchange-Name (binance, coinbase, kraken, kucoin, bybit)
- **symbols**: Liste der zu überwachenden Trading-Paare
- **timeframe**: Zeitrahmen für Kerzen (1m, 5m, 15m, 30m, 1h, 4h, 1d)
- **lookback_periods**: Anzahl historischer Kerzen für Analyse (mindestens 100)
- **rate_limit_per_minute**: Maximale API-Aufrufe pro Minute
- **cache_duration_minutes**: Wie lange Daten gecacht werden
- **signal_threshold**: Schwellwert für normale Signale (0-1)
- **strong_signal_threshold**: Schwellwert für starke Signale (0-1)
- **check_interval_seconds**: Zeit zwischen Scans in Sekunden

## 🎮 Verwendung

### Einfacher Start
```bash
python crypto_monitor.py
```

### Was passiert dann?

1. **Initialisierung**: System lädt Konfiguration und verbindet zur Exchange
2. **Kontinuierliches Monitoring**:
   - Lädt OHLCV-Daten für alle konfigurierten Symbole
   - Berechnet alle technischen Indikatoren
   - Führt alle Strategien aus
   - Erkennt Marktbedingungen
   - Berechnet gewichtete Scores
   - Generiert Signale wenn Schwellwerte erreicht werden
3. **Signal-Ausgabe**: Zeigt detaillierte Signal-Informationen im Terminal
4. **Logging**: Speichert alle Aktivitäten in `crypto_monitor.log`
5. **Signal-Historie**: Speichert Signale in `signals_history.json`

### Beispiel-Output

```
================================================================================
🚨 STRONG_BUY SIGNAL 🚨
Symbol: BTC/USDT
Zeit: 2025-11-24 10:30:45
Preis: $43250.5000
Konfidenz: 82.5%
Score: 0.825

Gründe:
  • Marktbedingung: trending
  • trend_following: Stark Bullish (0.89)
  • momentum: Moderat Bullish (0.65)
  • volatility_breakout: Stark Bullish (0.91)

Strategie-Scores:
  📈 trend_following: 0.890
  📈 momentum: 0.650
  📈 volatility_breakout: 0.910
  📈 volume_analysis: 0.720
  📉 mean_reversion: -0.120
  📈 ichimoku: 0.780
================================================================================
```

## 📁 Datei-Struktur

Das Projekt ist **ultra-kompakt** mit nur 4 Dateien:

```
Crypto_breakout_breakdown_scanner/
│
├── crypto_monitor.py          # Hauptprogramm (alle Funktionen)
├── config.json                # Konfiguration
├── requirements.txt           # Dependencies
└── README.md                  # Diese Dokumentation

Generierte Dateien:
├── crypto_monitor.log         # Log-Datei (automatisch erstellt)
└── signals_history.json       # Signal-Historie (automatisch erstellt)
```

## 🔧 Anpassungen

### Andere Exchange verwenden
```json
{
  "exchange": "kraken"
}
```

Verfügbare Exchanges:
- binance (empfohlen)
- coinbase
- kraken
- kucoin
- bybit
- und 100+ weitere über CCXT

### Mehr Symbole hinzufügen
```json
{
  "symbols": [
    "BTC/USDT",
    "ETH/USDT",
    "XRP/USDT",
    "LINK/USDT",
    "UNI/USDT"
  ]
}
```

### Zeitrahmen ändern
```json
{
  "timeframe": "5m"
}
```

Kleinere Timeframes = mehr Signale, aber auch mehr Noise
Größere Timeframes = weniger Signale, aber höhere Qualität

### Signal-Schwellwerte anpassen
```json
{
  "signal_threshold": 0.4,
  "strong_signal_threshold": 0.7
}
```

Niedrigere Schwellwerte = mehr Signale
Höhere Schwellwerte = nur sehr starke Signale

## 📊 Strategie-Details

### Wie funktioniert das Gewichtungssystem?

1. **Marktbedingungen-Erkennung**:
   - ADX misst Trend-Stärke
   - ATR misst Volatilität
   - System klassifiziert Markt automatisch

2. **Adaptive Gewichtung**:
   - Jede Strategie bekommt einen Score (-1 bis +1)
   - Gewichtungen werden basierend auf Marktbedingung angepasst
   - Gewichteter Gesamtscore = Σ(Strategie-Score × Gewicht)

3. **Signal-Generierung**:
   - Wenn Gesamt-Score > Schwellwert → Signal
   - Konfidenz = |Score| × 100%
   - Gründe werden aus stärksten Strategien generiert

### Beispiel-Berechnung

```
Trending Market:
- Trend Following: 0.89 × 0.35 = 0.312
- Momentum: 0.65 × 0.25 = 0.163
- Volatility: 0.91 × 0.20 = 0.182
- Volume: 0.72 × 0.15 = 0.108
- Mean Rev: -0.12 × 0.05 = -0.006
- Ichimoku: 0.78 × 0.10 = 0.078
                    ─────────────
Gewichteter Score:              0.837

→ STRONG_BUY Signal (> 0.75)
→ Konfidenz: 83.7%
```

## 🛡️ Best Practices

### 1. Rate-Limiting beachten
- Standard: 60 Calls/Minute ist sicher für Binance
- Bei vielen Symbolen: Erhöhe `check_interval_seconds`
- System wartet automatisch bei Rate-Limit

### 2. Genug historische Daten
- Minimum: 100 Kerzen
- Empfohlen: 200 Kerzen
- Für längere Timeframes: Mehr Kerzen benötigt

### 3. Signal-Qualität
- Höhere Schwellwerte = bessere Signale
- Backtesting empfohlen
- Kombiniere mit eigener Analyse

### 4. Symbol-Auswahl
- Wähle liquide Märkte
- Vermeide zu viele Low-Cap Coins
- Fokus auf Qualität statt Quantität

## 📈 Performance-Tipps

### Schnellere Scans
```json
{
  "cache_duration_minutes": 10,
  "check_interval_seconds": 180
}
```

### Mehr Genauigkeit
```json
{
  "lookback_periods": 300,
  "timeframe": "5m"
}
```

### Weniger False Signals
```json
{
  "signal_threshold": 0.65,
  "strong_signal_threshold": 0.85
}
```

## 🐛 Troubleshooting

### "Nicht genug Daten" Warnung
- Erhöhe `lookback_periods`
- Wähle ein liquides Trading-Paar
- Prüfe Exchange-Status

### Rate-Limit Fehler
- Erhöhe `check_interval_seconds`
- Reduziere Anzahl der `symbols`
- Erhöhe `cache_duration_minutes`

### Exchange-Fehler
- Prüfe Internet-Verbindung
- Versuche anderen Exchange
- Prüfe Symbol-Schreibweise (z.B. BTC/USDT nicht BTC-USDT)

### Keine Signale
- Reduziere `signal_threshold`
- Markt ist zu ruhig
- Warte auf volatile Marktphasen

## 📝 Logging

Alle Aktivitäten werden in `crypto_monitor.log` gespeichert:
- Scan-Aktivitäten
- Gefundene Signale
- Fehler und Warnungen
- Performance-Metriken

## 💾 Signal-Speicherung

Signale werden automatisch in `signals_history.json` gespeichert:
- Zeitstempel
- Symbol
- Signal-Typ
- Konfidenz
- Preis
- Alle Indikator-Werte
- Strategie-Scores
- Gründe

Letzte 1000 Signale werden behalten.

## 🎓 Weitere Informationen

### CCXT Dokumentation
https://docs.ccxt.com/

### Technische Indikatoren erklärt
- https://www.investopedia.com/terms/t/technicalindicator.asp
- https://school.stockcharts.com/

### Trading-Strategien
- https://www.investopedia.com/articles/trading/

## ⚠️ Disclaimer

Dieses Tool dient nur zu Informationszwecken. Es ist **keine Finanzberatung**.

- Kryptowährungen sind hochriskant
- Signale sind keine Garantie für Gewinne
- Immer eigene Recherche durchführen (DYOR)
- Nur Kapital investieren, das Sie sich leisten können zu verlieren
- Backtesting empfohlen vor Live-Trading

## 📜 Lizenz

MIT License - Frei verwendbar für private und kommerzielle Zwecke.

## 🤝 Support

Bei Fragen oder Problemen:
- Prüfe die Logs in `crypto_monitor.log`
- Prüfe die Konfiguration in `config.json`
- Teste mit weniger Symbolen
- Verwende höhere Timeframes für Stabilität

## 🌟 Features im Detail

### Was macht dieses System besonders?

1. **Alle-in-One**: Alles in einer einzigen, übersichtlichen Datei
2. **15+ Indikatoren**: Umfassendste Analyse verfügbar
3. **6 Strategien**: Multi-Strategy Approach für Robustheit
4. **Adaptive Gewichtung**: Passt sich an Marktbedingungen an
5. **Intelligentes Caching**: Minimiert API-Aufrufe
6. **Rate-Limit Safe**: Kein Risiko von Exchange-Bans
7. **Fehler-Resistent**: Robuste Error-Handling
8. **Real-Time**: Kontinuierliches Monitoring
9. **Detaillierte Signale**: Alle Informationen auf einen Blick
10. **Einfach konfigurierbar**: JSON-Konfiguration

---

**Happy Trading! 🚀📈💰**
