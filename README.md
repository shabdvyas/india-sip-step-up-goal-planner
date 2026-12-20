# India SIP Step-Up Goal Planner

![Python](https://img.shields.io/badge/Python-3.x-blue)

Finds the starting monthly SIP (with yearly step-up) needed to reach a goal amount, and compares flat vs step-up SIP outcomes.

## Features

- Goal-based SIP solving by binary search
- Yearly step-up (e.g. 10%) modelling
- Flat SIP vs step-up SIP side-by-side comparison
- Inflation-adjusted (real) value of the goal corpus

## How to run

```bash
python3 india_sip_step_up_goal_planner.py
```

Runs a non-interactive demo with example scenarios. Python 3.10+, standard library only — no installation needed. Import `analyze(...)` / `demo_reports()` from the module to use it in your own code.

> Note: mutual fund investments are market-linked; assumed returns are illustrative.


## Author

**Shabd Vyas — AI Engineer**

- Website: https://shabdvyas.in
- LinkedIn: https://www.linkedin.com/in/shabdvyas
