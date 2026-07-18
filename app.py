import streamlit as st
import pandas as pd
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import random
from datetime import datetime, timedelta

# Set page configuration to wide layout and set page title
st.set_page_config(
    layout="wide",
    page_title="MuleHunter-X | The Spiderweb Fraud Catcher",
    page_icon="🕸️",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme styling and enterprise bank dashboard feel
st.markdown("""
<style>
    /* Global dark theme overrides */
    .stApp {
        background-color: #0E1117;
        color: #E2E8F0;
    }
    
    /* Header styling */
    .main-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.1rem;
        font-family: 'Outfit', sans-serif;
    }
    .subtitle {
        font-size: 1.1rem;
        color: #94A3B8;
        margin-bottom: 2rem;
    }
    
    /* Alert and Metric styling */
    .metric-container {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        flex: 1;
        background: #1E293B;
        border: 1px solid #334155;
        padding: 1.2rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        text-align: center;
        transition: transform 0.2s;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: #475569;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #F1F5F9;
        margin-bottom: 0.2rem;
    }
    .metric-label {
        font-size: 0.75rem;
        text-transform: uppercase;
        color: #94A3B8;
        letter-spacing: 0.05em;
    }
    
    /* Risk Badges */
    .risk-critical {
        color: #EF4444;
        font-weight: 800;
    }
    
    /* Custom info boxes */
    .info-box {
        background-color: #1E293B;
        border-left: 5px solid #3B82F6;
        padding: 1rem;
        border-radius: 4px;
        margin-bottom: 1.5rem;
    }
    .alert-box {
        background-color: #1E293B;
        border-left: 5px solid #EF4444;
        padding: 1rem;
        border-radius: 4px;
        margin-bottom: 1.5rem;
    }
    
    /* Buttons styling */
    div.stButton > button {
        background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%);
        color: white;
        border: none;
        padding: 0.6rem 1.2rem;
        font-weight: bold;
        border-radius: 8px;
        width: 100%;
        box-shadow: 0 4px 10px rgba(59, 130, 246, 0.3);
        transition: all 0.2s;
    }
    div.stButton > button:hover {
        background: linear-gradient(135deg, #60A5FA 0%, #3B82F6 100%);
        box-shadow: 0 6px 15px rgba(59, 130, 246, 0.5);
        color: white;
        transform: scale(1.02);
    }
</style>
""", unsafe_allow_html=True)


# --- INITIALIZE SESSION STATE ---
if "sim_triggered" not in st.session_state:
    st.session_state.sim_triggered = False
if "funds_frozen" not in st.session_state:
    st.session_state.funds_frozen = False
if "df_txns" not in st.session_state:
    st.session_state.df_txns = None
if "sim_amount" not in st.session_state:
    st.session_state.sim_amount = 500000
if "num_mules" not in st.session_state:
    st.session_state.num_mules = 10
if "velocity_limit" not in st.session_state:
    st.session_state.velocity_limit = 120
if "actual_velocity_secs" not in st.session_state:
    st.session_state.actual_velocity_secs = 0


# --- SECTION 1: SYNTHETIC DATA GENERATION ---
def generate_transaction_data(total_amount, num_secondaries, time_window_secs):
    """
    Generates a Pandas DataFrame of synthetic UPI transactions tracing the money trail:
    Victim -> Primary Mule -> N Secondary Mules (immediate splitting/layering).
    Now with unequal randomized splitting and realistic time staggering.
    """
    data = []
    base_time = datetime.now() - timedelta(hours=2) # Simulate happening recently
    
    # Victim details
    victim_name = "Aarav Sharma (Victim - Software Eng.)"
    victim_upi = "aarav.sharma@ybl"
    
    # Primary Mule details
    primary_mule_name = "Rajesh Kumar (Primary Mule - Farmer)"
    primary_mule_upi = "rajesh.farm88@paytm"
    
    # 1. Victim to Primary Mule Transaction
    victim_txn_id = f"UPI{random.randint(100000000000, 999999999999)}"
    data.append({
        "Transaction_ID": victim_txn_id,
        "Sender_Account": f"{victim_name}\n({victim_upi})",
        "Sender_Role": "Victim",
        "Receiver_Account": f"{primary_mule_name}\n({primary_mule_upi})",
        "Receiver_Role": "Primary Mule",
        "Amount_INR": total_amount,
        "Timestamp": base_time.strftime("%Y-%m-%d %H:%M:%S"),
        "Location": "Bengaluru, Karnataka (IP: 104.22.4.19)",
        "UPI_Channel": "PhonePe"
    })
    
    # 2. Primary Mule to Secondary Mules (Layering Burst)
    # Deduct a small random commission kept by the primary mule (friction/cuts)
    commission = round(random.uniform(1000.00, 3000.00), 2)
    amount_to_split = total_amount - commission
    
    # Generate random unequal weights for secondary mules
    raw_weights = [random.uniform(0.1, 1.0) for _ in range(num_secondaries)]
    total_weight = sum(raw_weights)
    normalized_weights = [w / total_weight for w in raw_weights]
    
    # Calculate specific, random, and unequal split amounts
    split_amounts = [round(w * amount_to_split, 2) for w in normalized_weights]
    
    # Adjust the last amount to make sure the sum matches exactly amount_to_split
    diff = round(amount_to_split - sum(split_amounts), 2)
    split_amounts[-1] = round(split_amounts[-1] + diff, 2)
    
    # Secondary Mule names/UPIs
    mule_names = [
        ("Amit Das", "SBI"), ("Priya Sharma", "Axis"), ("Sanjay Sen", "HDFC"),
        ("Vikram Singh", "ICICI"), ("Karan Johar", "PNB"), ("Ritu Dey", "Canara"),
        ("Anil Murthy", "BOB"), ("Sunita Rao", "IndusInd"), ("Rahul Goel", "YesBank"),
        ("Neha Gupta", "PaytmBank"), ("Deepak Nair", "Federal"), ("Arjun Mehta", "Kotak"),
        ("Manoj Prasad", "IDFC"), ("Sonia Verma", "UCO"), ("Rajiv Bajaj", "IndianBank")
    ]
    
    selected_mules = mule_names[:num_secondaries]
    
    # Generate actual dispersion velocity seconds (staggered up to the time window)
    # Ensure it's between 30 seconds and the configured limit
    actual_secs = random.randint(max(35, time_window_secs // 2), max(40, time_window_secs))
    st.session_state.actual_velocity_secs = actual_secs
    
    # Staggered offsets sorted in ascending order for realism
    offsets = sorted([random.randint(30, actual_secs) for _ in range(num_secondaries)])
    
    for i, (name, bank) in enumerate(selected_mules):
        txn_time = base_time + timedelta(seconds=offsets[i])
        
        secondary_name = f"{name} (Secondary Mule - {bank})"
        secondary_upi = f"{name.lower().replace(' ', '.')}@ok{bank.lower()}"
        
        # Anomalous locations
        locations = ["Jamtara, Jharkhand", "Mewat, Haryana", "Noida, UP", "Kolkata, WB", "Alwar, Rajasthan", "Mumbai, MH"]
        mule_loc = locations[i % len(locations)]
        
        txn_id = f"UPI{random.randint(100000000000, 999999999999)}"
        data.append({
            "Transaction_ID": txn_id,
            "Sender_Account": f"{primary_mule_name}\n({primary_mule_upi})",
            "Sender_Role": "Primary Mule",
            "Receiver_Account": f"{secondary_name}\n({secondary_upi})",
            "Receiver_Role": "Secondary Mule",
            "Amount_INR": split_amounts[i],
            "Timestamp": txn_time.strftime("%Y-%m-%d %H:%M:%S"),
            "Location": f"{mule_loc} (Device Auth)",
            "UPI_Channel": "GPay/Paytm"
        })
        
    return pd.DataFrame(data)


# --- SECTION 2: THE SPIDERWEB VISUALIZATION (NetworkX & Matplotlib) ---
def draw_spiderweb_network(df, frozen=False):
    """
    Renders the directed layering network graph.
    If frozen is True, compromised mule accounts are colored Slate Grey.
    """
    G = nx.DiGraph()
    
    # Populate the graph and collect node properties
    node_colors = {}
    node_sizes = {}
    
    # Collect all unique nodes and identify their roles
    for _, row in df.iterrows():
        sender = row["Sender_Account"]
        receiver = row["Receiver_Account"]
        
        # Add edge
        G.add_edge(sender, receiver, amount=row["Amount_INR"])
        
        # Map roles to colors & sizes
        # Sender
        if row["Sender_Role"] == "Victim":
            node_colors[sender] = "#2ECC71"  # Vibrant Green (always green to show origin)
            node_sizes[sender] = 1800
        elif row["Sender_Role"] == "Primary Mule":
            node_colors[sender] = "#7F8C8D" if frozen else "#E74C3C"  # Slate Grey if frozen, else Crimson Red
            node_sizes[sender] = 2200
            
        # Receiver
        if row["Receiver_Role"] == "Primary Mule":
            node_colors[receiver] = "#7F8C8D" if frozen else "#E74C3C"
            node_sizes[receiver] = 2200
        elif row["Receiver_Role"] == "Secondary Mule":
            node_colors[receiver] = "#95A5A6" if frozen else "#F39C12"  # Slate Grey if frozen, else Neon Orange
            node_sizes[receiver] = 1100
            
    # Set default values for any missing node configurations
    for node in G.nodes():
        if node not in node_colors:
            node_colors[node] = "#7F8C8D" if frozen else "#94A3B8"
            node_sizes[node] = 1000
            
    # Custom coordinate mapping for a beautiful starburst/layering flow
    pos = {}
    
    # Identify key nodes
    victim_node = [n for n in G.nodes() if "Victim" in n]
    primary_node = [n for n in G.nodes() if "Primary" in n]
    secondary_nodes = [n for n in G.nodes() if "Secondary" in n]
    
    # Position Victim (far left)
    if victim_node:
        pos[victim_node[0]] = np.array([-4.5, 0.0])
        
    # Position Primary Mule (center)
    if primary_node:
        pos[primary_node[0]] = np.array([0.0, 0.0])
        
    # Position Secondary Mules in a fan-out semicircle on the right
    num_secondaries = len(secondary_nodes)
    if num_secondaries > 0:
        # Fan angle spread from -75 degrees to +75 degrees (in radians)
        angles = np.linspace(-np.pi / 2.4, np.pi / 2.4, num_secondaries)
        radius = 4.0
        for i, node in enumerate(secondary_nodes):
            angle = angles[i]
            pos[node] = np.array([radius * np.cos(angle), radius * np.sin(angle)])
            
    # Create the figure with a dark background
    fig, ax = plt.subplots(figsize=(10, 6.5), facecolor='#0E1117')
    ax.set_facecolor('#0E1117')
    
    # Draw edges with curved connections (arcs) to make it look smooth and high-tech
    # If frozen, mute the edge lines as well to show locked/stopped flow
    edge_color = "#334155" if frozen else "#555C6E"
    
    nx.draw_networkx_edges(
        G, pos,
        edgelist=list(G.edges()),
        edge_color=edge_color,
        width=2.5,
        arrowstyle="-|>",
        arrowsize=20,
        connectionstyle="arc3,rad=0.1",
        ax=ax
    )
    
    # Draw nodes
    nodes_list = list(G.nodes())
    colors_list = [node_colors[n] for n in nodes_list]
    sizes_list = [node_sizes[n] for n in nodes_list]
    
    nx.draw_networkx_nodes(
        G, pos,
        nodelist=nodes_list,
        node_color=colors_list,
        node_size=sizes_list,
        alpha=0.9,
        edgecolors="#FFFFFF",
        linewidths=1.5,
        ax=ax
    )
    
    # Draw node labels
    pos_labels = {node: np.array([coords[0], coords[1] - 0.45]) for node, coords in pos.items()}
    
    # Adjust labels position to avoid overlap
    for node in secondary_nodes:
        coords = pos[node]
        pos_labels[node] = np.array([coords[0] + 0.9, coords[1]])
        
    if victim_node:
        coords = pos[victim_node[0]]
        pos_labels[victim_node[0]] = np.array([coords[0] - 0.9, coords[1]])
        
    nx.draw_networkx_labels(
        G, pos_labels,
        font_size=8,
        font_color="#8F9CAE" if frozen else "#FFFFFF", # Mute label colors when frozen
        font_weight="bold",
        font_family="sans-serif",
        ax=ax
    )
    
    # Draw edge labels (Transaction amounts)
    edge_labels = {}
    for u, v, data in G.edges(data=True):
        edge_labels[(u, v)] = f"₹{data['amount']:,.0f}"
        
    # Standard edge labels with color matching background (muted when frozen)
    label_color = "#94A3B8" if frozen else "#F87171"
    
    nx.draw_networkx_edge_labels(
        G, pos,
        edge_labels=edge_labels,
        font_color=label_color,
        font_size=8,
        font_weight="bold",
        bbox=dict(facecolor="#111827" if frozen else "#1E293B", edgecolor="#334155", boxstyle="round,pad=0.2"),
        rotate=False,
        ax=ax
    )
    
    # Remove plot borders and clean up
    ax.axis('off')
    plt.tight_layout()
    return fig


# --- SECTION 3: GRAPH-BASED ANOMALY DETECTION ENGINE ---
def detect_layering_anomalies(df):
    """
    Analyzes the transaction dataframe and maps NetworkX graph properties.
    Specifically checks if a node receives > ₹1,00,000 AND has an Out-Degree >= 5.
    Returns:
        - suspicious_primaries: List of flagged primary mule nodes
        - suspicious_secondaries: List of flagged secondary mule nodes
        - total_accounts: Count of all unique nodes analyzed
    """
    G = nx.DiGraph()
    for _, row in df.iterrows():
        G.add_edge(row["Sender_Account"], row["Receiver_Account"], amount=row["Amount_INR"])
        
    suspicious_primaries = []
    suspicious_secondaries = []
    
    # Analyze out-degrees
    out_degrees = dict(G.out_degree())
    
    for node, out_deg in out_degrees.items():
        if out_deg >= 5:
            # Check the inbound amounts to this node
            in_edges = G.in_edges(node, data=True)
            total_inbound = sum(data["amount"] for _, _, data in in_edges)
            
            # If inbound exceeds ₹1,00,000, flag it!
            if total_inbound > 100000:
                suspicious_primaries.append(node)
                # Flag all downstream receivers as secondary mules
                for successor in G.successors(node):
                    suspicious_secondaries.append(successor)
                    
    total_accounts = len(G.nodes())
    return suspicious_primaries, suspicious_secondaries, total_accounts


def calculate_dynamic_risk(num_mules, velocity, amount, is_anomalous, df):
    """
    Computes a dynamic risk score based on network metrics to simulate machine learning intelligence.
    """
    if df is not None and not df.empty:
        # Create a deterministic seed from transaction IDs to keep the score stable for the same data
        seed_str = df.iloc[0]["Transaction_ID"]
        seed = sum(ord(c) for c in seed_str)
    else:
        seed = 42
    
    # Store current random state to restore it later
    state = random.getstate()
    random.seed(seed)
    
    if is_anomalous:
        base = 92.45
        # Higher out-degree adds to risk score
        base += min(4.5, (num_mules - 5) * 0.75)
        # Faster dispersion velocity adds to risk score
        velocity_factor = max(0.0, (600 - velocity) / 600) * 2.2
        base += velocity_factor
        # Larger amount adds to risk score
        amount_factor = min(0.8, amount / 1500000 * 0.8)
        base += amount_factor
        # Tiny random variance
        base += random.uniform(-0.15, 0.15)
        
        # Restore random state
        random.setstate(state)
        return f"CRITICAL ({min(99.9, base):.2f}%)", "#EF4444"
    else:
        base = 10.2
        # Moderate additions for out degree below 5
        base += num_mules * 2.5
        # Amount addition
        base += min(6.0, amount / 100000 * 1.1)
        # Tiny random variance
        base += random.uniform(-0.4, 0.4)
        
        # Restore random state
        random.setstate(state)
        if base > 45:
            return f"MODERATE ({base:.2f}%)", "#F59E0B"
        return f"LOW ({base:.2f}%)", "#10B981"


# --- SECTION 4: APP UI & LAYOUT ---

# Top Banner & Title
col_logo, col_title = st.columns([1, 12])
with col_title:
    st.markdown('<div class="main-title">MuleHunter-X</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">The Spiderweb Fraud Catcher • Indian PSU Bank Fraud Operations MVP</div>', unsafe_allow_html=True)

# Sidebar Configuration Controls
st.sidebar.markdown("### 🛠️ Control Center")
st.sidebar.markdown("Configure the fraud layering simulation parameter guidelines below.")

sim_amount = st.sidebar.slider(
    "Fraud Amount (INR)", 
    min_value=100000, 
    max_value=1500000, 
    value=st.session_state.sim_amount, 
    step=50000,
    format="₹%d"
)

num_mules = st.sidebar.slider(
    "Secondary Mule Accounts", 
    min_value=3, 
    max_value=15, 
    value=st.session_state.num_mules, 
    step=1
)

velocity_limit = st.sidebar.slider(
    "Splitting Velocity Window (Secs)", 
    min_value=30, 
    max_value=600, 
    value=st.session_state.velocity_limit, 
    step=30
)

# Store controls in session state
st.session_state.sim_amount = sim_amount
st.session_state.num_mules = num_mules
st.session_state.velocity_limit = velocity_limit

st.sidebar.markdown("---")
# Action Button to simulate the fraud
trigger_sim = st.sidebar.button("🚨 Simulate Fraud Trigger")

if trigger_sim:
    # Set session state flags and generate new static dataset
    st.session_state.df_txns = generate_transaction_data(sim_amount, num_mules, velocity_limit)
    st.session_state.sim_triggered = True
    st.session_state.funds_frozen = False # Reset freeze on fresh simulation

# Information tabs for instructions/overview when not simulated
if not st.session_state.sim_triggered:
    st.markdown("""
    ### 🕸️ Catch Layering Fraud in Real-Time
    **UPI Layering** is the most common technique used by digital scam syndicates operating in cyber-fraud hubs like Jamtara and Mewat. 
    A victim's money is transferred into a compromised account (the Primary Mule) and is immediately scattered across a large farm of secondary bank accounts to evade detection and prevent banking institutions from freezing the funds.
    
    #### How to run the detection demo:
    1. Adjust the parameters on the left sidebar. Set **Secondary Mule Accounts to 5 or more** to satisfy the automated detection rules.
    2. Click the **"Simulate Fraud Trigger"** button in the sidebar.
    3. The application will immediately generate a synthetic transaction ledger and render the interactive **Spiderweb Graph** tracing the money flow.
    4. You can then trigger the **Circuit Breaker** to freeze funds and locks the mule farm.
    """)
    
    # Decorative card layout detailing the architecture of the tool
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            <div class="metric-card">
                <div class="metric-value" style="color: #2ECC71;">1. Placement</div>
                <div class="metric-label">Victim transfers high value via UPI under duress/coercion.</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            """
            <div class="metric-card">
                <div class="metric-value" style="color: #E74C3C;">2. Layering</div>
                <div class="metric-label">Primary Mule splits sum into small amounts instantly to 10+ accounts.</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
    with col3:
        st.markdown(
            """
            <div class="metric-card">
                <div class="metric-value" style="color: #F39C12;">3. Integration</div>
                <div class="metric-label">Funds are withdrawn via ATMs across state borders or converted to crypto.</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
else:
    # Retrieve the persistent data
    df_txns = st.session_state.df_txns
    
    # Run the Anomaly Detection Engine
    suspicious_primaries, suspicious_secondaries, total_accounts = detect_layering_anomalies(df_txns)
    
    # 1. Main Operation Stats Block
    is_anomalous = len(suspicious_primaries) > 0
    risk_level, risk_color = calculate_dynamic_risk(
        st.session_state.num_mules, 
        st.session_state.actual_velocity_secs, 
        st.session_state.sim_amount, 
        is_anomalous,
        df_txns
    )
    
    st.markdown(f"""
    <div class="metric-container">
        <div class="metric-card">
            <div class="metric-value" style="color: #F59E0B;">₹{st.session_state.sim_amount:,.2f}</div>
            <div class="metric-label">Total Fraud Volume</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{st.session_state.actual_velocity_secs} Seconds</div>
            <div class="metric-label">Dispersion Velocity</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{len(suspicious_primaries) + len(suspicious_secondaries)} Accounts</div>
            <div class="metric-label">Identified Mule Nodes</div>
        </div>
        <div class="metric-card">
            <div class="metric-value" style="color: {risk_color};">{risk_level}</div>
            <div class="metric-label">System Risk Rating</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 2. Two Column Layout for Graph vs Alerts
    col_left, col_right = st.columns([1.3, 1])
    
    with col_left:
        st.markdown("### 📍 Layering Visualization (The Spiderweb)")
        
        # Render Matplotlib Graph (check freeze state)
        fig = draw_spiderweb_network(df_txns, frozen=st.session_state.funds_frozen)
        st.pyplot(fig)
        
        # Legend information
        if st.session_state.funds_frozen:
            st.markdown("""
            *Legend (Status: **FROZEN**):* 
            🟩 **Victim Node** (Source of Funds) • 
            ⬜ **Grey Nodes** (Suspicious Mule Accounts Locked)
            """)
        else:
            st.markdown("""
            *Legend (Status: **ACTIVE RISK**):* 
            🟩 **Victim Node** (Source of Funds) • 
            🟥 **Primary Mule Account** (High Risk Accumulator) • 
            🟧 **Secondary Mule Accounts** (Layering Beneficiaries)
            """)
            
        st.markdown("---")
        # Graph Metrics Row (st.metrics as requested)
        st.markdown("#### 📊 Graph Network Analytics")
        met_col1, met_col2, met_col3 = st.columns(3)
        
        # Suspected node count
        total_suspicious = len(suspicious_primaries) + len(suspicious_secondaries)
        
        met_col1.metric(
            label="Total Accounts Analyzed", 
            value=total_accounts, 
            delta="Active Nodes" if not st.session_state.funds_frozen else "Frozen Nodes",
            delta_color="off"
        )
        met_col2.metric(
            label="Suspicious Nodes Detected", 
            value=total_suspicious,
            delta=f"{len(suspicious_primaries)} Primary | {len(suspicious_secondaries)} Secondary",
            delta_color="inverse"
        )
        met_col3.metric(
            label="Network Velocity", 
            value=f"{st.session_state.actual_velocity_secs}s", 
            delta="Immediate Burst" if st.session_state.actual_velocity_secs < 120 else "Rapid Transfer",
            delta_color="inverse"
        )
        
    with col_right:
        # Anomaly Detection Output & Action Trigger (Circuit Breaker)
        st.markdown("### ⚡ Circuit Breaker & Operations Console")
        
        if len(suspicious_primaries) > 0:
            primary_mule_acc = suspicious_primaries[0].split("\n")[0] # Extract name for clean view
            
            # Show Red Alert (st.error) as requested
            st.error(f"⚠️ **CRITICAL ALERT: Layering Pattern Detected in Node [{primary_mule_acc}].**")
            
            # Action button to trigger circuit breaker
            st.markdown("#### Lockout Protocols")
            
            if not st.session_state.funds_frozen:
                st.write("An automated rules check has identified a high-velocity money-scattering pattern characteristic of mule farm layering operations.")
                # Styled high-visibility freezing button (styled via CSS gradient overrides)
                freeze_clicked = st.button("🚨 Lock Mule Network & Freeze Funds", key="freeze_btn")
                if freeze_clicked:
                    st.session_state.funds_frozen = True
                    st.rerun()
            else:
                # Post-Action State Successful Freeze message
                total_frozen = len(suspicious_primaries) + len(suspicious_secondaries)
                st.success(f"✅ **Action Successful: {total_frozen} Accounts Frozen. ₹{st.session_state.sim_amount:,.2f} saved from cash-out.**")
                st.info("ℹ️ **Network Locked:** Beneficiary UPI handlers blocked. Funds held in escrow. Outbound API routing suspended.")
        else:
            # Inform user if parameters don't satisfy the out-degree >= 5 rule
            st.warning(f"""
**⚠️ Alert Trigger Suspended**

Current Out-Degree configured is **{st.session_state.num_mules}** (out-degree rule limit requires **>= 5**).

To trigger automated alerting and enable the Circuit Breaker, please set **Secondary Mule Accounts to 5 or more** on the sidebar controls and rerun.
""")
            
        st.markdown("### ⚠️ Rule Violations")
        if len(suspicious_primaries) > 0:
            st.markdown(f"""
            <div class="alert-box">
                <strong>🔴 Outbound Fan-Out Check (Out-Degree: {st.session_state.num_mules} >= 5)</strong><br/>
                Incoming lump sum of ₹{st.session_state.sim_amount:,.0f} scattered to {st.session_state.num_mules} targets.
            </div>
            <div class="alert-box">
                <strong>🔴 Layering Velocity Violation</strong><br/>
                All transfers executed in {st.session_state.actual_velocity_secs} seconds (under 10-minute threshold).
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("Systems Monitoring: Transaction parameters within standard individual transaction boundaries. Operational threshold limits not exceeded.")

        st.markdown("### 📋 Synthetic Transaction Ledger")
        
        # Clean dataframe presentation
        display_df = df_txns.copy()
        display_df["Sender_Account"] = display_df["Sender_Account"].str.replace("\n", " ")
        display_df["Receiver_Account"] = display_df["Receiver_Account"].str.replace("\n", " ")
        
        st.dataframe(
            display_df[["Transaction_ID", "Sender_Account", "Receiver_Account", "Amount_INR", "Timestamp", "Location"]],
            use_container_width=True,
            hide_index=True
        )
        
        # Action Center for Branch Manager
        st.markdown("### 🛠️ Evidence & Compliance Export")
        
        # Interactive PDF/Text download button
        csv = df_txns.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📄 Export Evidence Dossier (CSV)",
            data=csv,
            file_name=f"MuleHunterX_Dossier_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
