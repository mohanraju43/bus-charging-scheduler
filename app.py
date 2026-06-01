import streamlit as st
import json
import os
import pandas as pd
import plotly.express as px
from scheduler.engine import SimulationEngine
# Page Config
st.set_page_config(page_title="Bus Charging Scheduler", layout="wide")
st.title("Electric Bus Charging Scheduler")
# Sidebar for configuration
st.sidebar.header("Optimization Weights")
w_wait = st.sidebar.slider("Individual Wait Time", 0.0, 1.0, 0.4)
w_fair = st.sidebar.slider("Operator Fairness", 0.0, 1.0, 0.4)
w_eff = st.sidebar.slider("Network Efficiency", 0.0, 1.0, 0.2)
weights = {
    "wait_time": w_wait,
    "fairness": w_fair,
    "efficiency": w_eff
}
# Load Scenario
scenario_dir = "scenarios"
scenarios = [f for f in os.listdir(scenario_dir) if f.endswith('.json')]
selected_scenario = st.sidebar.selectbox("Select Scenario", scenarios)
if selected_scenario:
    with open(os.path.join(scenario_dir, selected_scenario), 'r') as f:
        data = json.load(f)
    
    st.subheader(f"Scenario: {selected_scenario}")
    st.write(f"Total Buses: {len(data['buses'])}")
    
    if st.button("Run Simulation"):
        engine = SimulationEngine(data["buses"], weights)
        buses = engine.run()
        
        st.success("Simulation Complete!")
        
        # Display Results
        st.header("Simulation Results")
        
        # Gantt Chart for Charging
        st.subheader("Charging Schedule (Gantt Chart)")
        
        gantt_data = []
        timeline_data = []
        for b_id, bus in buses.items():
            timeline_data.append({
                "Bus ID": bus.id,
                "Operator": bus.operator,
                "Start Time (min)": bus.start_time,
                "Arrival Time (min)": bus.arrival_time,
                "Total Travel Time": bus.total_travel_time,
                "Total Wait Time": bus.total_wait_time,
                "Total Charge Time": bus.total_charging_time
            })
            
            # Find charge events
            charge_starts = [e for e in bus.events if e["type"] == "CHARGE_START"]
            charge_ends = [e for e in bus.events if e["type"] == "CHARGE_END"]
            
            for start_event, end_event in zip(charge_starts, charge_ends):
                gantt_data.append({
                    "Task": start_event["station"],
                    "Start": start_event["time"],
                    "Finish": end_event["time"],
                    "Bus": bus.id,
                    "Operator": bus.operator
                })
        
        if gantt_data:
            df_gantt = pd.DataFrame(gantt_data)
            # Convert integer minutes to dummy datetime for plotly timeline
            base_date = pd.Timestamp("2026-01-01 00:00:00")
            df_gantt["Start_DT"] = base_date + pd.to_timedelta(df_gantt["Start"], unit='m')
            df_gantt["Finish_DT"] = base_date + pd.to_timedelta(df_gantt["Finish"], unit='m')
            
            fig = px.timeline(df_gantt, x_start="Start_DT", x_end="Finish_DT", y="Task", color="Operator", text="Bus")
            fig.update_yaxes(autorange="reversed")
            
            # Formatting x-axis to show only time
            fig.update_layout(xaxis=dict(
                tickformat="%H:%M",
                title="Simulation Time"
            ))
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No charging events occurred.")
            
        # Summary Metrics
        st.subheader("Bus Summary")
        df_summary = pd.DataFrame(timeline_data)
        st.dataframe(df_summary)
        
        # Fairness Metrics
        st.subheader("Operator Fairness (Average Wait Time)")
        avg_wait = df_summary.groupby("Operator")["Total Wait Time"].mean().reset_index()
        fig_bar = px.bar(avg_wait, x="Operator", y="Total Wait Time", title="Average Wait Time per Operator")
        st.plotly_chart(fig_bar, use_container_width=True)
        
        # Detailed Event Log
        with st.expander("Detailed Event Logs"):
            for bus in buses.values():
                st.markdown(f"**Bus {bus.id} ({bus.operator})**")
                for e in bus.events:
                    details = e.get("details") or ""
                    st.text(f"  Time: {e['time']:03d} | {e['type']:<20} | Station: {str(e['station']):<4} | {details}")
