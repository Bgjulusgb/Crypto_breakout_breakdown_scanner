# 🚀 Quick Start Guide

## 3 Schritte zum Start:

### 1️⃣ Installation
```bash
pip install -r requirements.txt
```

### 2️⃣ Konfiguration (Optional)
Bearbeite `config.json` nach deinen Wünschen:
- Symbole hinzufügen/entfernen
- Timeframe ändern (1m, 5m, 15m, 1h, etc.)
- Signal-Schwellwerte anpassen

### 3️⃣ Starten
```bash
python crypto_monitor.py
```

Das war's! Das System startet und überwacht automatisch die konfigurierten Kryptowährungen.

## 📋 Was macht das Programm?

✅ Holt kontinuierlich Krypto-Daten von der Exchange (Standard: Binance)
✅ Berechnet 15+ technische Indikatoren (RSI, MACD, Bollinger Bands, etc.)
✅ Führt 6 verschiedene Trading-Strategien aus
✅ Erkennt automatisch Marktbedingungen (Trending/Ranging/Volatile)
✅ Generiert Kauf/Verkauf-Signale mit Konfidenz-Scores
✅ Zeigt detaillierte Analysen im Terminal
✅ Speichert alle Signale in `signals_history.json`
✅ Loggt alle Aktivitäten in `crypto_monitor.log`

## 🎯 Signal-Typen

- **STRONG_BUY** 📈📈 - Sehr starkes Kauf-Signal (>75% Konfidenz)
- **BUY** 📈 - Kauf-Signal (>50% Konfidenz)
- **SELL** 📉 - Verkauf-Signal (<-50% Konfidenz)
- **STRONG_SELL** 📉📉 - Sehr starkes Verkauf-Signal (<-75% Konfidenz)

## ⚙️ Wichtige Parameter

| Parameter | Standard | Beschreibung |
|-----------|----------|--------------|
| timeframe | 15m | Zeitrahmen für Kerzen |
| check_interval_seconds | 300 | Zeit zwischen Scans (5 Min) |
| signal_threshold | 0.5 | Schwellwert für Signale |
| rate_limit_per_minute | 60 | Max API-Calls pro Minute |

## 🔄 Timeframe-Empfehlungen

- **1m-5m**: Scalping, viele Signale, mehr Noise
- **15m-30m**: Intraday Trading (empfohlen für Start)
- **1h-4h**: Swing Trading, weniger aber qualitativ bessere Signale
- **1d**: Position Trading, langfristige Trends

## 💡 Tipps

### Für mehr Signale:
```json
{
  "signal_threshold": 0.4,
  "timeframe": "5m"
}
```

### Für bessere Signal-Qualität:
```json
{
  "signal_threshold": 0.65,
  "strong_signal_threshold": 0.85,
  "timeframe": "1h"
}
```

### Für viele Coins:
```json
{
  "check_interval_seconds": 600,
  "cache_duration_minutes": 10
}
```

## 🛑 Stoppen

Drücke `Ctrl+C` zum Beenden.
Das Programm zeigt dann eine Zusammenfassung aller gefundenen Signale.

## 📊 Output-Dateien

- `crypto_monitor.log` - Komplette Logs aller Aktivitäten
- `signals_history.json` - Alle generierten Signale mit Details

## ⚠️ Wichtig

- Dies ist **KEINE Finanzberatung**
- Signale sind keine Garantie für Gewinne
- Immer eigene Recherche durchführen (DYOR)
- Mit kleinen Beträgen testen
- Backtesting empfohlen

## 📚 Mehr Details

Siehe [README.md](README.md) für ausführliche Dokumentation.

---

**Viel Erfolg! 🎯📈**
