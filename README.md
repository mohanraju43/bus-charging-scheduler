# Electric Bus Charging Scheduler
A Python and Streamlit application that simulates and schedules charging for electric buses traveling between Bengaluru and Kochi.
## Installation
1. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
## Usage
Run the Streamlit application:
```bash
streamlit run app.py
```
## Features
- **Discrete Event Simulation**: Accurately models buses arriving at stations, waiting in queues, and charging.
- **Configurable Optimization**: Adjust weights for Individual Wait Time, Operator Fairness, and Network Efficiency using the Streamlit sidebar.
- **Gantt Chart**: Visualizes the charging schedule.
- **Scenarios**: Test the system under different loads by selecting JSON scenarios.
