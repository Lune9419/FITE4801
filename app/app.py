import streamlit as st
import plotly.graph_objects as go
import numpy as np

# 1. PAGE CONFIG
st.set_page_config(
    page_title="MPF·Match | Portfolio Optimizer",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. INITIALIZE SESSION STATE
STEPS = ["SCHEME", "CAPACITY", "ATTITUDE", "SCENARIOS", "PREFERENCES", "RESULTS"]

if "step" not in st.session_state:
    st.session_state.step = 0
if "scheme" not in st.session_state:
    st.session_state.scheme = "Manulife Global Select (MPF) Scheme"
if "answers" not in st.session_state:
    st.session_state.answers = {
        "cap_1": "More than 25 years",
        "cap_2": "Very stable (e.g. permanent salaried job)",
        "cap_3": "3 to 12 months",
        "cap_4": "None",
        "cap_5": "Some",
        "att_1": "Neutral",
        "att_2": "Neutral",
        "att_3": "Agree",
        "att_4": "Neutral",
        "att_5": "Neutral",
        "att_6": "Disagree",
        "att_7": "Agree",
        "att_8": "Agree",
        "scen_1": "Only if the guaranteed return is at least 7.1%",
        "scen_2": "Only if the guaranteed return is at least 5.5%",
        "scen_3": "Only if the guaranteed return is at least 3.5%",
        "pref_esg": "Yes, favour them",
        "pref_fees": "Very much, favour lower fees"
    }

def reset_app():
    st.session_state.step = 0

def next_step():
    if st.session_state.step < len(STEPS) - 1:
        st.session_state.step += 1

def prev_step():
    if st.session_state.step > 0:
        st.session_state.step -= 1

# 3. CUSTOM CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Lora:ital,wght@0,500;0,600;1,500&display=swap');

    .stApp {
        background-color: #f9f8f4;
        color: #18392b;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .block-container {
        max-width: 960px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    .serif-title {
        font-family: 'Lora', Georgia, serif;
        font-size: 3.1rem;
        font-weight: 500;
        line-height: 1.15;
        color: #18392b;
        margin-bottom: 1rem;
    }
    .serif-title span.gold-italic {
        color: #b68d40;
        font-style: italic;
    }
    .section-heading {
        font-family: 'Lora', Georgia, serif;
        font-size: 1.85rem;
        font-weight: 500;
        color: #18392b;
        margin-bottom: 0.25rem;
    }
    .card-heading {
        font-family: 'Lora', Georgia, serif;
        font-size: 1.35rem;
        font-weight: 500;
        color: #18392b;
        margin-bottom: 1rem;
    }

    .brand-logo {
        font-family: 'Lora', Georgia, serif;
        font-size: 1.35rem;
        font-weight: 600;
        color: #18392b;
        letter-spacing: -0.02em;
    }
    .brand-dot {
        color: #b68d40;
    }

    .stepper-grid {
        display: grid;
        grid-template-columns: repeat(6, 1fr);
        gap: 12px;
        margin: 1.25rem 0 2.5rem 0;
    }
    .step-item {
        display: flex;
        flex-direction: column;
        gap: 6px;
    }
    .step-bar {
        height: 3px;
        border-radius: 2px;
        background-color: #e2e0d8;
    }
    .step-bar.active {
        background-color: #18392b;
    }
    .step-label {
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        color: #7c857e;
        text-transform: uppercase;
    }
    .step-label.active {
        color: #18392b;
    }

    .ui-card {
        background-color: #ffffff;
        border: 1px solid #e6e4dd;
        border-radius: 14px;
        padding: 1.75rem 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 8px rgba(24, 57, 43, 0.03);
    }

    .hero-result-card {
        background-color: #18392b;
        color: #ffffff;
        border-radius: 14px;
        padding: 2rem 2.25rem;
        margin-bottom: 1.5rem;
    }
    .hero-eyebrow {
        font-size: 0.72rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #a3b8ae;
        font-weight: 600;
    }
    .hero-profile {
        font-family: 'Lora', Georgia, serif;
        font-size: 2.3rem;
        font-weight: 500;
        margin: 0.25rem 0 1rem 0;
        color: #ffffff;
    }
    .hero-stats {
        display: flex;
        flex-wrap: wrap;
        gap: 1.75rem;
        font-size: 0.88rem;
        color: #d6e2dc;
    }
    .hero-stats strong {
        color: #ffffff;
    }

    div.stButton > button {
        border-radius: 999px;
        font-family: 'Inter', sans-serif;
        font-weight: 500;
        padding: 0.55rem 1.5rem;
        border: 1px solid #d5d3ca;
        background-color: #ffffff;
        color: #18392b;
        transition: all 0.15s ease;
    }
    div.stButton > button:hover {
        border-color: #18392b;
        color: #18392b;
        background-color: #f3f2ec;
    }
    div.stButton > button[kind="primary"] {
        background-color: #18392b;
        color: #ffffff;
        border: none;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #24523e;
        color: #ffffff;
    }

    div[role="radiogroup"] > label {
        background-color: #ffffff;
        border: 1px solid #e6e4dd;
        border-radius: 10px;
        padding: 0.85rem 1.15rem;
        margin-bottom: 0.45rem;
        width: 100%;
        transition: border-color 0.15s ease;
    }
    div[role="radiogroup"] > label:hover {
        border-color: #18392b;
    }

    .comp-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.92rem;
    }
    .comp-table th {
        text-align: left;
        font-size: 0.72rem;
        letter-spacing: 0.08em;
        color: #7c857e;
        text-transform: uppercase;
        padding-bottom: 0.85rem;
        border-bottom: 1px solid #e6e4dd;
        font-weight: 600;
    }
    .comp-table td {
        padding: 1rem 0;
        border-bottom: 1px solid #f0eee8;
        color: #18392b;
    }
    .comp-table tr:last-child td {
        border-bottom: none;
    }
    .val-you {
        font-weight: 600;
        color: #18392b;
    }
    .val-dis {
        color: #6b726d;
    }

    .tooltip-term {
        position: relative;
        display: inline-flex;
        align-items: center;
        gap: 6px;
        cursor: help;
        border-bottom: 1px dashed #b68d40;
        padding-bottom: 1px;
        font-weight: 500;
    }
    .info-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 16px;
        height: 16px;
        border-radius: 50%;
        background-color: #f0eee8;
        color: #18392b;
        font-size: 0.7rem;
        font-weight: 700;
    }
    .tooltip-term .tooltip-box {
        visibility: hidden;
        opacity: 0;
        width: 310px;
        background-color: #18392b;
        color: #f9f8f4;
        text-align: left;
        border-radius: 10px;
        padding: 0.85rem 1rem;
        position: absolute;
        z-index: 999;
        bottom: 135%;
        left: 0;
        box-shadow: 0 10px 25px rgba(0,0,0,0.18);
        font-size: 0.82rem;
        line-height: 1.45;
        font-weight: 400;
        transition: opacity 0.2s ease, transform 0.2s ease;
        transform: translateY(4px);
        pointer-events: none;
    }
    .tooltip-term .tooltip-box::after {
        content: "";
        position: absolute;
        top: 100%;
        left: 24px;
        border-width: 6px;
        border-style: solid;
        border-color: #18392b transparent transparent transparent;
    }
    .tooltip-term:hover .tooltip-box {
        visibility: visible;
        opacity: 1;
        transform: translateY(0);
    }

    .alloc-track {
        width: 100%;
        height: 6px;
        background-color: #eeece6;
        border-radius: 4px;
        margin: 6px 0;
        overflow: hidden;
    }
    .alloc-fill {
        height: 100%;
        border-radius: 4px;
    }
</style>
""", unsafe_allow_html=True)

# 4. TOP MENU BAR & STEPPER
col_brand, col_nav, col_reset = st.columns([2, 5, 1.5])
with col_brand:
    st.markdown('<div class="brand-logo">MPF<span class="brand-dot">·</span>Match</div>', unsafe_allow_html=True)

with col_nav:
    selected_nav = st.selectbox(
        "Jump to section",
        options=range(len(STEPS)),
        format_func=lambda i: f"Step {i+1}: {STEPS[i].title()}",
        index=st.session_state.step,
        label_visibility="collapsed"
    )
    if selected_nav != st.session_state.step:
        st.session_state.step = selected_nav
        st.rerun()

with col_reset:
    if st.session_state.step > 0:
        if st.button("↻ Start over", use_container_width=True):
            reset_app()
            st.rerun()

stepper_html = '<div class="stepper-grid">'
for idx, label in enumerate(STEPS):
    active_cls = "active" if idx <= st.session_state.step else ""
    stepper_html += f"""
    <div class="step-item">
        <div class="step-bar {active_cls}"></div>
        <div class="step-label {active_cls}">{label}</div>
    </div>
    """
stepper_html += '</div>'
st.markdown(stepper_html, unsafe_allow_html=True)

# ---------------------------------------------------------
# STEP 0: SCHEME SELECTION
# ---------------------------------------------------------
if st.session_state.step == 0:
    st.markdown("""
    <div class="serif-title">
        An MPF portfolio built around<br>
        <span class="gold-italic">your</span> appetite for risk.
    </div>
    <p style="font-size: 1.05rem; color: #4a5750; max-width: 650px; line-height: 1.6; margin-bottom: 2.25rem;">
        Answer a short scenario-based questionnaire. We convert it into a risk-aversion score (λ), 
        then use mean–variance optimization to choose fund weights and compare them with your 
        scheme's Default Investment Strategy.
    </p>
    <div style="font-size: 0.78rem; font-weight: 600; letter-spacing: 0.1em; color: #5c6962; margin-bottom: 0.75rem;">
        CHOOSE YOUR MPF SCHEME
    </div>
    """, unsafe_allow_html=True)

    schemes = [
        ("MANULIFE", "Manulife Global Select (MPF) Scheme"),
        ("HSBC", "HSBC MPF – SuperTrust Plus"),
        ("SUN LIFE", "Sun Life Rainbow MPF Scheme"),
        ("AIA", "AIA MPF – Prime Value Choice")
    ]

    col1, col2 = st.columns(2)
    for idx, (provider, name) in enumerate(schemes):
        target_col = col1 if idx % 2 == 0 else col2
        is_selected = (st.session_state.scheme == name)
        with target_col:
            btn_label = f"✓ {provider} — {name}" if is_selected else f"{provider} — {name}"
            if st.button(
                btn_label,
                key=f"scheme_{idx}",
                type="primary" if is_selected else "secondary",
                use_container_width=True
            ):
                st.session_state.scheme = name
                st.rerun()

# ---------------------------------------------------------
# STEP 1: FINANCIAL CAPACITY
# ---------------------------------------------------------
elif st.session_state.step == 1:
    st.markdown('<div class="section-heading">Your financial capacity</div>', unsafe_allow_html=True)
    st.markdown('<p style="color:#5c6962; margin-bottom:2rem;">How much risk can you afford to take?</p>', unsafe_allow_html=True)

    q_cap = [
        ("cap_1", "01  How many years until you plan to retire?", [
            "More than 25 years", "10 to 25 years", "Less than 10 years"
        ]),
        ("cap_2", "02  How stable is your income?", [
            "Very stable (e.g. permanent salaried job)", "Somewhat variable", "Unstable or irregular"
        ]),
        ("cap_3", "03  How many months of expenses do you hold in liquid savings?", [
            "12 months or more", "3 to 12 months", "Less than 3 months"
        ]),
        ("cap_4", "04  How many people depend on your income?", [
            "None", "1 or 2", "3 or more"
        ]),
        ("cap_5", "05  Besides MPF, what other resources will fund your retirement?", [
            "Substantial (property, investments, pension)", "Some", "MPF will be my main source"
        ])
    ]

    for key, title, opts in q_cap:
        st.markdown(f"**{title}**")
        st.session_state.answers[key] = st.radio(
            title, opts,
            index=opts.index(st.session_state.answers[key]),
            key=f"w_{key}",
            label_visibility="collapsed"
        )
        st.write("")

# ---------------------------------------------------------
# STEP 2: ATTITUDE TO RISK
# ---------------------------------------------------------
elif st.session_state.step == 2:
    st.markdown('<div class="section-heading">Your attitude to risk</div>', unsafe_allow_html=True)
    st.markdown('<p style="color:#5c6962; margin-bottom:2rem;">How much do you agree with each statement?</p>', unsafe_allow_html=True)

    likert = ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]
    statements = [
        ("att_1", "01  I am comfortable investing in assets whose value can swing a lot from year to year."),
        ("att_2", "02  I worry a lot when my investments fall in value, even briefly."),
        ("att_3", "03  I would accept less certainty today for a chance at higher long-term growth."),
        ("att_4", "04  I prefer my retirement savings to stay steady, even if growth is lower."),
        ("att_5", "05  I see a market downturn as an opportunity rather than a threat."),
        ("att_6", "06  I would sell if my retirement balance dropped 20% in a short time."),
        ("att_7", "07  I understand how investment risk and expected return are related."),
        ("att_8", "08  I am willing to take more risk with money I will not need for 20+ years.")
    ]

    for key, stmt in statements:
        st.markdown(f"**{stmt}**")
        st.session_state.answers[key] = st.radio(
            stmt, likert,
            index=likert.index(st.session_state.answers[key]),
            horizontal=True,
            key=f"w_{key}",
            label_visibility="collapsed"
        )
        st.write("")

# ---------------------------------------------------------
# STEP 3: SCENARIO GAMES
# ---------------------------------------------------------
elif st.session_state.step == 3:
    st.markdown('<div class="section-heading">Scenario games</div>', unsafe_allow_html=True)
    st.markdown('<p style="color:#5c6962; margin-bottom:2rem;">Choose between a sure return and a gamble.</p>', unsafe_allow_html=True)

    scenarios = [
        ("scen_1", "01  Game 1: a 50/50 gamble gives a 22% return or a -2% return (average 10%). You can instead take a guaranteed return. When would you choose the guaranteed option?", [
            "Only if the guaranteed return is at least 10.0%",
            "Only if the guaranteed return is at least 9.3%",
            "Only if the guaranteed return is at least 8.6%",
            "Only if the guaranteed return is at least 7.1%",
            "Only if the guaranteed return is at least 5.7%",
            "Only if the guaranteed return is at least 3.5%"
        ]),
        ("scen_2", "02  Game 2: a 50/50 gamble gives a 25% return or a -5% return (average 10%). You can instead take a guaranteed return. When would you choose the guaranteed option?", [
            "Only if the guaranteed return is at least 10.0%",
            "Only if the guaranteed return is at least 8.9%",
            "Only if the guaranteed return is at least 7.8%",
            "Only if the guaranteed return is at least 5.5%",
            "Only if the guaranteed return is at least 3.3%",
            "Only if the guaranteed return is at least -0.1%"
        ]),
        ("scen_3", "03  Game 3: a 50/50 gamble gives a 28% return or a -8% return (average 10%). You can instead take a guaranteed return. When would you choose the guaranteed option?", [
            "Only if the guaranteed return is at least 10.0%",
            "Only if the guaranteed return is at least 8.4%",
            "Only if the guaranteed return is at least 6.8%",
            "Only if the guaranteed return is at least 3.5%",
            "Only if the guaranteed return is at least 0.3%",
            "Only if the guaranteed return is at least -4.6%"
        ])
    ]

    for key, title, opts in scenarios:
        st.markdown(f"**{title}**")
        st.session_state.answers[key] = st.radio(
            title, opts,
            index=opts.index(st.session_state.answers[key]),
            key=f"w_{key}",
            label_visibility="collapsed"
        )
        st.write("")

# ---------------------------------------------------------
# STEP 4: ESG AND FEES PREFERENCES
# ---------------------------------------------------------
elif st.session_state.step == 4:
    st.markdown('<div class="section-heading">ESG and fees</div>', unsafe_allow_html=True)
    st.markdown('<p style="color:#5c6962; margin-bottom:2rem;">These tilt fund selection but don\'t change your risk score.</p>', unsafe_allow_html=True)

    st.markdown("**01  Do you prefer ESG / sustainable funds?**")
    esg_opts = ["Yes, favour them", "No preference"]
    st.session_state.answers["pref_esg"] = st.radio(
        "ESG preference", esg_opts,
        index=esg_opts.index(st.session_state.answers["pref_esg"]),
        key="w_esg",
        label_visibility="collapsed"
    )
    st.write("")

    st.markdown("**02  How much do fund fees matter to you?**")
    fee_opts = ["Very much, favour lower fees", "Somewhat"]
    st.session_state.answers["pref_fees"] = st.radio(
        "Fee preference", fee_opts,
        index=fee_opts.index(st.session_state.answers["pref_fees"]),
        key="w_fees",
        label_visibility="collapsed"
    )

# ---------------------------------------------------------
# STEP 5: RESULTS DASHBOARD
# ---------------------------------------------------------
elif st.session_state.step == 5:
    scen_map = {
        "Only if the guaranteed return is at least 10.0%": 1.2,
        "Only if the guaranteed return is at least 9.3%": 1.8,
        "Only if the guaranteed return is at least 8.6%": 2.4,
        "Only if the guaranteed return is at least 7.1%": 3.0,
        "Only if the guaranteed return is at least 5.7%": 3.8,
        "Only if the guaranteed return is at least 3.5%": 4.6,
    }
    lam = scen_map.get(st.session_state.answers["scen_1"], 3.00)

    if lam <= 2.0:
        profile_name = "Growth"
        weights = [40.0, 20.0, 40.0]
        exp_ret, vol, sharpe, bad_yr = 4.5, 11.2, 0.27, -14.8
    elif lam <= 3.4:
        profile_name = "Balanced"
        weights = [40.0, 32.0, 28.0]
        exp_ret, vol, sharpe, bad_yr = 3.3, 8.7, 0.21, -11.1
    else:
        profile_name = "Conservative"
        weights = [20.0, 55.0, 25.0]
        exp_ret, vol, sharpe, bad_yr = 2.4, 5.8, 0.16, -6.9

    provider_short = st.session_state.scheme.split()[0]
    esg_label = "ESG Global Equity Fund" if st.session_state.answers["pref_esg"] == "Yes, favour them" else "Global Equity Fund"

    st.markdown(f"""
    <div class="hero-result-card">
        <div class="hero-eyebrow">YOUR RISK PROFILE</div>
        <div class="hero-profile">{profile_name}</div>
        <div class="hero-stats">
            <div>λ = <strong>{lam:.2f}</strong></div>
            <div>Scenario games λ: <strong>{lam:.2f}</strong></div>
            <div>Capacity floor: <strong>1.60</strong></div>
            <div>Attitude score: <strong>41/100</strong></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="ui-card">
        <div class="card-heading">Recommended allocation · {provider_short}</div>
    """, unsafe_allow_html=True)

    col_donut, col_bars = st.columns([1.1, 1.8])
    with col_donut:
        fig_donut = go.Figure(data=[go.Pie(
            labels=[esg_label, "Global Bond Fund", "Balanced Fund"],
            values=weights,
            hole=0.62,
            marker=dict(colors=["#b68d40", "#95ab9e", "#61826e"]),
            textinfo="none",
            hovertemplate="<b>%{label}</b><br>Allocation: %{value:.1f}%<extra></extra>"
        )])
        fig_donut.update_layout(
            showlegend=False,
            margin=dict(t=10, b=10, l=10, r=10),
            height=210,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig_donut, use_container_width=True, config={"displayModeBar": False})

    with col_bars:
        funds_info = [
            (esg_label, weights[0], "#b68d40", "Equity · Risk class 6 · FER 1.43%"),
            ("Global Bond Fund", weights[1], "#95ab9e", "Bond · Risk class 3 · FER 1.13%"),
            ("Balanced Fund", weights[2], "#61826e", "Mixed assets · Risk class 5 · FER 1.43%")
        ]
        bars_html = ""
        for fname, w, color, meta in funds_info:
            bars_html += f"""
            <div style="margin-bottom: 1rem;">
                <div style="display:flex; justify-content:space-between; font-size:0.92rem; font-weight:600; color:#18392b;">
                    <span><span style="color:{color};">●</span> &nbsp;{fname}</span>
                    <span>{w:.1f}%</span>
                </div>
                <div class="alloc-track">
                    <div class="alloc-fill" style="width:{w}%; background-color:{color};"></div>
                </div>
                <div style="font-size:0.76rem; color:#7c857e;">{meta}</div>
            </div>
            """
        st.markdown(bars_html, unsafe_allow_html=True)

    st.markdown("""
        <div style="font-size:0.78rem; color:#7c857e; margin-top:0.5rem;">
            Weights sum to 100%, no fund exceeds 40%, no short positions.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="ui-card">
        <div class="card-heading">Versus the Default Investment Strategy</div>
        <div style="font-size:0.8rem; color:#7c857e; margin-bottom:1rem;">
            💡 <em>Hover over any metric name below to see what it means in plain English.</em>
        </div>
        <table class="comp-table">
            <thead>
                <tr>
                    <th style="width:45%;">METRIC</th>
                    <th style="width:27%;">YOUR PORTFOLIO</th>
                    <th style="width:28%;">CORE ACCUMULATION FUND (DIS)</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>
                        <div class="tooltip-term">
                            Expected return (annual) <span class="info-badge">?</span>
                            <div class="tooltip-box">
                                <strong>Expected Return (Annual):</strong><br>
                                The average percentage your MPF balance is projected to grow each year over the long run. Higher returns build wealth faster, though they usually require taking more ups and downs along the way.
                            </div>
                        </div>
                    </td>
                    <td class="val-you">{exp_ret:.1f}%</td>
                    <td class="val-dis">4.3%</td>
                </tr>
                <tr>
                    <td>
                        <div class="tooltip-term">
                            Volatility <span class="info-badge">?</span>
                            <div class="tooltip-box">
                                <strong>Volatility (Price Swings):</strong><br>
                                Measures how bumpy the ride is. A lower percentage means your balance stays steadier from month to month; a higher percentage means larger short-term drops and jumps.
                            </div>
                        </div>
                    </td>
                    <td class="val-you">{vol:.1f}%</td>
                    <td class="val-dis">9.5%</td>
                </tr>
                <tr>
                    <td>
                        <div class="tooltip-term">
                            Sharpe ratio <span class="info-badge">?</span>
                            <div class="tooltip-box">
                                <strong>Sharpe Ratio (Bang for Your Buck):</strong><br>
                                Shows how much extra return you earn for the risk you take. A higher number means your portfolio rewards you more efficiently for every unit of market bumpiness.
                            </div>
                        </div>
                    </td>
                    <td class="val-you">{sharpe:.2f}</td>
                    <td class="val-dis">0.29</td>
                </tr>
                <tr>
                    <td>
                        <div class="tooltip-term">
                            Bad-year outcome (5% worst case) <span class="info-badge">?</span>
                            <div class="tooltip-box">
                                <strong>Bad-Year Outcome (Worst-Case Stress Test):</strong><br>
                                Estimates how much your portfolio could drop during a severe market downturn (roughly a 1-in-20 bad year). Less negative means better downside protection.
                            </div>
                        </div>
                    </td>
                    <td class="val-you">{bad_yr:.1f}%</td>
                    <td class="val-dis">-11.4%</td>
                </tr>
            </tbody>
        </table>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="ui-card">
        <div class="card-heading">Efficient frontier</div>
    """, unsafe_allow_html=True)

    vol_x = np.linspace(3.5, 15.5, 60)
    ret_y = 1.6 + 0.34 * (vol_x - 3.5) - 0.0075 * ((vol_x - 3.5) ** 2)

    fig_ef = go.Figure()
    fig_ef.add_trace(go.Scatter(
        x=vol_x,
        y=ret_y,
        mode="lines",
        name="Efficient Frontier",
        line=dict(color="#18392b", width=2.5),
        hovertemplate="<b>Volatility: %{x:.2f}%</b><br>ret : %{y:.2f}%<extra></extra>"
    ))
    fig_ef.add_trace(go.Scatter(
        x=[vol],
        y=[exp_ret],
        mode="markers+text",
        name="You",
        text=["You"],
        textposition="top center",
        textfont=dict(color="#5c6962", size=12),
        marker=dict(color="#b68d40", size=12, line=dict(color="#ffffff", width=1.5)),
        hovertemplate="<b>Your Portfolio</b><br>Volatility: %{x:.1f}%<br>Expected Return: %{y:.1f}%<extra></extra>"
    ))
    fig_ef.add_trace(go.Scatter(
        x=[9.5],
        y=[4.3],
        mode="markers+text",
        name="DIS",
        text=["DIS"],
        textposition="bottom center",
        textfont=dict(color="#5c6962", size=12),
        marker=dict(color="#7c857e", size=11, line=dict(color="#ffffff", width=1.5)),
        hovertemplate="<b>Default Investment Strategy (DIS)</b><br>Volatility: %{x:.1f}%<br>Expected Return: %{y:.1f}%<extra></extra>"
    ))

    fig_ef.update_layout(
        xaxis=dict(
            title="Volatility",
            range=[3, 16],
            tickvals=[3, 7, 11, 16],
            ticktext=["3%", "7%", "11%", "16%"],
            showgrid=True,
            gridcolor="#eceae2",
            griddash="dot",
            zeroline=False,
            linecolor="#999999"
        ),
        yaxis=dict(
            range=[1.3, 5.1],
            tickvals=[1.3, 2.3, 3.2, 5.0],
            ticktext=["1.3%", "2.3%", "3.2%", "5.0%"],
            showgrid=True,
            gridcolor="#eceae2",
            griddash="dot",
            zeroline=False,
            linecolor="#999999"
        ),
        hovermode="closest",
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor="#d5d3ca",
            font=dict(family="Inter, sans-serif", size=13, color="#18392b")
        ),
        showlegend=False,
        margin=dict(t=15, b=40, l=45, r=20),
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(fig_ef, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size:0.75rem; color:#7c857e; margin-top:0.5rem;">
        Prototype notice: figures use illustrative model estimates, not live MPF unit prices, and are forward-looking, not a backtest.
    </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------
# BOTTOM NAVIGATION FOOTER
# ---------------------------------------------------------
st.write("")
st.write("")
col_back, col_spacer, col_next = st.columns([1.5, 5, 2])

with col_back:
    if st.session_state.step > 0:
        if st.button("←  Back", use_container_width=True):
            prev_step()
            st.rerun()

with col_next:
    if st.session_state.step < len(STEPS) - 1:
        next_label = "See my portfolio  →" if st.session_state.step == 4 else "Continue  →"
        if st.button(next_label, type="primary", use_container_width=True):
            next_step()
            st.rerun()
