import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import numpy as np

# Default Hamiltonian Graph from manual
NODES_10 = ['A', 'B', 'C', 'D', 'E', 'F']
DEFAULT_EDGES_10 = [
    ('A','E'), ('A','F'), ('E','D'),
    ('D','F'), ('A','D'), ('A','B'),
    ('B','C'), ('C','D'), ('E','F')
]
DEFAULT_POS_10 = {
    'F': (0, 0), 'B': (2, 2), 'C': (2, -2),
    'D': (-2, -2), 'A': (-2, 2), 'E': (-4, 0)
}
DEFAULT_EDGE_LABELS_10 = {
    ('A','E'): 'e8',   ('A','F'): 'e6', ('E','D'): 'e4',
    ('D','F'): 'e5',   ('A','D'): 'e7', ('A','B'): 'e1',
    ('B','C'): 'e2',   ('C','D'): 'e3', ('E','F'): 'e9'
}

def get_label_10(u, v):
    val = DEFAULT_EDGE_LABELS_10.get((u, v))
    if val:
        return val
    return DEFAULT_EDGE_LABELS_10.get((v, u), "")

def hamiltonian_backtrack(adj_dict, path, n):
    curr = path[-1]
    if len(path) == n:
        start = path[0]
        if start in adj_dict[curr]:
            return path + [start]
        return None
        
    for neighbor in sorted(adj_dict[curr]):
        if neighbor not in path:
            res = hamiltonian_backtrack(adj_dict, path + [neighbor], n)
            if res:
                return res
    return None

def run():
    st.markdown("#### Live Hamiltonian Circuit Solver")
    st.write("Using Backtracking recursive search to find a cycle that visits every node exactly once.")
    
    input_type = st.radio(
        "Graph Input Option:",
        ["Default Hamiltonian Graph from Manual", "Custom Graph (Editable Matrix)"],
        key="exp10_input_type"
    )
    
    start_vertex = st.selectbox("Select Start Node:", NODES_10, index=0, key="exp10_start")
    
    if input_type == "Default Hamiltonian Graph from Manual":
        nodes = NODES_10
        edges = DEFAULT_EDGES_10
        pos = DEFAULT_POS_10
    else:
        num_vertices = st.slider("Number of Vertices:", 3, 8, 5, key="exp10_vertices")
        node_names = [f"V{i+1}" for i in range(num_vertices)]
        
        # Default connected cycle
        init_mat = np.zeros((num_vertices, num_vertices), dtype=int)
        for i in range(num_vertices):
            init_mat[i][(i+1)%num_vertices] = 1
            init_mat[(i+1)%num_vertices][i] = 1
            
        df = pd.DataFrame(
            init_mat,
            columns=node_names,
            index=node_names
        )
        
        st.write("Edit the adjacency matrix (1 means edge, 0 means no edge):")
        edited_df = st.data_editor(
            df,
            use_container_width=True,
            hide_index=False,
            key="matrix_input_exp10"
        )
        
        mat = edited_df.to_numpy()
        nodes = node_names
        edges = []
        for i in range(num_vertices):
            for j in range(i+1, num_vertices):
                if mat[i][j] != 0:
                    edges.append((node_names[i], node_names[j]))
                    
        g_temp = nx.Graph(edges)
        pos = nx.spring_layout(g_temp, seed=42) if len(edges) > 0 else {n: (0, 0) for n in nodes}
        
    # Check if start node is valid
    if start_vertex not in nodes:
        start_vertex = nodes[0]
        
    if not edges:
        st.warning("Please define some edges by entering non-zero values in the matrix.")
        return

    # Solve
    adj = {n: set() for n in nodes}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
        
    with st.spinner("Searching for Hamiltonian circuit..."):
        circuit = hamiltonian_backtrack(adj, [start_vertex], len(nodes))

    fig, ax = plt.subplots(1, 2, figsize=(12, 5))
    G = nx.Graph(edges)
    
    # Left subplot: Original Graph
    nx.draw(G, pos, ax=ax[0], with_labels=True, node_size=1000, node_color="lightblue", font_size=10, edge_color="gray")
    if input_type == "Default Hamiltonian Graph from Manual":
        edge_labels = {(u, v): get_label_10(u, v) for u, v in G.edges()}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8, ax=ax[0])
    ax[0].set_title("Original Graph", fontweight="bold")
    ax[0].axis('off')

    # Right subplot: Hamiltonian Circuit Highlight
    nx.draw(G, pos, ax=ax[1], with_labels=True, node_size=1000, node_color="lightgreen", font_size=10, edge_color="lightgray")
    if input_type == "Default Hamiltonian Graph from Manual":
        edge_labels = {(u, v): get_label_10(u, v) for u, v in G.edges()}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8, ax=ax[1])
        
    if circuit:
        path_edges = list(zip(circuit, circuit[1:]))
        nx.draw_networkx_edges(G, pos, ax=ax[1], edgelist=path_edges, edge_color='red', width=3)
        route_str = " ➔ ".join(circuit)
        st.success(f"✅ Hamiltonian Circuit Found! Route: {route_str}")
        ax[1].set_title(f"Hamiltonian Circuit Found", fontweight="bold")
    else:
        st.error("❌ No Hamiltonian Circuit Exists in this graph.")
        ax[1].set_title("No Hamiltonian Circuit Exists", fontweight="bold")
        
    ax[1].axis('off')
    plt.tight_layout()
    st.pyplot(fig)
    plt.clf()

def run_default():
    print("Running default Hamiltonian Circuit detection on 6-vertex graph...")
    G = nx.Graph()
    G.add_edges_from(DEFAULT_EDGES_10)
    
    # build adj for solver
    adj = {n: set() for n in NODES_10}
    for u, v in DEFAULT_EDGES_10:
        adj[u].add(v)
        adj[v].add(u)
        
    circuit = hamiltonian_backtrack(adj, ['A'], len(NODES_10))
    if circuit:
        route = " -> ".join(circuit)
        print("Hamiltonian Circuit:")
        print(route)
    else:
        route = "No Hamiltonian Circuit Exists"
        print(route)
        
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    nx.draw(G, DEFAULT_POS_10, ax=ax[0], with_labels=True, node_size=1200, node_color="lightblue", font_size=10)
    edge_labels = {(u, v): get_label_10(u, v) for u, v in G.edges()}
    nx.draw_networkx_edge_labels(G, DEFAULT_POS_10, edge_labels=edge_labels, font_size=8, ax=ax[0])
    ax[0].set_title("Original Graph")
    ax[0].axis('off')
    
    nx.draw(G, DEFAULT_POS_10, ax=ax[1], with_labels=True, node_size=1200, node_color="lightgreen", font_size=10)
    nx.draw_networkx_edge_labels(G, DEFAULT_POS_10, edge_labels=edge_labels, font_size=8, ax=ax[1])
    if circuit:
        path_edges = list(zip(circuit, circuit[1:]))
        nx.draw_networkx_edges(G, DEFAULT_POS_10, ax=ax[1], edgelist=path_edges, edge_color='red', width=3)
    ax[1].text(0.5, -0.12, route, transform=ax[1].transAxes, fontsize=8, ha='center', color='blue')
    ax[1].set_title("Hamiltonian Circuit")
    ax[1].axis('off')
    plt.tight_layout()
    plt.show()
    plt.clf()
