# Poker Probability Penguin

Silly-named school project tool for Texas Hold'em card tracking and odds.

## Features
- Track seen cards and remaining deck
- Flush outs calculator
- Monte Carlo equity vs a random opponent (7-card hand evaluator: all categories, kickers and the wheel)

## Run
```bash
python3 poker_penguin.py
```

Commands:
- `see Ah Kd 2c` to mark cards as seen
- `equity AhKh 2c3d4h` for approx equity
- `outs` then enter hole and board
- `reset`
- `q`

Pure Python, no installs. Functional for demo and learning.

## Test
```bash
python3 -m unittest discover -s tests -v
```

## License
MIT. See [LICENSE](LICENSE).
