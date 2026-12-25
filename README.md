# Advent of Code 2026 🎄

## Benchmark Results

<!-- BENCHMARK_RESULTS_START -->
| Day | Stars | Part 1 | Part 2 | Total | Solution |
|----:|:-----:|-------:|-------:|------:|:---------|
| 01 | ⭐⭐ | 0.08ms 🟢 | 0.07ms 🟢 | 0.15ms 🟢 | [01-opus-5.6.py](01-opus-5.6.py) · 4 versions |
| 02 | ⭐⭐ | 2584.89ns 🟢 | 112.18ns 🟢 | 2697.07ns 🟢 | [02-opus-5.6.py](02-opus-5.6.py) · 4 versions |
| 03 | ⭐⭐ | 0.18ms 🟢 | 5.38ms 🟢 | 5.56ms 🟢 | [03-opus-5.6.py](03-opus-5.6.py) · 4 versions |
| 04 | ⭐⭐ | 0.13ms 🟢 | 0.05ms 🟢 | 0.18ms 🟢 | [04-claude.py](04-claude.py) · 4 versions |
| 05 | ⭐⭐ | 0.02ms 🟢 | 0.23ms 🟢 | 0.25ms 🟢 | [05-opus-5.6.py](05-opus-5.6.py) · 4 versions |
| 06 | ⭐⭐ | 0.49ms 🟢 | 0.49ms 🟢 | 0.98ms 🟢 | [06-opus-5.6.py](06-opus-5.6.py) · 4 versions |
| 07 | ⭐⭐ | 0.12ms 🟢 | 0.68ms 🟢 | 0.80ms 🟢 | [07-opus-5.6.py](07-opus-5.6.py) · 4 versions |
| 08 | ⭐⭐ | 1646.79ns 🟢 | 3092.34ns 🟢 | 4739.13ns 🟢 | [08-opus-5.6.py](08-opus-5.6.py) · 4 versions |
| 09 | ⭐⭐ | 0.34ms 🟢 | 1.91ms 🟢 | 2.25ms 🟢 | [09-opus-5.6.py](09-opus-5.6.py) · 4 versions |
| 10 | ⭐⭐ | 0.25ms 🟢 | 18.00ms 🟢 | 18.25ms 🟢 | [10-opus-5.6.py](10-opus-5.6.py) · 4 versions |
| 11 | ⭐⭐ | 0.03ms 🟢 | 0.13ms 🟢 | 0.16ms 🟢 | [11-opus-5.6.py](11-opus-5.6.py) · 4 versions |
| 12 | ⭐⭐ | 1.02ms 🟢 | - | 1.02ms 🟢 | [12-opus-5.6.py](12-opus-5.6.py) · 4 versions |
| **Total** | **24** ⭐ | 2.66ms 🟢 | 26.94ms 🟢 | 29.61ms 🟢 | |

**Other versions**

| Day | Solution | Stars | Part 1 | Part 2 | Total | vs fastest |
|----:|:---------|:-----:|-------:|-------:|------:|:-----------|
| 01 | [01-opus-5.6.py](01-opus-5.6.py) | ⭐⭐ | 0.08ms | 0.07ms | 0.15ms | 🏆 fastest |
| 01 | [01-astra.py](01-astra.py) | ⭐⭐ | 0.09ms | 0.09ms | 0.18ms | 1.2× slower |
| 01 | [01.py](01.py) | ⭐⭐ | 0.11ms | 0.12ms | 0.23ms | 1.5× slower |
| 01 | [01-claude.py](01-claude.py) | ⭐⭐ | 0.11ms | 0.12ms | 0.23ms | 1.5× slower |
| 02 | [02-opus-5.6.py](02-opus-5.6.py) | ⭐⭐ | 2584.89ns | 112.18ns | 2697.07ns | 🏆 fastest |
| 02 | [02-astra.py](02-astra.py) | ⭐⭐ | 0.01ms | 169.58ns | 0.01ms | 3.8× slower |
| 02 | [02-claude.py](02-claude.py) | ⭐⭐ | 0.01ms | 471.46ns | 0.01ms | 3.9× slower |
| 02 | [02.py](02.py) | ⭐⭐ | 0.05ms | 0.11ms | 0.16ms | 59× slower |
| 03 | [03-opus-5.6.py](03-opus-5.6.py) | ⭐⭐ | 0.18ms | 5.38ms | 5.56ms | 🏆 fastest |
| 03 | [03-claude.py](03-claude.py) | ⭐⭐ | 0.22ms | 6.72ms | 6.94ms | 1.2× slower |
| 03 | [03-astra.py](03-astra.py) | ⭐⭐ | 0.43ms | 7.99ms | 8.42ms | 1.5× slower |
| 03 | [03.py](03.py) | ⭐⭐ | 14.26ms | 1.25s | 1.26s | 227× slower |
| 04 | [04-claude.py](04-claude.py) | ⭐⭐ | 0.13ms | 0.05ms | 0.18ms | 🏆 fastest |
| 04 | [04-opus-5.6.py](04-opus-5.6.py) | ⭐⭐ | 0.14ms | 0.04ms | 0.18ms | ≈ same |
| 04 | [04-astra.py](04-astra.py) | ⭐⭐ | 0.59ms | 0.51ms | 1.10ms | 6.1× slower |
| 04 | [04.py](04.py) | ⭐⭐ | 2.54ms | 53.99ms | 56.53ms | 314× slower |
| 05 | [05-opus-5.6.py](05-opus-5.6.py) | ⭐⭐ | 0.02ms | 0.23ms | 0.25ms | 🏆 fastest |
| 05 | [05-claude.py](05-claude.py) | ⭐⭐ | 0.02ms | 0.30ms | 0.32ms | 1.3× slower |
| 05 | [05-astra.py](05-astra.py) | ⭐⭐ | 0.01ms | 2.22ms | 2.23ms | 8.9× slower |
| 05 | [05.py](05.py) | ⭐⭐ | 0.03ms | 8.74ms | 8.77ms | 35× slower |
| 06 | [06-opus-5.6.py](06-opus-5.6.py) | ⭐⭐ | 0.49ms | 0.49ms | 0.98ms | 🏆 fastest |
| 06 | [06-astra.py](06-astra.py) | ⭐⭐ | 0.73ms | 0.75ms | 1.48ms | 1.5× slower |
| 06 | [06-claude.py](06-claude.py) | ⭐⭐ | 0.85ms | 1.04ms | 1.89ms | 1.9× slower |
| 06 | [06.py](06.py) | ⭐⭐ | 2.09ms | 1.22ms | 3.31ms | 3.4× slower |
| 07 | [07-opus-5.6.py](07-opus-5.6.py) | ⭐⭐ | 0.12ms | 0.68ms | 0.80ms | 🏆 fastest |
| 07 | [07-claude.py](07-claude.py) | ⭐⭐ | 0.12ms | 0.83ms | 0.95ms | 1.2× slower |
| 07 | [07-astra.py](07-astra.py) | ⭐⭐ | 0.16ms | 0.86ms | 1.02ms | 1.3× slower |
| 07 | [07.py](07.py) | ⭐⭐ | 0.39ms | 34.67ms | 35.06ms | 44× slower |
| 08 | [08-opus-5.6.py](08-opus-5.6.py) | ⭐⭐ | 1646.79ns | 3092.34ns | 4739.13ns | 🏆 fastest |
| 08 | [08-astra.py](08-astra.py) | ⭐⭐ | 2855.10ns | 4015.05ns | 6870.15ns | 1.4× slower |
| 08 | [08.py](08.py) | ⭐⭐ | 6229.88ns | 0.01ms | 0.02ms | 3.4× slower |
| 08 | [08-claude.py](08-claude.py) | ⭐⭐ | 6296.57ns | 0.01ms | 0.02ms | 3.4× slower |
| 09 | [09-opus-5.6.py](09-opus-5.6.py) | ⭐⭐ | 0.34ms | 1.91ms | 2.25ms | 🏆 fastest |
| 09 | [09-claude.py](09-claude.py) | ⭐⭐ | 0.65ms | 2.07ms | 2.72ms | 1.2× slower |
| 09 | [09-astra.py](09-astra.py) | ⭐⭐ | 0.94ms | 4.48ms | 5.42ms | 2.4× slower |
| 09 | [09.py](09.py) | ⭐⭐ | 17.87ms | 273.69ms | 291.56ms | 130× slower |
| 10 | [10-opus-5.6.py](10-opus-5.6.py) | ⭐⭐ | 0.25ms | 18.00ms | 18.25ms | 🏆 fastest |
| 10 | [10-claude.py](10-claude.py) | ⭐⭐ | 0.39ms | 19.08ms | 19.47ms | 1.1× slower |
| 10 | [10-astra.py](10-astra.py) | ⭐⭐ | 0.54ms | 20.21ms | 20.75ms | 1.1× slower |
| 10 | [10.py](10.py) | ⭐⭐ | 1.05ms | 1.20s | 1.20s | 66× slower |
| 11 | [11-opus-5.6.py](11-opus-5.6.py) | ⭐⭐ | 0.03ms | 0.13ms | 0.16ms | 🏆 fastest |
| 11 | [11-claude.py](11-claude.py) | ⭐⭐ | 0.03ms | 0.61ms | 0.64ms | 4.0× slower |
| 11 | [11-astra.py](11-astra.py) | ⭐⭐ | 0.03ms | 0.71ms | 0.74ms | 4.6× slower |
| 11 | [11.py](11.py) | ⭐⭐ | 0.77ms | 303.03ms | 303.80ms | 1899× slower |
| 12 | [12-opus-5.6.py](12-opus-5.6.py) | ⭐⭐ | 1.02ms | - | 1.02ms | 🏆 fastest |
| 12 | [12-astra.py](12-astra.py) | ⭐⭐ | 5.60ms | - | 5.60ms | 5.5× slower |
| 12 | [12-claude.py](12-claude.py) | ⭐⭐ | 18.54ms | - | 18.54ms | 18× slower |
| 12 | [12.py](12.py) | ⭐⭐ | 1.11s | - | 1.11s | 1088× slower |

Legend: 🟢 < 100ms · 🟡 100ms - 1s · 🔴 > 1s · ⭐ part solved · ✏️ no answer yet · 🕑 not unlocked yet · ❌ error · ⏰ timed out (> 5 min)

Measured with Python 3.15.3 on macOS arm64, last run 2026-12-25.
<!-- BENCHMARK_RESULTS_END -->
