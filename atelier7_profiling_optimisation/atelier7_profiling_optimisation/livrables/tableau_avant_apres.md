| Version | Temps (s) | Gain vs v0 | Pic memoire Python (Mo) |
|---|---:|---:|---:|
| v0 - script lent | 2.448 | x1.0 | 15.5 |
| v1 - dict + lru_cache | 0.076 | x32.3 | 13.5 |
| v2 - generateurs | 0.079 | x30.9 | 15.0 |
| v3 - pandas / numpy | 0.035 | x69.0 | 6.4 |
