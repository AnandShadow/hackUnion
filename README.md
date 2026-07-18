# 🕸️ MuleHunter-X: The Spiderweb Fraud Catcher
### **PSU Bank Fraud Operations MVP • Developed by Team Decoders**
**MuleHunter-X** is a graph-intelligence and real-time incident response web application built to help Indian Public Sector Undertaking (PSU) banks trace, detect, and freeze complex UPI transaction layering networks.
---
## 📌 Problem Statement
Scam syndicates operating out of digital crime hubs (such as Jamtara, Mewat, and Noida) exploit the speed of India's Unified Payments Interface (UPI) to commit financial fraud. A typical laundering workflow is divided into three stages:
1. **Placement**: A victim (e.g. a software engineer) is coerced into transferring a large sum (e.g. ₹5,00,000) to a compromised account (the **Primary Mule**).
2. **Layering (The Spiderweb)**: To bypass automated threshold alerts, the Primary Mule immediately distributes the funds in a rapid burst of **random, unequal amounts** across a farm of secondary bank accounts (**Secondary Mules**) with slight latency staggerings to mimic human behavior.
3. **Integration (Cash-Out)**: The funds are quickly withdrawn via ATMs across state borders or converted to cryptocurrency before the banks can freeze the assets.
Current rule-based monitoring tools fail because they search for equal splits or immediate concurrent transfers. **MuleHunter-X** bridges this gap using graph analytics and a digital "Circuit Breaker."
---
## ⚡ Key Technical Features
### 1. Graph-Based Anomaly Detection Engine
Utilizing **NetworkX**, the application models the transaction log as a directed graph $\mathcal{G} = (\mathcal{V}, \mathcal{E})$, where nodes $\mathcal{V}$ represent bank accounts and edges $\mathcal{E}$ represent transactions. It triggers alerts using topological rules:
* **Out-Degree Check ($\ge 5$)**: Flags nodes that fan-out to 5 or more distinct beneficiaries.
* **Inbound Volume Check ($> \text{₹}1,00,000$)**: Verifies if the source node received a significant lump sum deposit.
* **Burst Velocity Check ($\le 10$ mins)**: Measures the time elapsed between the primary deposit and the final split transaction.
### 2. Machine Learning Emulated Risk Scoring
Replaces static risk percentages with an intelligent scoring heuristic. The system calculates a dynamic decimal risk rating (e.g., `CRITICAL (97.45%)` or `LOW (14.28%)`) using:
$$\text{Risk} = f(\text{Out-Degree}, \text{Dispersion Velocity}, \text{Transaction Volume})$$
It injects minor precision variance to replicate the output of a live ML classification model.
### 3. Realistic Synthetic Flow Generator
Generates realistic transaction ledgers:
* **Unequal Splits**: Distributes the stolen volume randomly (e.g., ₹82,345.50, ₹14,230.15) and leaves a random commission cut (₹1,000–₹3,000) inside the primary mule account to simulate real friction.
* **Staggered Latencies**: Outgoing transfers are sequentially delayed (between 30 seconds and 5 minutes) and chronologically sorted.
### 4. Interactive "Circuit Breaker"
When a layering network is flagged, the operations console provides a **"Lock Mule Network & Freeze Funds"** protocol. Triggering it updates the visual graph state, turning all compromised nodes **Slate Grey** to represent a core-banking API freeze and displaying total funds secured.
---
## 🛠️ Technology Stack
* **Web Interface**: [Streamlit](https://streamlit.io/) (with a customized glassmorphic dark theme)
* **Graph Modeling**: [NetworkX](https://networkx.org/)
* **Plotting & Render**: [Matplotlib](https://matplotlib.org/)
* **Data Structuring**: [Pandas](https://pandas.pydata.org/) & [NumPy](https://numpy.org/)
---
## 🚀 Installation & Local Run
### Prerequisites
Ensure you have Python 3.8+ installed.
### 1. Clone the Repository
```bash
git clone https://github.com/AnandShadow/hackUnion.git
cd hackUnion
```
### 2. Install Dependencies
```bash
pip install streamlit pandas numpy networkx matplotlib
```
### 3. Run the Streamlit Dashboard
```bash
streamlit run app.py
```
---
## 📊 How to Demo for Judges
1. **Verify Default Safety**: Set the *Secondary Mule Accounts* slider to 3 or 4. Click **Simulate Fraud Trigger**. Notice that the metrics show **`0 Accounts`** flagged and a **`LOW`** risk score. This demonstrates that normal, low-degree transfers are not flagged as false positives.
2. **Trigger Anomaly Alert**: Move the slider to **5 or more** (satisfying the out-degree rule). Click **Simulate Fraud Trigger**. The UI immediately flashes a red **CRITICAL ALERT** banner listing the primary mule UPI handle.
3. **Execute Circuit Breaker**: Analyze the metrics and the transaction ledger table, then click the red **🚨 Lock Mule Network & Freeze Funds** button. Watch the graph automatically update to a locked grey visual state and output the compliance success banner.
4. **Export Dossier**: Click **Export Evidence Dossier (CSV)** to download an evidence sheet ready for law enforcement.
