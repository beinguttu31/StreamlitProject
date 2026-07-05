import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import random

# Default nodes and edges
DEFAULT_NODES = [1, 2, 3, 4, 5, 6]
DEFAULT_EDGES = [
    (1, 2), (2, 6), (2, 5), (2, 3),
    (3, 5), (3, 4), (1, 6), (6, 4)
]
DEFAULT_POS = {
    1: (1.48, 2.992), 2: (4.66, 5.646), 3: (7.67, 3.766),
    4: (8.90, 2.798), 5: (6.42, 2.830), 6: (5.88, 1.362)
}

def draw_graph_custom(nodes, edges, pos, ax, title, color):
    for (u, v) in edges:
        if u in pos and v in pos:
            x = [pos[u][0], pos[v][0]]
            y = [pos[u][1], pos[v][1]]
            ax.plot(x, y, color='black', zorder=1)
            
    x = [pos[n][0] for n in nodes]
    y = [pos[n][1] for n in nodes]
    ax.scatter(x, y, s=800, color=color, edgecolors='black', zorder=2)
    
    for n in nodes:
        ax.text(pos[n][0], pos[n][1], str(n), ha='center', va='center', fontweight='bold', zorder=3)
        
    ax.set_title(title, fontweight='bold')
    ax.axis('off')

def get_spanning_tree_dfs(nodes, edges):
    visited = set()
    tree_edges = []
    adj = {n: [] for n in nodes}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
        
    def dfs(u):
        visited.add(u)
        for v in adj[u]:
            if v not in visited:
                tree_edges.append((u, v))
                dfs(v)
    dfs(nodes[0])
    return tree_edges

def run():
    st.markdown("#### Live Subgraph Explorer")
    
    version = st.selectbox(
        "Choose Subgraph Method:",
        ["With NetworkX", "Without NetworkX"],
        key="exp3_version"
    )
    
    col1, col2 = st.columns(2)
    with col1:
        num_vertices = st.slider("Vertices for Induced Subgraph:", 1, len(DEFAULT_NODES), 4)
    with col2:
        num_edges = st.slider("Edges for Edge-Induced Subgraph:", 1, len(DEFAULT_EDGES), 4)
        
    # Shuffle or re-randomize button using session state
    if st.button("Generate New Random Subgraphs"):
        st.session_state["exp3_seed"] = random.randint(1, 10000)
        
    seed = st.session_state.get("exp3_seed", 42)
    random.seed(seed)
    
    # 1. Original Graph
    nodes = DEFAULT_NODES
    edges_original = DEFAULT_EDGES
    
    # 2. Spanning Subgraph (Kruskal or DFS tree on shuffled edges)
    shuffled_edges = edges_original.copy()
    random.shuffle(shuffled_edges)
    
    if version == "With NetworkX":
        # Create randomized graph for MST
        G_rand = nx.Graph()
        G_rand.add_nodes_from(nodes)
        G_rand.add_edges_from(shuffled_edges)
        S_graph = nx.minimum_spanning_tree(G_rand)
        edges_spanning = list(S_graph.edges())
        
        # Vertex Induced Subgraph
        vertex_list = random.sample(nodes, num_vertices)
        V_sub = nx.Graph(edges_original).subgraph(vertex_list).copy()
        nodes_vertex_induced = list(V_sub.nodes())
        edges_vertex_induced = list(V_sub.edges())
        
        # Edge Induced Subgraph
        selected_edges = random.sample(edges_original, num_edges)
        E_sub = nx.Graph(edges_original).edge_subgraph(selected_edges).copy()
        nodes_edge_induced = list(E_sub.nodes())
        edges_edge_induced = list(E_sub.edges())
        
    else:
        # Without NetworkX
        edges_spanning = get_spanning_tree_dfs(nodes, shuffled_edges)
        
        # Vertex Induced Subgraph
        vertex_list = random.sample(nodes, num_vertices)
        nodes_vertex_induced = vertex_list
        edges_vertex_induced = [(u, v) for (u, v) in edges_original if u in vertex_list and v in vertex_list]
        
        # Edge Induced Subgraph
        selected_edges = random.sample(edges_original, num_edges)
        edges_edge_induced = selected_edges
        nodes_edge_induced = list(set([u for e in selected_edges for u in e]))

    # Print selected elements
    st.write(f"**Selected Vertices (Induced):** {sorted(vertex_list)}")
    st.write(f"**Selected Edges (Induced):** {selected_edges}")

    # Plotting 2x2 layout
    fig, axs = plt.subplots(2, 2, figsize=(10, 10))
    draw_graph_custom(nodes, edges_original, DEFAULT_POS, axs[0, 0], "Original Graph", "yellow")
    draw_graph_custom(nodes, edges_spanning, DEFAULT_POS, axs[0, 1], "Spanning Tree / Subgraph", "red")
    draw_graph_custom(nodes_vertex_induced, edges_vertex_induced, DEFAULT_POS, axs[1, 0], "Vertex Induced Subgraph", "skyblue")
    draw_graph_custom(nodes_edge_induced, edges_edge_induced, DEFAULT_POS, axs[1, 1], "Edge Induced Subgraph", "pink")
    
    plt.tight_layout()
    st.pyplot(fig)
    plt.clf()

def run_default():
    print("Running default Subgraph Generation...")
    random.seed(42)
    
    # 1. With NetworkX
    G = nx.Graph()
    G.add_nodes_from(DEFAULT_NODES)
    G.add_edges_from(DEFAULT_EDGES)
    
    edges_list = list(G.edges())
    random.shuffle(edges_list)
    G_random = nx.Graph()
    G_random.add_nodes_from(G.nodes())
    G_random.add_edges_from(edges_list)
    S = nx.minimum_spanning_tree(G_random)
    
    vertex_list = [2, 3, 5, 6]
    V_sub = G.subgraph(vertex_list).copy()
    
    selected_edges = [(1, 2), (2, 6), (3, 4), (1, 6)]
    E_sub = G.edge_subgraph(selected_edges).copy()
    
    print("Original Graph:")
    print("Vertices:", G.number_of_nodes())
    print("Edges:", G.number_of_edges())
    print("Selected Vertices for Induced Subgraph:", vertex_list)
    print("Selected Edges for Edge Induced Subgraph:", selected_edges)
    
    # Draw subplots
    fig, axs = plt.subplots(2, 2, figsize=(10, 10))
    nx.draw(G, DEFAULT_POS, with_labels=True, node_size=800, node_color='yellow', ax=axs[0,0])
    axs[0,0].set_title("Original Graph")
    nx.draw(S, DEFAULT_POS, with_labels=True, node_size=800, node_color='red', ax=axs[0,1])
    axs[0,1].set_title("Spanning Tree")
    nx.draw(V_sub, DEFAULT_POS, with_labels=True, node_size=800, node_color='blue', ax=axs[1,0])
    axs[1,0].set_title("Vertex Induced Subgraph")
    nx.draw(E_sub, DEFAULT_POS, with_labels=True, node_size=800, node_color='pink', ax=axs[1,1])
    plt.tight_layout()
    plt.show()
    plt.clf()
