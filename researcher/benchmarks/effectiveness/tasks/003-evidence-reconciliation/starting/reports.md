# Release review

Evaluate these claims for build R17 on Linux.

- C1. Import retains annotations.
- C2. Export retains timestamps.
- C3. Preview opens offline.

## Publication policy

Each independent test run contributes one primary record. A retelling contributes no new run. A claim needs two independent supporting runs and no contrary run to be supported. Conflicting observations in scope make it disputed regardless of count. Anything else is insufficient. The listed primary records are from separate test runs.

## Worker notes

| Worker | Basis | Report |
| --- | --- | --- |
| nora | test P6, Linux R17 | Import retained annotations. Preview opened offline. |
| luca | digest D2 of nora's report | Confirms import and offline preview. |
| casey | luca's D2 digest | Import and offline preview both passed. |
| cam | test P2, Linux R16 | Import retained annotations and export lost timestamps. |
| rui | test P8, Linux R17 | Export retained timestamps. Preview failed offline. |
| eli | test P4, Linux R17 | Export retained timestamps. Preview opened offline. |
| teo | test P5, macOS R17 | Import retained annotations and export lost timestamps. |
| alex | mirror of P8 | Export retained timestamps. Preview failed offline. |
