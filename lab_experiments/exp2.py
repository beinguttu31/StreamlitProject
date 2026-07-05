import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import itertools

# Default values from manual
DEFAULT_G1_NODES = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I']
DEFAULT_G1_EDGES = [
    ('A', 'C'), ('A', 'B'), ('A', 'D'),
    ('B', 'H'), ('B', 'F'), ('H', 'I'),
    ('I', 'C'), ('I', 'G'), ('C', 'D'),
    ('D', 'E'), ('D', 'G'), ('G', 'E'),
    ('E', 'F'), ('F', 'H'), ('C', 'G')
]

DEFAULT_G2_NODES = [1, 2, 3, 4, 5, 6, 7, 8, 9]
DEFAULT_G2_EDGES = [
    (1, 2), (1, 3), (1, 4), (1, 6),
    (2, 5), (2, 6), (2, 3), (3, 5), (3, 4),
    (4, 7), (5, 8), (6, 9), (7, 9), (7, 8), (8, 9)
]

DEFAULT_POS_G1 = {
    'A': (-0.5, 3), 'B': (3, 1.5), 'C': (-2, 0),
    'D': (-1, 1), 'E': (0, 0), 'F': (2, 0),
    'G': (-1, -1), 'H': (3, -1.5), 'I': (-0.5, -3)
}

DEFAULT_POS_G2 = {
    1: (-1, 3), 2: (1, 3), 3: (0, 2),
    4: (-3, 0.5), 5: (3, 0.5), 6: (0, 0),
    7: (-2, -2), 8: (2, -2), 9: (0, -3)
}

def make_adj(edges):
    adj = {}
    for u, v in edges:
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set()).add(u)
    return adj

def check_isomorphism_scratch(nodes1, nodes2, adj1, adj2):
    if len(nodes1) != len(nodes2):
        return False, None
    
    # Pre-check degree sequences
    deg1 = sorted([len(adj1.get(n, [])) for n in nodes1])
    deg2 = sorted([len(adj2.get(n, [])) for n in nodes2])
    if deg1 != deg2:
        return False, None

    # Check permutations
    for perm in itertools.permutations(nodes2):
        mapping = dict(zip(nodes1, perm))
        match = True
        for u in nodes1:
            mapped_neighbors = {mapping[v] for v in adj1.get(u, set())}
            if mapped_neighbors != adj2.get(mapping[u], set()):
                match = False
                break
        if match:
            return True, mapping
    return False, None

def parse_edges(text):
    edges = []
    for pair in text.split(','):
        pair = pair.strip()
        if not pair:
            continue
        parts = pair.split()
        if len(parts) == 2:
            u, v = parts[0], parts[1]
            # Try to convert to int if numeric
            try:
                u = int(u)
            except ValueError:
                pass
            try:
                v = int(v)
            except ValueError:
                pass
            edges.append((u, v))
    return edges

def draw_graph_custom(edges, pos, title, ax):
    # Get all unique nodes in pos
    nodes = list(pos.keys())
    
    # Draw edges
    for (u, v) in edges:
        if u in pos and v in pos:
            x = [pos[u][0], pos[v][0]]
            y = [pos[u][1], pos[v][1]]
            ax.plot(x, y, color='black', zorder=1)
            
    # Draw nodes
    x = [pos[n][0] for n in nodes]
    y = [pos[n][1] for n in nodes]
    ax.scatter(x, y, s=800, color='skyblue', edgecolors='black', zorder=2)
    
    # Draw labels
    for n in nodes:
        ax.text(pos[n][0], pos[n][1], str(n), fontsize=12, ha='center', va='center', fontweight='bold', zorder=3)
        
    ax.set_title(title, fontweight='bold')
    ax.axis('off')

def run():
    st.markdown("#### Live Isomorphism Solver")
    
    version = st.selectbox(
        "Choose Isomorphism Method:",
        ["With NetworkX (VF2 Algorithm)", "Without NetworkX (From Scratch Permutations)"],
        key="exp2_version"
    )
    
    input_type = st.radio(
        "Graph Pair Inputs:",
        ["Default Isomorphic Graphs from Manual", "Custom Edges"],
        key="exp2_input_type"
    )
    
    if input_type == "Default Isomorphic Graphs from Manual":
        edges_g1 = DEFAULT_G1_EDGES
        edges_g2 = DEFAULT_G2_EDGES
        nodes_g1 = DEFAULT_G1_NODES
        nodes_g2 = DEFAULT_G2_NODES
        pos_g1 = DEFAULT_POS_G1
        pos_g2 = DEFAULT_POS_G2
    else:
        st.info("Enter edges as pairs separated by spaces, and separate different edges with commas. Example: `A B, B C`")
        g1_input = st.text_input("Graph 1 Edges:", "A B, A C, A D, B C", key="g1_input")
        g2_input = st.text_input("Graph 2 Edges:", "1 2, 1 3, 1 4, 2 3", key="g2_input")
        
        edges_g1 = parse_edges(g1_input)
        edges_g2 = parse_edges(g2_input)
        
        nodes_g1 = list(set([u for e in edges_g1 for u in e]))
        nodes_g2 = list(set([u for e in edges_g2 for u in e]))
        
        # Draw positions using spring layout
        g1_temp = nx.Graph(edges_g1)
        g2_temp = nx.Graph(edges_g2)
        
        pos_g1 = nx.spring_layout(g1_temp, seed=42) if len(nodes_g1) > 0 else {}
        pos_g2 = nx.spring_layout(g2_temp, seed=42) if len(nodes_g2) > 0 else {}

    if len(nodes_g1) == 0 or len(nodes_g2) == 0:
        st.warning("Please enter valid edges to form a graph.")
        return

    # Solver
    if version == "With NetworkX (VF2 Algorithm)":
        G1 = nx.Graph(edges_g1)
        G2 = nx.Graph(edges_g2)
        GM = nx.algorithms.isomorphism.GraphMatcher(G1, G2)
        is_iso = GM.is_isomorphic()
        mapping = GM.mapping if is_iso else None
    else:
        # Without NetworkX
        if len(nodes_g1) > 8:
            st.warning("⚠️ Graph has > 8 vertices. Backtracking permutation check may be slow.")
        
        adj1 = make_adj(edges_g1)
        adj2 = make_adj(edges_g2)
        
        # Add isolated nodes if any
        for n in nodes_g1:
            adj1.setdefault(n, set())
        for n in nodes_g2:
            adj2.setdefault(n, set())
            
        with st.spinner("Checking permutations..."):
            is_iso, mapping = check_isomorphism_scratch(nodes_g1, nodes_g2, adj1, adj2)

    # Output details
    st.write(f"**Graph 1 Vertices:** {len(nodes_g1)} | **Edges:** {len(edges_g1)}")
    st.write(f"**Graph 2 Vertices:** {len(nodes_g2)} | **Edges:** {len(edges_g2)}")
    
    if is_iso:
        st.success("✅ The two graphs are **ISOMORPHIC**!")
        st.write("**Vertex Mapping (G1 ➔ G2):**")
        st.json(mapping)
    else:
        st.error("❌ The two graphs are **NOT ISOMORPHIC**.")

    # Plotting
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    draw_graph_custom(edges_g1, pos_g1, "Graph 1 (G1)", axes[0])
    draw_graph_custom(edges_g2, pos_g2, "Graph 2 (G2)", axes[1])
    plt.tight_layout()
    st.pyplot(fig)
    plt.clf()

def run_default():
    print("Running default Graph Isomorphism verification...")
    
    # 1. With NetworkX
    G1 = nx.Graph()
    G1.add_edges_from(DEFAULT_G1_EDGES)
    G2 = nx.Graph()
    G2.add_edges_from(DEFAULT_G2_EDGES)
    
    GM = nx.algorithms.isomorphism.GraphMatcher(G1, G2)
    is_iso = GM.is_isomorphic()
    print("Graph 1: Vertices =", G1.number_of_nodes(), "  Edges =", G1.number_of_edges())
    print("Graph 2: Vertices =", G2.number_of_nodes(), "  Edges =", G2.number_of_edges())
    print("Are Graphs Isomorphic? ->", is_iso)
    if is_iso:
        print("Isomorphic Mapping Found:")
        print(GM.mapping)
        
    # 2. Without NetworkX
    adj1 = make_adj(DEFAULT_G1_EDGES)
    adj2 = make_adj(DEFAULT_G2_EDGES)
    is_iso_scratch, mapping_scratch = check_isomorphism_scratch(DEFAULT_G1_NODES, DEFAULT_G2_NODES, adj1, adj2)
    print("\n[Scratch Run] Are Graphs Isomorphic? ->", is_iso_scratch)
    if is_iso_scratch:
        print("[Scratch Run] Mapping:", mapping_scratch)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    # Draw G1
    for (u, v) in DEFAULT_G1_EDGES:
        x = [DEFAULT_POS_G1[u][0], DEFAULT_POS_G1[v][0]]
        y = [DEFAULT_POS_G1[u][1], DEFAULT_POS_G1[v][1]]
        axes[0].plot(x, y, color='blue')
    for node, (x, y) in DEFAULT_POS_G1.items():
        axes[0].scatter(x, y, s=800, color='lightblue', edgecolors='black')
        axes[0].text(x, y, str(node), fontsize=12, ha='center', va='center', fontweight='bold')
    axes[0].set_title("Graph 1")
    axes[0].axis('off')

    # Draw G2
    for (u, v) in DEFAULT_G2_EDGES:
        x = [DEFAULT_POS_G2[u][0], DEFAULT_POS_G2[v][0]]
        y = [DEFAULT_POS_G2[u][1], DEFAULT_POS_G2[v][1]]
        axes[1].plot(x, y, color='green')
    for node, (x, y) in DEFAULT_POS_G2.items():
        axes[1].scatter(x, y, s=800, color='lightgreen', edgecolors='black')
        axes[1].text(x, y, str(node), fontsize=12, ha='center', va='center', fontweight='bold')
    axes[1].set_title("Graph 2")
    axes[1].axis('off')
    
    info_text = f"Isomorphic status checked successfully: {is_iso}"
    plt.figtext(0.5, 0.01, info_text, ha='center', fontsize=11)
    plt.tight_layout()
    plt.show()
    plt.clf()
