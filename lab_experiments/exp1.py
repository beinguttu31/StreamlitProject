import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

# Helper functions for calculations

def circle_positions(n):
    angles = np.linspace(0, 2*np.pi, n, endpoint=False)
    return {i: (np.cos(angles[i]), np.sin(angles[i])) for i in range(n)}

def wheel_positions(n):
    pos = {0: (0, 0)}
    angles = np.linspace(0, 2*np.pi, n-1, endpoint=False)
    for i, ang in enumerate(angles, start=1):
        pos[i] = (np.cos(ang), np.sin(ang))
    return pos

def bipartite_positions(n1, n2):
    pos = {}
    for i in range(n1):
        pos[i] = (-1, i - n1/2)
    for i in range(n1, n1+n2):
        pos[i] = (1, (i - n1) - n2/2)
    return pos

def draw_graph_nx(G, title, ax, pos=None):
    if pos is None:
        pos = nx.spring_layout(G, seed=42)
    nx.draw(G, pos, with_labels=True, node_size=600, node_color='skyblue', edge_color='black', ax=ax)
    ax.set_title(title, fontweight="bold")
    ax.axis('off')

def draw_graph_manual(nodes, edges, title, ax, pos):
    for (u, v) in edges:
        x = [pos[u][0], pos[v][0]]
        y = [pos[u][1], pos[v][1]]
        ax.plot(x, y, color='black', zorder=1)
    
    x = [pos[n][0] for n in nodes]
    y = [pos[n][1] for n in nodes]
    ax.scatter(x, y, s=600, color='skyblue', edgecolors='black', zorder=2)
    
    for n in nodes:
        ax.text(pos[n][0], pos[n][1], str(n), ha='center', va='center', fontweight="bold", zorder=3)
    
    ax.set_title(title, fontweight="bold")
    ax.axis('off')

def run():
    st.markdown("#### Live Experiment Customization")
    
    version = st.selectbox(
        "Choose Implementation Method:",
        ["With NetworkX", "Without NetworkX"],
        key="exp1_version"
    )
    
    st.write("Configure the sizes for the six basic graphs:")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        n_null = st.slider("Null Graph (N_n) Vertices:", 1, 15, 5)
        n_complete = st.slider("Complete Graph (K_n) Vertices:", 1, 10, 6)
        
    with col2:
        n_path = st.slider("Path Graph (P_n) Vertices:", 1, 15, 5)
        # Bipartite left and right
        st.write("Complete Bipartite Graph (K_m,n):")
        m_bip = st.number_input("Left Set (m):", 1, 8, 3)
        n_bip = st.number_input("Right Set (n):", 1, 8, 4)
        
    with col3:
        n_cycle = st.slider("Cycle Graph (C_n) Vertices:", 3, 15, 8)
        n_wheel = st.slider("Wheel Graph (W_n) Vertices:", 4, 15, 6)
        
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes_list = axes.flatten()
    
    if version == "With NetworkX":
        # 1. Null Graph
        G_null = nx.empty_graph(n_null)
        pos_null = circle_positions(n_null)
        draw_graph_nx(G_null, f"Null Graph N_{n_null}", axes_list[0], pos_null)
        
        # 2. Complete Graph
        G_comp = nx.complete_graph(n_complete)
        pos_comp = circle_positions(n_complete)
        draw_graph_nx(G_comp, f"Complete Graph K_{n_complete}", axes_list[1], pos_comp)
        
        # 3. Path Graph
        G_path = nx.path_graph(n_path)
        pos_path = {i: (i, 0) for i in range(n_path)}
        draw_graph_nx(G_path, f"Path Graph P_{n_path}", axes_list[2], pos_path)
        
        # 4. Complete Bipartite
        G_bip = nx.complete_bipartite_graph(m_bip, n_bip)
        pos_bip = nx.bipartite_layout(G_bip, nodes=range(m_bip))
        draw_graph_nx(G_bip, f"Complete Bipartite K_{m_bip},{n_bip}", axes_list[3], pos_bip)
        
        # 5. Cycle Graph
        G_cycle = nx.cycle_graph(n_cycle)
        pos_cycle = circle_positions(n_cycle)
        draw_graph_nx(G_cycle, f"Cycle Graph C_{n_cycle}", axes_list[4], pos_cycle)
        
        # 6. Wheel Graph
        G_wheel = nx.wheel_graph(n_wheel)
        pos_wheel = wheel_positions(n_wheel)
        draw_graph_nx(G_wheel, f"Wheel Graph W_{n_wheel}", axes_list[5], pos_wheel)
        
    else:
        # Without NetworkX
        # 1. Null Graph N_n
        nodes_null = list(range(n_null))
        pos_null = circle_positions(n_null)
        draw_graph_manual(nodes_null, [], f"Null Graph N_{n_null}", axes_list[0], pos_null)
        
        # 2. Complete Graph K_n
        nodes_comp = list(range(n_complete))
        edges_comp = [(i, j) for i in nodes_comp for j in nodes_comp if i < j]
        pos_comp = circle_positions(n_complete)
        draw_graph_manual(nodes_comp, edges_comp, f"Complete Graph K_{n_complete}", axes_list[1], pos_comp)
        
        # 3. Path Graph P_n
        nodes_path = list(range(n_path))
        edges_path = [(i, i+1) for i in range(n_path-1)]
        pos_path = {i: (i - n_path/2, 0) for i in range(n_path)}
        draw_graph_manual(nodes_path, edges_path, f"Path Graph P_{n_path}", axes_list[2], pos_path)
        
        # 4. Complete Bipartite K_m,n
        nodes_bip = list(range(m_bip + n_bip))
        edges_bip = [(i, j) for i in range(m_bip) for j in range(m_bip, m_bip + n_bip)]
        pos_bip = bipartite_positions(m_bip, n_bip)
        draw_graph_manual(nodes_bip, edges_bip, f"Complete Bipartite K_{m_bip},{n_bip}", axes_list[3], pos_bip)
        
        # 5. Cycle Graph C_n
        nodes_cycle = list(range(n_cycle))
        edges_cycle = [(i, (i+1)%n_cycle) for i in range(n_cycle)]
        pos_cycle = circle_positions(n_cycle)
        draw_graph_manual(nodes_cycle, edges_cycle, f"Cycle Graph C_{n_cycle}", axes_list[4], pos_cycle)
        
        # 6. Wheel Graph W_n
        nodes_wheel = list(range(n_wheel))
        edges_wheel = [(0, i) for i in range(1, n_wheel)] + [(i, 1 + (i % (n_wheel - 1))) for i in range(1, n_wheel)]
        pos_wheel = wheel_positions(n_wheel)
        draw_graph_manual(nodes_wheel, edges_wheel, f"Wheel Graph W_{n_wheel}", axes_list[5], pos_wheel)
        
    plt.tight_layout()
    st.pyplot(fig)
    plt.clf()

def run_default():
    # Run the default With NetworkX configuration from the manual
    print("Running default Basic Graphs generation (Using NetworkX)...")
    print("Graphs created: N5, K6, P5, K3,4, C8, W6")
    
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes_list = axes.flatten()
    
    # 1. Null Graph N5
    G1 = nx.empty_graph(5)
    draw_graph_nx(G1, "Null Graph N5", axes_list[0], circle_positions(5))
    
    # 2. Complete Graph K6
    G2 = nx.complete_graph(6)
    draw_graph_nx(G2, "Complete Graph K6", axes_list[1], circle_positions(6))
    
    # 3. Path Graph P5
    G3 = nx.path_graph(5)
    draw_graph_nx(G3, "Path Graph P5", axes_list[2], {i:(i,0) for i in range(5)})
    
    # 4. Complete Bipartite K3,4
    G4 = nx.complete_bipartite_graph(3, 4)
    draw_graph_nx(G4, "Complete Bipartite K3,4", axes_list[3], nx.bipartite_layout(G4, nodes=range(3)))
    
    # 5. Cycle Graph C8
    G5 = nx.cycle_graph(8)
    draw_graph_nx(G5, "Cycle Graph C8", axes_list[4], circle_positions(8))
    
    # 6. Wheel Graph W6
    G6 = nx.wheel_graph(6)
    draw_graph_nx(G6, "Wheel Graph W6", axes_list[5], wheel_positions(6))
    
    plt.tight_layout()
    plt.show()
    plt.clf()
