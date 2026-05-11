import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="PWR Racing Team - Real Case", page_icon="⚙️", layout="wide")

# Colors matching PWR Racing Team visual identity
colors_from_logo = ["#18A0FB", "#E31B23", "#0A2540", "#FFC107"]
pio_template = "plotly_white"

# --- HEADER AND LOGO ---
logo_col1, logo_col2, logo_col3 = st.columns([1, 1, 1])
with logo_col2:
    try:
        st.image("logo.png", use_container_width=True)
    except FileNotFoundError:
        pass # Failsafe

st.title("PWR Racing Team: Real Case Scenario – Operational Strategy")
st.markdown("**Dear Judges, welcome to our decision-making model. This tool serves to optimize OPEX procedures for thermal processes in our machine park.**")
st.divider()

# --- SIDEBAR (PARAMETERS AFFECTING THE CHART) ---
st.sidebar.header("⚙️ Investigated Machine Parameters")

e_start = st.sidebar.slider(
    "Warm-up Energy (E_start) [kWh]", 
    min_value=50, max_value=500, value=80, step=10,
    help="Peak energy consumption required to overcome the thermal inertia of a cooled machine."
)

p_hold = st.sidebar.slider(
    "Standby Power (P_hold) [kW]", 
    min_value=1, max_value=50, value=6, step=1,
    help="Constant power consumption required to maintain thermal equilibrium, assumed as 10-25% of nominal power according to our Cost Explanation File."
)

t_reheat = st.sidebar.slider(
    "Reheating Time [h]", 
    min_value=0.0, max_value=5.0, value=3.0, step=0.5,
    help="Lost productive time (Non-Value Added Time). We incur full fixed workshop costs during this time."
)

st.sidebar.subheader("Financial Data (Consistent with Cost File)")
c_elec = st.sidebar.number_input("Energy Cost (EUR/kWh)", value=0.37, disabled=True, 
                                 help="Fixed rate from the RT16e Cost and Emission Explanation document.")
c_fixed = st.sidebar.number_input("Fixed Costs (EUR/h)", value=10.88, disabled=True, 
                                  help="Rent, general electricity, heating, and security (Sum calculated in the RT16e Cost File).")

# --- CALCULATION LOGIC ---
# One-time machine restart cost (electricity cost for heating up + cost of empty hall hours)
shutdown_cost = (e_start * c_elec) + (t_reheat * c_fixed)
# Cost of one hour of temperature maintenance
hourly_standby_cost = p_hold * c_elec
# Break-even point (intersection) - avoiding division by 0
break_even_hours = shutdown_cost / hourly_standby_cost if hourly_standby_cost > 0 else 0

# --- TABS CONFIGURATION ---
tab1, tab2 = st.tabs(["📚 PWR Racing Team Methodology", "📈 Real-Time Real Case Calculation"])

# ==========================================
# TAB 1: THEORY AND FORMULAS
# ==========================================
with tab1:
    st.header("OPEX Management Methodology in PWR Racing Team")
    
    st.subheader("1. Energy Trade-off")
    st.markdown("""
    The production of RT16e car components requires the use of machines with high **thermal inertia** (e.g., nitriding furnaces, autoclaves). According to the analysis in our manufacturing documentation, every work interruption forces us to make an optimization decision.
    
    Our business model excludes making decisions based on "gut feeling". Instead, we have defined a rigorous mathematical cost model for regaining production readiness, comparing two extreme strategies.
    """)

    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("### Strategy A: Standby Mode")
        st.markdown("""
        An approach based on keeping the machine in an "idle" state.
        
        **Our cost model:**
        """)
        st.latex(r"C_{standby} = (P_{hold} \cdot t_{break} \cdot 0.37) + C_{fixed}")
        st.markdown("""
        * **Variable Cost:** Results from continuous, slow energy consumption ($P_{hold}$) priced at 0.37 EUR/kWh.
        * **Workshop Costs ($C_{fixed}$):** Include security, lighting, and rent (calculated at 10.88 EUR/h).
        """)

    with col_b:
        st.markdown("### Strategy B: Full Shutdown")
        st.markdown("""
        Complete power cutoff to stop the energy meter.
        
        **Our cost model:**
        """)
        st.latex(r"C_{shutdown} = (E_{start} \cdot 0.37) + (t_{reheat} \cdot C_{fixed})")
        st.markdown("""
        * **Energy Shock ($E_{start}$):** A massive energy pulse required for a "cold start".
        * **Opportunity Cost (Lead Time):** Production stands still for the duration of $t_{reheat}$, while we still have to pay the hourly workshop rate ($C_{fixed}$).
        """)

    st.divider()

    st.subheader("2. Operational and Environmental Impacts")
    
    comparison_data = {
        "Criterion": ["Operational Efficiency (OEE)", "Budget Management", "Maintenance"],
        "Standby Mode": [
            "Guarantees immediate machine readiness after the operator returns.",
            "Requires a constant cash flow for 'empty' kilowatt-hours.",
            "Eliminates thermal shock, significantly extending the lifespan of heating components."
        ],
        "Full Shutdown": [
            "Introduces a bottleneck at the beginning of each production shift.",
            "Protects the budget during long downtimes (e.g., holidays, weekends).",
            "Increases the Performance Drop (PD) rate by constantly exposing the machine to thermal expansion."
        ]
    }
    st.table(pd.DataFrame(comparison_data).set_index("Criterion"))

# ==========================================
# TAB 2: LIVE SIMULATION (CHART)
# ==========================================
with tab2:
    st.subheader("📊 Break-Even Point (BEP) Simulation")

    # Displaying metrics at the top
    col1, col2, col3 = st.columns(3)
    col1.metric("Critical Break-Even Point (BEP)", f"{break_even_hours:.1f} hrs", "Standby profitability limit", delta_color="off")
    col2.metric("Shutdown Procedure Cost", f"€ {shutdown_cost:.2f}", "- Fixed resumption cost", delta_color="inverse")
    col3.metric("Standby Cost Rate", f"€ {hourly_standby_cost:.2f}/h", "- Capital leak", delta_color="inverse")

    st.divider()

    # Generating data for the chart
    max_hours = max(48, int(break_even_hours * 1.5))
    hours = np.linspace(0, max_hours, 200)

    standby_costs = hours * hourly_standby_cost
    shutdown_costs = np.full_like(hours, shutdown_cost)

    # Building the PLOTLY Chart
    fig = go.Figure()

    # Standby Line
    fig.add_trace(go.Scatter(
        x=hours, y=standby_costs, 
        mode='lines', 
        name='Standby Strategy (Maintenance Costs)',
        line=dict(color=colors_from_logo[0], width=4) # Light blue PWR
    ))

    # Shutdown Line
    fig.add_trace(go.Scatter(
        x=hours, y=shutdown_costs, 
        mode='lines', 
        name='Shutdown Strategy (Cold Start + Workshop Costs)',
        line=dict(color=colors_from_logo[1], width=4, dash='dash') # Dashed red PWR
    ))

    # Break-Even Point Marker
    fig.add_trace(go.Scatter(
        x=[break_even_hours], y=[shutdown_cost],
        mode='markers+text',
        name='Break-Even Point (BEP)',
        text=[f" BEP: {break_even_hours:.1f}h"],
        textposition="top left",
        textfont=dict(size=14, color=colors_from_logo[2]),
        marker=dict(color=colors_from_logo[2], size=14, symbol='diamond')
    ))

    # Layout Configuration
    fig.update_layout(
        title="Cumulative OPEX Costs vs. Downtime Duration",
        xaxis_title="Production downtime duration [hours]",
        yaxis_title="Cumulative Cost of regaining readiness [EUR]",
        template=pio_template,
        legend=dict(yanchor="bottom", y=0.05, xanchor="right", x=0.95, bgcolor="rgba(255,255,255,0.8)"),
        hovermode="x unified",
        margin=dict(l=40, r=40, t=60, b=40)
    )

    # Shaded profitability zones with text
    fig.add_vrect(
        x0=0, x1=break_even_hours, 
        fillcolor=colors_from_logo[0], opacity=0.08, 
        layer="below", line_width=0,
        annotation_text="Recommendation: STANDBY", annotation_position="top left",
        annotation_font_color=colors_from_logo[0], annotation_font_size=16
    )
    
    fig.add_vrect(
        x0=break_even_hours, x1=max_hours, 
        fillcolor=colors_from_logo[1], opacity=0.08, 
        layer="below", line_width=0,
        annotation_text="Recommendation: SHUTDOWN", annotation_position="top right",
        annotation_font_color=colors_from_logo[1], annotation_font_size=16
    )

    st.plotly_chart(fig, use_container_width=True)

    # Dynamic Business Conclusion adjusting to variables
    st.info(f"""
    ### 💡 PWR Racing Team Operational Conclusion:
    As presented in the model above, the financial indifference point for this class of machines is exactly **{break_even_hours:.1f} hours**. 
    
    This parametrization determines our production hall management standards. For between-shift breaks (e.g., night pauses), the procedure mandates keeping the park in **Standby** mode, which saves valuable production time for subsequent milling or laminating operations. Conversely, for weekend downtimes (exceeding the {break_even_hours:.1f}-hour barrier), our operators are required to execute the **Full Shutdown** procedure to protect the team's budget from unjustified capital leakage due to energy charges.
    """)
