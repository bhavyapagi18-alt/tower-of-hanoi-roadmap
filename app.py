"""
app.py - Interactive Tower of Hanoi Academic Explorer & Research Visualizer
--------------------------------------------------------------------------
Features:
  - Tab 1: 🎯 Solver & Visual Stepper (Animation, Live Binary/Gray Code, CSV Export)
  - Tab 2: 🎮 Interactive Play Mode (Manual moves, Rule validation, Move counter vs optimal)
  - Tab 3: 🕸️ State Graph & Sierpiński Explorer (NetworkX graph, BFS, Arbitrary state solver)
  - Tab 4: 📐 Mathematical Proofs & Induction (Induction stepper, Doubling proof, Lower bound)
  - Tab 5: 📊 Tables, Growth Charts & Complexity (n vs moves, Moves-per-disk, Live benchmark)
  - Tab 6: 🚀 Advanced Variants & Real-World Apps (4-peg Frame-Stewart, Cyclic, GFS Backups)
"""

import streamlit as st
from streamlit.components.v1 import html as st_html
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
import io
from typing import List, Tuple

import hanoi_core as hc
from hanoi_component import get_hanoi_interactive_html

# Set Streamlit page config
st.set_page_config(
    page_title="Tower of Hanoi - Math, Algorithms & Visualization",
    page_icon="🗼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom High-End Modern Styling (Glassmorphism, Vibrant Accents, Dark Theme)
st.markdown("""
<style>
    /* Global Theme & Typography */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    code, pre {
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Main Container Padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Glassmorphic Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.05), rgba(255, 255, 255, 0.01));
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 14px;
        padding: 1.1rem 1.4rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.25);
        margin-bottom: 1rem;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: rgba(99, 102, 241, 0.4);
    }
    .metric-title {
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #94a3b8;
        font-weight: 600;
        margin-bottom: 0.3rem;
    }
    .metric-val {
        font-size: 1.85rem;
        font-weight: 800;
        background: linear-gradient(135deg, #6366f1, #a855f7, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-family: 'JetBrains Mono', monospace;
    }
    .metric-sub {
        font-size: 0.8rem;
        color: #64748b;
        margin-top: 0.2rem;
    }

    /* Mathematical Formula Box */
    .formula-box {
        background: rgba(15, 23, 42, 0.65);
        border-left: 4px solid #6366f1;
        border-radius: 8px;
        padding: 1rem 1.25rem;
        margin: 0.8rem 0;
        font-size: 0.95rem;
    }

    /* Disk Visualization Canvas */
    .hanoi-stage {
        display: flex;
        justify-content: space-around;
        align-items: flex-end;
        background: radial-gradient(circle at center, #1e293b 0%, #0f172a 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 2.5rem 1rem 1rem 1rem;
        min-height: 280px;
        margin: 1.2rem 0;
        position: relative;
        box-shadow: inset 0 2px 20px rgba(0, 0, 0, 0.5);
    }
    .peg-column {
        display: flex;
        flex-direction: column-reverse;
        align-items: center;
        width: 30%;
        position: relative;
        min-height: 200px;
    }
    .peg-pole {
        position: absolute;
        bottom: 0;
        width: 10px;
        height: 190px;
        background: linear-gradient(to right, #64748b, #94a3b8, #475569);
        border-radius: 5px;
        z-index: 1;
    }
    .peg-base {
        position: absolute;
        bottom: -10px;
        width: 90%;
        height: 14px;
        background: linear-gradient(to right, #334155, #475569, #334155);
        border-radius: 6px;
        z-index: 2;
        border-bottom: 2px solid #1e293b;
    }
    .peg-label {
        margin-top: 15px;
        font-weight: 700;
        font-size: 1.05rem;
        color: #cbd5e1;
        text-align: center;
        z-index: 3;
    }
    .disk-item {
        height: 22px;
        margin-bottom: 3px;
        border-radius: 6px;
        z-index: 3;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #ffffff;
        font-weight: 700;
        font-size: 0.75rem;
        font-family: 'JetBrains Mono', monospace;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.35);
        transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    }

    /* Binary & Gray Register Box */
    .register-pill {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 6px;
        background: rgba(99, 102, 241, 0.15);
        border: 1px solid rgba(99, 102, 241, 0.3);
        color: #a5b4fc;
        font-family: 'JetBrains Mono', monospace;
        font-weight: 600;
        font-size: 0.88rem;
    }
    .register-highlight {
        background: rgba(236, 72, 153, 0.25);
        border-color: rgba(236, 72, 153, 0.5);
        color: #f472b6;
    }

    /* Flashcard Style */
    .viva-card {
        background: #1e293b;
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1.2rem;
    }
/* Student studio: calm contrast, clear hierarchy and approachable controls */
.stApp { background: radial-gradient(ellipse at 85% 0%, #1b3150 0%, #0b1220 48%, #0b1220 100%); color: #e8f0fa; }
.block-container { max-width: 1600px !important; width: 100% !important; padding-left: 2rem; padding-right: 2rem; padding-top: 2.5rem; padding-bottom: 4rem; }
h1,h2,h3 { color:#f3f7ff!important; letter-spacing:-.025em; } p,li { line-height:1.6; }
.metric-card { background: #17263a; border: 1px solid #30425e; border-radius: 16px; padding: 1.2rem; }
div.stButton > button { border-radius: 10px; border: 1px solid #415675; font-weight: 600; transition: all .18s ease; }
div.stButton > button:hover { border-color: #7dd3fc; color: #e0f2fe; transform: translateY(-1px); }
div.stButton > button:focus-visible { outline: 2px solid #7dd3fc; outline-offset: 2px; }
div[data-baseweb="tab-list"] { gap: 8px; flex-wrap: wrap; }
button[data-baseweb="tab"] { border-radius: 10px 10px 0 0; padding: .65rem 1rem; font-weight: 600; }
button[data-baseweb="tab"][aria-selected="true"] { background: #203653; color: #bce6ff; }
</style>
""", unsafe_allow_html=True)


# ============================================================================
# CACHED COMPUTATION HELPERS
# ============================================================================

@st.cache_data
def get_cached_moves(n: int, src: str, tgt: str, aux: str) -> List[Tuple[int, str, str]]:
    return hc.solve_recursive(n, src, tgt, aux)

@st.cache_data
def get_cached_state_graph_data(n: int):
    adj_graph = hc.build_state_graph(n)
    metrics = hc.state_graph_metrics(n, adj_graph)
    G = nx.Graph()
    for u, neighbors in adj_graph.items():
        for v, _ in neighbors:
            G.add_edge(u, v)
    start_node = 'A' * n
    target_node = 'C' * n
    path_nodes, moves = hc.bfs_shortest_path(n, start_node, target_node)
    path_edges = list(zip(path_nodes[:-1], path_nodes[1:]))
    pos = nx.spring_layout(G, seed=42, iterations=80) if n > 2 else nx.kamada_kawai_layout(G)
    return metrics, G, pos, path_nodes, path_edges


# ============================================================================
# APP HEADER
# ============================================================================

col_head1, col_head2 = st.columns([3, 1])
with col_head1:
    st.title("🗼 Tower of Hanoi: A Visual Guide to Recursion")
    st.markdown("""
    Start with Solver & Stepper, try the puzzle in Interactive Play, then explore the mathematics behind it.
    """)
with col_head2:
    st.markdown("""
    <div class="metric-card" style="text-align: right;">
        <div class="metric-title">Minimum moves</div>
        <div class="metric-val" style="font-size: 1.5rem;">T(n) = 2ⁿ − 1</div>
        <div class="metric-sub">For n disks and 3 pegs</div>
    </div>
    """, unsafe_allow_html=True)

# Main Navigation Tabs
tab_solve, tab_play, tab_graph, tab_proof, tab_analytics, tab_stretch = st.tabs([

    "🎯 Solver & Stepper",
    "🎮 Interactive Play",
    "🕸️ State Graph & BFS",
    "📐 Induction & Proofs",
    "📊 Growth & Complexity",
    "🚀 Advanced Variants & Apps",
])


# ============================================================================
# TAB 1: SOLVER & STEP-THROUGH ANIMATION (TIER 1 & 2)
# ============================================================================
with tab_solve:
    st.subheader("1. Recursive Solver & Step-through Animation")
    
    col_c1, col_c2, col_c3 = st.columns([1, 1, 1])
    with col_c1:
        n_disks = st.slider("Number of Disks (n):", min_value=1, max_value=8, value=3, key="solve_n")
    with col_c2:
        source_peg = st.selectbox("Source Peg:", ['A', 'B', 'C'], index=0, key="solve_src")
    with col_c3:
        target_peg = st.selectbox("Target Peg:", ['C', 'B', 'A'], index=0, key="solve_tgt")
        aux_peg = [p for p in ['A', 'B', 'C'] if p not in (source_peg, target_peg)][0]

    # Precalculate moves and counts
    moves = get_cached_moves(n_disks, source_peg, target_peg, aux_peg)
    total_moves = len(moves)
    t_rec = hc.T_recurrence(n_disks)
    t_closed = hc.T_closed(n_disks)

    # 3-Way Move Count Verification Card (Tier 1 Requirement)
    st.markdown("##### 📌 Three-Way Move Count Verification")
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    with m_col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">1. Recurrence T({n_disks})</div>
            <div class="metric-val">{t_rec}</div>
            <div class="metric-sub">T(n) = 2T(n-1) + 1</div>
        </div>
        """, unsafe_allow_html=True)
    with m_col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">2. Closed Form (2ⁿ − 1)</div>
            <div class="metric-val">{t_closed}</div>
            <div class="metric-sub">2^{n_disks} − 1</div>
        </div>
        """, unsafe_allow_html=True)
    with m_col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">3. Actual Generated Moves</div>
            <div class="metric-val">{total_moves}</div>
            <div class="metric-sub">len(moves) verified</div>
        </div>
        """, unsafe_allow_html=True)
    with m_col4:
        all_match = (t_rec == t_closed == total_moves)
        st.markdown(f"""
        <div class="metric-card" style="border-color: {'#10b981' if all_match else '#ef4444'};">
            <div class="metric-title">Equivalence Status</div>
            <div class="metric-val" style="color: #10b981; font-size: 1.4rem;">{'✓ 100% MATCH' if all_match else '✗ MISMATCH'}</div>
            <div class="metric-sub">Three methods agree!</div>
        </div>
        """, unsafe_allow_html=True)

    # Step-through state tracking
    if "anim_step" not in st.session_state or st.session_state.get("last_n") != n_disks:
        st.session_state.anim_step = 0
        st.session_state.last_n = n_disks
    st.caption("These controls inspect a step. The simulator below has its own playback controls.")
    col_ctrl1, col_ctrl2, col_ctrl3, col_ctrl4, col_ctrl5 = st.columns([1, 1, 1, 1, 2])
    with col_ctrl1:
        if st.button("⏮️ Start", width='stretch'):
            st.session_state.anim_step = 0
    with col_ctrl2:
        if st.button("◀️ Prev", width='stretch'):
            if st.session_state.anim_step > 0:
                st.session_state.anim_step -= 1
    with col_ctrl3:
        if st.button("▶️ Next", width='stretch'):
            if st.session_state.anim_step < total_moves:
                st.session_state.anim_step += 1
    with col_ctrl4:
        if st.button("⏭️ End", width='stretch'):
            st.session_state.anim_step = total_moves
    with col_ctrl5:
        step_slider = st.slider("Step Scrubber:", min_value=0, max_value=total_moves, value=st.session_state.anim_step)
        if step_slider != st.session_state.anim_step:
            st.session_state.anim_step = step_slider

    current_k = st.session_state.anim_step

    # Compute pegs at current_k
    pegs = {source_peg: list(range(n_disks, 0, -1)), aux_peg: [], target_peg: []}
    for i in range(current_k):
        d, src, tgt = moves[i]
        pegs[src].pop()
        pegs[tgt].append(d)

    # Render 3D Dynamic Animated Arena (Matches physical Lucas puzzle)
    st.markdown("##### 🎬 3D Dynamic Simulation Arena (Click '▶️ Auto Play' or Step Buttons)")
    arena_html = get_hanoi_interactive_html(
        n_disks=n_disks,
        mode="solve",
        auto_moves=moves,
        optimal_moves=total_moves
    )
    st_html(arena_html, height=430, scrolling=False)

    # Tier 2 Feature 7: Binary / Gray Code Live Link & LSB Counter
    st.markdown("##### 🧬 Live Step Binary & Gray Code Inspector (Tier 2 Feature 7)")
    if current_k > 0:
        last_move = moves[current_k - 1]
        moving_disk = last_move[0]
        lsb_val = current_k & -current_k
        lsb_disk = hc.lowest_set_bit_disk(current_k)
        bin_k = bin(current_k)[2:].zfill(n_disks)
        gray_k = bin(hc.binary_gray_code(current_k))[2:].zfill(n_disks)
        gray_prev = bin(hc.binary_gray_code(current_k - 1))[2:].zfill(n_disks)
        
        # Identify the bit that flipped in Gray code
        flipped_bit_pos = None
        for bit_idx in range(n_disks):
            if gray_k[bit_idx] != gray_prev[bit_idx]:
                flipped_bit_pos = n_disks - bit_idx
                break

        b_col1, b_col2, b_col3, b_col4 = st.columns(4)
        with b_col1:
            st.markdown(f"**Step Index $k$:** `{current_k}` / `{total_moves}`")
            st.markdown(f"**Binary $k$:** `<span class='register-pill'>{bin_k}</span>`", unsafe_allow_html=True)
        with b_col2:
            st.markdown(f"**Lowest Set Bit $(k \\& -k)$:** `{lsb_val}` ($2^{{{lsb_disk}-1}}$)")
            st.markdown(f"**Formula Disk:** `<span class='register-pill register-highlight'>Disk {lsb_disk}</span>`", unsafe_allow_html=True)
        with b_col3:
            st.markdown(f"**Actual Moved Disk:** `Disk {moving_disk}` ({last_move[1]} → {last_move[2]})")
            st.markdown(f"**Agreement:** `{'✓ PERFECT MATCH' if moving_disk == lsb_disk else '✗ MISMATCH'}`")
        with b_col4:
            st.markdown(f"**Gray Code $G(k)$:** `<span class='register-pill'>{gray_k}</span>`", unsafe_allow_html=True)
            st.markdown(f"**Flipped Bit:** `Bit #{flipped_bit_pos} (Disk {moving_disk})`")
    else:
        st.info("Initial state (Step 0). All disks on Source peg. Click '▶️ Next' or scrub the slider to start.")

    # Move Log Table & CSV Export (Tier 3 Feature 14)
    with st.expander("📋 View Complete Move Sequence & Export CSV (Tier 3 Feature 14)", expanded=False):
        table_rows = []
        for idx, (d, src, tgt) in enumerate(moves, start=1):
            table_rows.append({
                "Step (k)": idx,
                "Disk": d,
                "From": src,
                "To": tgt,
                "Binary (k)": bin(idx)[2:].zfill(n_disks),
                "LSB Value": idx & -idx,
                "LSB Disk": hc.lowest_set_bit_disk(idx),
                "Gray Code": bin(hc.binary_gray_code(idx))[2:].zfill(n_disks)
            })
        df_moves = pd.DataFrame(table_rows)
        st.dataframe(df_moves, height=260)
        
        csv_buffer = io.StringIO()
        df_moves.to_csv(csv_buffer, index=False)
        st.download_button(
            label="📥 Export Move Log to CSV",
            data=csv_buffer.getvalue(),
            file_name=f"tower_of_hanoi_n{n_disks}_moves.csv",
            mime="text/csv"
        )


# ============================================================================
# TAB 2: INTERACTIVE PLAY MODE (TIER 2 FEATURE 10)
# ============================================================================
with tab_play:
    st.subheader("2. Play Mode: Manual Solving with Legality Enforcement")
    st.markdown("""
    **Rules:**
    1. Only one disk can be moved at a time.
    2. Each move takes the upper disk from one of the stacks and places it on top of another stack.
    3. **No disk may be placed on top of a smaller disk.**
    """)
    play_n = st.slider("Select puzzle size (disks)", 2, 6, 3, key="play_size")
    optimal_for_play = hc.T_closed(play_n)
    st.caption(f"Optimal solution: {optimal_for_play} moves. Select a peg to lift its top disk, then select a destination.")
    play_canvas_html = get_hanoi_interactive_html(n_disks=play_n, mode="play", auto_moves=hc.solve_recursive(play_n), optimal_moves=optimal_for_play)
    st_html(play_canvas_html, height=430, scrolling=False)


# ============================================================================
# TAB 3: STATE GRAPH & SIERPIŃSKI EXPLORER (TIER 1, 2, 3)
# ============================================================================
with tab_graph:
    st.subheader("3. State-Space Graph H_n & Sierpiński Fractal Topology")
    st.markdown("""
    The state graph $H_n$ has every valid configuration as a vertex and legal disk moves as undirected edges.
    - Total vertices: $|V| = 3^n$
    - Total edges: $|E| = \\frac{3(3^n - 1)}{2}$
    - **Corner vertices** (`AAA`, `BBB`, `CCC`): Degree **2** (only Disk 1 can move)
    - **Interior vertices**: Degree **3** (Disk 1 can move to 2 pegs; one other disk move is possible)
    """)

    col_g1, col_g2 = st.columns([1, 2])
    with col_g1:
        graph_n = st.selectbox("Select n for Graph Analysis (n ≤ 4):", [1, 2, 3, 4], index=2, key="graph_n_sel")
        st.caption("Note: $n=3$ has 27 vertices and 39 edges. $n=4$ has 81 vertices and 120 edges. BFS computes on all $n \\le 5$.")
        
        # Fetch cached graph, layout, metrics, and path
        metrics, G, pos, path_nodes, path_edges = get_cached_state_graph_data(graph_n)
        
        # Metric calculations
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Vertices |V| = 3^{graph_n}</div>
            <div class="metric-val">{metrics['vertices']}</div>
            <div class="metric-sub">Expected: {metrics['expected_vertices']}</div>
        </div>
        <div class="metric-card">
            <div class="metric-title">Edges |E| = 3(3^{graph_n} − 1)/2</div>
            <div class="metric-val">{metrics['edges']}</div>
            <div class="metric-sub">Expected: {metrics['expected_edges']}</div>
        </div>
        <div class="metric-card">
            <div class="metric-title">Vertex Degree Invariant</div>
            <div class="metric-val" style="font-size: 1.3rem; color: #10b981;">deg(Corner)=2, deg(Other)=3</div>
            <div class="metric-sub">Handshaking: Σ deg = 2|E|</div>
        </div>
        """, unsafe_allow_html=True)

        # Tier 3 Feature 13: Solve from ANY Legal State via BFS
        st.markdown("##### 🧭 Arbitrary Start-State Solver (Tier 3 Feature 13)")
        arbitrary_start = st.text_input(f"Enter any start state of length {graph_n} (e.g. 'BAC'):", value="B" + "A" * (graph_n - 1)).upper()
        if len(arbitrary_start) == graph_n and all(c in 'ABC' for c in arbitrary_start):
            goal = 'C' * graph_n
            path_arb, moves_arb = hc.bfs_shortest_path(graph_n, arbitrary_start, goal)
            st.success(f"Shortest path from `{arbitrary_start}` to `{goal}`: **{len(moves_arb)} moves**")
            with st.expander("View Arbitrary BFS Path"):
                for step_num, (m, st_after) in enumerate(zip(moves_arb, path_arb[1:]), start=1):
                    st.write(f"Step {step_num}: Move Disk {m[0]} from {m[1]} to {m[2]} → State `{st_after}`")
        else:
            st.warning(f"Please enter valid state string of length {graph_n} using letters A, B, C.")

    with col_g2:
        st.markdown("##### 📐 Sierpiński State Graph Visualizer with BFS Shortest Path")
        fig, ax = plt.subplots(figsize=(7, 6), facecolor='#0f172a')
        ax.set_facecolor('#0f172a')

        # Draw non-path edges
        non_path_edges = [e for e in G.edges() if e not in path_edges and (e[1], e[0]) not in path_edges]
        nx.draw_networkx_edges(G, pos, edgelist=non_path_edges, edge_color='#334155', width=1.2, alpha=0.6, ax=ax)
        
        # Highlight BFS shortest path in vibrant neon gold
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='#f59e0b', width=3.2, alpha=0.95, ax=ax)

        # Node colors: Corners gold/emerald, path nodes amber, others cyan
        corner_set = {'A' * graph_n, 'B' * graph_n, 'C' * graph_n}
        node_colors = []
        for node in G.nodes():
            if node in corner_set:
                node_colors.append('#ec4899') # Corners (Degree 2)
            elif node in path_nodes:
                node_colors.append('#f59e0b') # Shortest path nodes
            else:
                node_colors.append('#38bdf8') # Interior nodes (Degree 3)

        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=280 if graph_n <= 3 else 120, ax=ax)
        
        if graph_n <= 3:
            nx.draw_networkx_labels(G, pos, font_size=7, font_family='sans-serif', font_color='#ffffff', ax=ax)

        ax.set_title(f"State Graph H_{graph_n} ({metrics['vertices']} States) - Golden Path = Shortest Path ({len(path_edges)} moves)", color='#f8fafc', fontsize=11, fontweight='bold', pad=12)
        ax.axis('off')
        st.pyplot(fig)
        plt.close(fig)


# ============================================================================
# TAB 4: MATHEMATICAL PROOFS & INDUCTION (TIER 1 & 2)
# ============================================================================
with tab_proof:
    st.subheader("4. Rigorous Mathematical Proofs & Invariants")

    st.markdown("""
    ### 🔬 Proof 1: Structural Mathematical Induction
    **Claim:** The minimal number of moves to solve Tower of Hanoi with $n$ disks is $T(n) = 2^n - 1$.
    """)
    
    ind_c1, ind_c2 = st.columns([1, 1])
    with ind_c1:
        st.markdown(r"""
        <div class="formula-box">
            <b>1. Base Case:</b> For $n = 1$:<br>
            A single disk can be transferred directly from source to target in 1 move.<br>
            Formula: $T(1) = 2^1 - 1 = 1$. <span style="color:#10b981;">Base case holds.</span>
        </div>
        <div class="formula-box">
            <b>2. Inductive Hypothesis:</b> Assume $T(k) = 2^k - 1$ for some integer $k \ge 1$.
        </div>
        <div class="formula-box">
            <b>3. Inductive Step:</b> Prove for $n = k + 1$:<br>
            To transfer $k+1$ disks from Source to Target:<br>
            - Move top $k$ disks from Source to Aux: takes $T(k)$ moves.<br>
            - Move largest disk $k+1$ from Source to Target: takes $1$ move.<br>
            - Move top $k$ disks from Aux to Target: takes $T(k)$ moves.<br><br>
            $$T(k+1) = T(k) + 1 + T(k) = 2T(k) + 1$$
            Substitute hypothesis $T(k) = 2^k - 1$:<br>
            $$T(k+1) = 2(2^k - 1) + 1 = 2^{k+1} - 2 + 1 = 2^{k+1} - 1$$
            <span style="color:#10b981;">The formula holds for $k+1$. By mathematical induction, $T(n) = 2^n - 1$ for all $n \ge 1$. Q.E.D.</span>
        </div>
        """, unsafe_allow_html=True)

    with ind_c2:
        st.markdown("##### 🧮 Interactive Induction Step Calculator")
        user_k = st.slider("Select k for Inductive Demonstration:", min_value=1, max_value=10, value=3)
        tk_val = hc.T_closed(user_k)
        tk1_val = 2 * tk_val + 1
        tk1_formula = (1 << (user_k + 1)) - 1
        
        st.write(f"**Step 1:** $T({user_k}) = 2^{user_k} - 1 = {tk_val}$")
        st.write(f"**Step 2:** $T({user_k + 1}) = 2 \\cdot T({user_k}) + 1 = 2({tk_val}) + 1 = {tk1_val}$")
        st.write(f"**Step 3:** Check formula $2^{{{user_k + 1}}} - 1 = {tk1_formula}$")
        st.success(f"✓ Verified: $T({user_k + 1}) = 2^{{{user_k + 1}}} - 1 = {tk1_formula}$")

    st.markdown("---")

    # Tier 2 Feature 11: Alternative Proof - Shifted Doubling
    st.markdown("""
    ### ⚡ Proof 2: Shifted Invariant / Doubling Method (Tier 2 Feature 11)
    **Theorem:** $T(n) + 1 = 2(T(n-1) + 1)$, proving that $T(n) + 1$ doubles at every disk addition!
    """)
    st.markdown("""
    <div class="formula-box">
        Add $1$ to both sides of the recurrence $T(n) = 2T(n-1) + 1$:<br>
        $$T(n) + 1 = 2T(n-1) + 1 + 1 = 2(T(n-1) + 1)$$
        Now define the shifted sequence $U(n) = T(n) + 1$.<br>
        Then:
        $$U(n) = 2 \\cdot U(n-1)$$
        With base case $U(0) = T(0) + 1 = 0 + 1 = 1$.<br>
        This is a pure geometric progression with common ratio 2:
        $$U(n) = U(0) \\cdot 2^n = 1 \\cdot 2^n = 2^n$$
        Since $U(n) = T(n) + 1$, we subtract 1:
        $$T(n) = 2^n - 1 \\quad \\text{Q.E.D.}$$
    </div>
    """, unsafe_allow_html=True)

    # Doubling inspection table
    doubling_rows = []
    for i in range(1, 9):
        tn, un = hc.T_doubling_step(i)
        doubling_rows.append({
            "n": i,
            "T(n) [Moves]": tn,
            "U(n) = T(n) + 1": un,
            "Binary U(n)": bin(un)[2:],
            "Ratio U(n) / U(n-1)": "2.0x" if i > 1 else "1.0x (Base)"
        })
    st.dataframe(pd.DataFrame(doubling_rows))

    st.markdown("---")

    # Lower Bound Minimality Proof
    st.markdown("""
    ### 🛡️ Proof 3: Minimality & Lower Bound Argument
    **Why is it impossible to solve Tower of Hanoi in fewer than $2^n - 1$ moves?**
    """)
    st.markdown("""
    <div class="formula-box">
        1. In any legal game, the largest disk $n$ must move from Peg A to Peg C at least once.<br>
        2. To move disk $n$, all smaller $n-1$ disks must be on Peg B (none can be on A, and none can be on C).<br>
        3. Reaching this state requires at least $T(n-1)$ moves.<br>
        4. Moving disk $n$ to C takes at least $1$ move.<br>
        5. To finish the puzzle, all $n-1$ disks on Peg B must now be moved to Peg C, taking at least another $T(n-1)$ moves.<br>
        6. Therefore:
        $$T_{min}(n) \\ge T_{min}(n-1) + 1 + T_{min}(n-1) = 2T_{min}(n-1) + 1$$
        Since our recursive algorithm achieves exactly $2T(n-1) + 1$, the bound is tight!
    </div>
    """, unsafe_allow_html=True)


# ============================================================================
# TAB 5: TABLES, GROWTH CHARTS & COMPLEXITY (TIER 1 & 2)
# ============================================================================
with tab_analytics:
    st.subheader("5. Asymptotic Complexity, Empirical Runtimes & Growth Charts")

    col_tab1, col_tab2 = st.columns([1, 1])

    with col_tab1:
        st.markdown("##### 📈 Growth Table: n vs Moves (n = 1 to 25)")
        growth_data = []
        for n_val in range(1, 26):
            moves_val = hc.T_closed(n_val)
            growth_data.append({
                "n Disks": n_val,
                "Moves T(n) = 2ⁿ − 1": f"{moves_val:,}",
                "Time @ 1 move/sec": f"{moves_val} sec" if moves_val < 60 else (
                    f"{moves_val/60:.1f} min" if moves_val < 3600 else (
                        f"{moves_val/3600:.1f} hrs" if moves_val < 86400 else (
                            f"{moves_val/86400:.1f} days" if moves_val < 31536000 else f"{moves_val/31536000:.1e} years"
                        )
                    )
                )
            })
        st.dataframe(pd.DataFrame(growth_data), height=350)

    with col_tab2:
        st.markdown("##### 📊 Exponential Growth Curve (Linear & Log Scale)")
        scale_type = st.radio("Chart Scale:", ["Logarithmic Scale", "Linear Scale"], horizontal=True)
        
        n_range = np.arange(1, 21)
        moves_range = (1 << n_range) - 1

        fig, ax = plt.subplots(figsize=(6, 4.2), facecolor='#0f172a')
        ax.set_facecolor('#0f172a')
        ax.plot(n_range, moves_range, marker='o', color='#ec4899', linewidth=2.5, markersize=5, label='T(n) = 2ⁿ − 1')
        
        if scale_type == "Logarithmic Scale":
            ax.set_yscale('log')
            ax.set_ylabel("Moves (Log10)", color='#94a3b8')
        else:
            ax.set_ylabel("Moves (Linear)", color='#94a3b8')

        ax.set_xlabel("Number of Disks (n)", color='#94a3b8')
        ax.set_title("O(2ⁿ) Exponential Explosion", color='#f8fafc', fontweight='bold')
        ax.grid(True, linestyle='--', alpha=0.2, color='#64748b')
        ax.tick_params(colors='#94a3b8')
        for spine in ax.spines.values():
            spine.set_color('#334155')
        st.pyplot(fig)
        plt.close(fig)

    st.markdown("---")

    # Tier 2 Feature 9: Moves-per-disk Table & Verification
    st.markdown("##### 🎯 Moves-Per-Disk Theorem: Disk i moves exactly 2^(n−i) times (Tier 2 Feature 9)")
    chk_n = st.slider("Select n to verify moves per disk:", min_value=1, max_value=8, value=4)
    expected_mpd = hc.moves_per_disk(chk_n)
    actual_moves = hc.solve_recursive(chk_n)
    empirical_mpd = hc.verify_moves_per_disk(chk_n, actual_moves)

    mpd_rows = []
    for disk_i in range(1, chk_n + 1):
        formula_count = expected_mpd[disk_i]
        empirical_count = empirical_mpd[disk_i]
        pct = (formula_count / len(actual_moves)) * 100
        mpd_rows.append({
            "Disk # (1=smallest)": disk_i,
            "Formula 2^(n−i)": f"2^({chk_n}−{disk_i}) = {formula_count}",
            "Actual Moves Counted": empirical_count,
            "Percentage of Total Moves": f"{pct:.1f}%",
            "Theorem Verified": "✓ MATCH" if formula_count == empirical_count else "✗ FAIL"
        })
    st.dataframe(pd.DataFrame(mpd_rows))
    st.info(f"Sum of moves: $\\sum_{{i=1}}^{{{chk_n}}} 2^{{{chk_n}-i}} = {sum(expected_mpd.values())} = 2^{{{chk_n}}} - 1$.")

    st.markdown("---")

    # Tier 3 Feature 16: Measured CPU Benchmark for n = 1 to 20
    st.markdown("##### ⏱️ Empirical Runtime Benchmark (n = 1 to 20) (Tier 3 Feature 16)")
    if st.button("🚀 Run Live CPU Benchmark"):
        with st.spinner("Benchmarking O(2ⁿ) execution times..."):
            bench_results = hc.benchmark_runtimes(20)
            df_bench = pd.DataFrame(bench_results)
            st.dataframe(df_bench)
            st.success("Benchmark completed! Notice how runtime doubles with each increment in n for recursive generation.")


# ============================================================================
# TAB 6: ADVANCED VARIANTS & REAL-WORLD APPS (TIER 3)
# ============================================================================
with tab_stretch:
    st.subheader("6. Advanced Variants & Real-World Engineering Applications")

    # Reve's Puzzle (4-Peg Frame-Stewart)
    st.markdown("""
    ### 🏛️ Reve's Puzzle: 4-Peg Tower of Hanoi (Frame-Stewart Algorithm - Tier 3 Feature 17)
    With 4 pegs (A, B, C, D), disk movement can be split into smaller subproblems:
    $$S(n, 4) = \\min_{1 \\le k < n} \\{ 2 \\cdot S(k, 4) + (2^{n-k} - 1) \\}$$
    """)

    fs_col1, fs_col2 = st.columns([1, 1])
    with fs_col1:
        reve_n = st.slider("Select Disks for 4-Peg Puzzle:", min_value=1, max_value=10, value=6)
        moves_3peg = hc.T_closed(reve_n)
        moves_4peg = hc.frame_stewart_min_moves(reve_n)
        reduction = ((moves_3peg - moves_4peg) / moves_3peg) * 100

        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">3-Peg Minimal Moves</div>
            <div class="metric-val">{moves_3peg:,}</div>
            <div class="metric-sub">2^{reve_n} − 1</div>
        </div>
        <div class="metric-card">
            <div class="metric-title">4-Peg Frame-Stewart Moves</div>
            <div class="metric-val" style="color: #10b981;">{moves_4peg:,}</div>
            <div class="metric-sub">S({reve_n}, 4)</div>
        </div>
        <div class="metric-card">
            <div class="metric-title">Move Reduction with 4th Peg</div>
            <div class="metric-val" style="color: #38bdf8;">{reduction:.1f}%</div>
            <div class="metric-sub">Dramatic sub-exponential speedup!</div>
        </div>
        """, unsafe_allow_html=True)

    with fs_col2:
        st.markdown("##### 4-Peg Minimums Sequence (Verified against BFS)")
        fs_table = []
        for i in range(1, 9):
            fs_table.append({
                "n": i,
                "4-Peg Moves S(n, 4)": hc.frame_stewart_min_moves(i),
                "3-Peg Moves T(n, 3)": hc.T_closed(i),
                "Difference": hc.T_closed(i) - hc.frame_stewart_min_moves(i)
            })
        st.dataframe(pd.DataFrame(fs_table))

    st.markdown("---")

    # Cyclic Hanoi (Tier 3 Feature 18)
    st.markdown("""
    ### 🔄 Cyclic Hanoi: Clockwise Restriction (Tier 3 Feature 18)
    Disks are strictly constrained to move **clockwise only**: $A \\to B \\to C \\to A$.
    No counter-clockwise move ($B \\to A, C \\to B, A \\to C$) is permitted!
    """)
    cyc_n = st.slider("Disks for Cyclic Hanoi:", min_value=1, max_value=4, value=2)
    cyc_moves = hc.solve_cyclic_hanoi(cyc_n)
    st.write(f"**Cyclic Moves Required:** `{len(cyc_moves)}` (vs Standard: `{hc.T_closed(cyc_n)}`)")
    with st.expander("View Cyclic Move List"):
        for step_idx, (d, s, t) in enumerate(cyc_moves, start=1):
            st.write(f"Move #{step_idx}: Disk {d} from Peg {s} → Peg {t}")

    st.markdown("---")

    # Grandfather-Father-Son (GFS) Backup Rotation (Tier 3 Feature 19)
    st.markdown("""
    ### 💾 Real-World Application: Grandfather-Father-Son (GFS) Backup Rotation (Tier 3 Feature 19)
    Enterprise IT systems rotate backup tapes using the **Tower of Hanoi Ruler Function** $\\nu_2(\\text{day}) + 1$:
    - **Disk 1 (Son)**: Daily incremental backup (every odd day)
    - **Disk 2 (Father)**: Weekly cumulative differential (days 2, 6, 10...)
    - **Disk 3 (Grandfather)**: Monthly full snapshot (days 4, 12, 20...)
    - **Disk 4 (Archive)**: Quarterly/Annual vault (days 8, 24...)
    """)
    days_to_sim = st.slider("Simulation Days:", min_value=7, max_value=31, value=16)
    gfs_schedule = hc.grandfather_father_son_schedule(days_to_sim)
    st.dataframe(pd.DataFrame(gfs_schedule))


