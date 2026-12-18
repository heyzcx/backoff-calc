# backoff-calc

Exponential backoff retry delay calculator. Given a base delay, growth
factor, cap, and attempt count, it prints the full retry schedule —
per-attempt delay and cumulative wait — with optional jitter strategies
(`none`, `full`, `equal`, following the AWS Architecture Blog
definitions). Handy when tuning retry policies for APIs, VPS
provisioning scripts, and health checks so a failing endpoint is not
hammered and the worst-case total wait is known up front.

Zero-dependency Python CLI (3.8+).

## Install

No installation needed — clone and run:

```bash
git clone https://github.com/heyzcx/backoff-calc.git
cd backoff-calc
python3 backoff_calc.py --help
```

## Usage

```bash
python3 backoff_calc.py [--base SECONDS] [--factor N] [--cap SECONDS]
                        [--attempts N] [--jitter none|full|equal]
                        [--seed N] [--json]
```

| Option       | Default | Meaning                                  |
|--------------|---------|------------------------------------------|
| `--base`     | `1`     | First retry delay, in seconds            |
| `--factor`   | `2`     | Growth factor per attempt                |
| `--cap`      | `60`    | Maximum delay, in seconds                |
| `--attempts` | `8`     | Number of retries                        |
| `--jitter`   | `none`  | `none`, `full` (uniform 0..raw), or `equal` (raw/2 + uniform 0..raw/2) |
| `--seed`     | —       | Seed for reproducible jitter             |
| `--json`     | off     | Emit JSON instead of a table             |

The raw delay for attempt *n* is `min(cap, base * factor ** (n - 1))`.

## Examples

Default schedule (1s doubling, capped at 60s, 8 attempts):

```bash
$ python3 backoff_calc.py
base=1.0s factor=2.0 cap=60.0s attempts=8 jitter=none
attempt        raw       delay    cumulative
      1         1s          1s            1s
      2         2s          2s            3s
      3         4s          4s            7s
      4         8s          8s           15s
      5        16s         16s           31s
      6        32s         32s          1m3s
      7         1m          1m         2m3s
      8         1m          1m         3m3s
total wait: 3m3s  average delay: 22.875s  max delay: 1m
```

Full jitter with a fixed seed (reproducible), as JSON:

```bash
python3 backoff_calc.py --base 0.5 --cap 30 --attempts 5 \
    --jitter full --seed 42 --json
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```
