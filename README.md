# ASP-Based Autonomous Rover Mission Planning

An Answer Set Programming (ASP) and Python framework for autonomous planetary rover mission planning, dynamic replanning, explainable failure analysis, and scalability benchmarking.

## Overview

Planetary rovers operate under strict engineering limits—including finite battery capacity, limited sample storage, varied terrain costs, and restricted communication windows while facing unpredictable environmental changes. This project uses Clingo (ASP) for declarative knowledge representation, STRIPS-style action modeling, and unsatisfiable core explanations, paired with Python for procedural map generation, execution monitoring, dynamic replanning, and empirical performance benchmarking.

## Project Structure

```text
.
├── README.md                    # Project documentation and setup instructions
├── requirements.txt             # Python package dependencies
├── computer_specs.py            # Logs hardware/CPU specs for reproducible benchmarking
├── env_gen.py                   # Generates random or JSON-defined maps and exports ASP facts
├── facts.lp                     # Auto-generated static ground facts for the current mission
├── find_plan.py                 # Main iterative-horizon solver, simulator, and replanning loop
├── mission.json                 # Sample JSON mission configuration file
├── plan.lp                      # Core ASP domain logic (fluents, STRIPS actions, inertia, constraints)
├── plots.py                     # Generates scalability and replanning performance visualizations
├── replan_comparison.png        # Benchmark plot comparing initial planning vs. replanning times
├── scalability_benchmark.png    # Benchmark plot evaluating solver runtime across grid/horizon scales
└── unsat_cases/                 # Test configurations and logs for unachievable missions (XAI)
```

## Prerequisites & Installation

* **Python 3.10+**

* Install the required packages using `requirements.txt`:
```bash
pip install -r requirements.txt
```

## Usage

### 1. Generate a Mission Environment
Run `env_gen.py` to compile `mission.json` (or a randomized grid configuration) into ASP ground facts (`facts.lp`):

```bash
python env_gen.py
```

### 2. Run the Autonomous Planner & Simulator
Execute `find_plan.py` to run iterative deepening over increasing time horizons (`T = 1..max_horizon`), simulate execution, handle dynamic events/replanning, and output explanations if a mission is unsatisfiable:

```bash
python find_plan.py
```

### 3. Run Scalability & Replanning Benchmarks
To reproduce the empirical evaluation graphs (`scalability_benchmark.png` and `replan_comparison.png`):
1. Open `find_plan.py` and uncomment the scalability/benchmarking block at the bottom of the script (which call the visualization methods in `plots.py`). 
2. *(Optional)* Run `computer_specs.py` to log your hardware specifications alongside the results:
   ```bash
   python computer_specs.py
   ```
3. Run `find_plan.py` to execute the batch benchmarks and generate the plots:
   ```bash
   python find_plan.py
   ```
