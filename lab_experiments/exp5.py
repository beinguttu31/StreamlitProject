import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import itertools
import random

# Default graph from the manual
DEFAULT_POS = {
    'U': (-4, 0), 'W': (-2, 2), 'V': (-2, -2),
    'X': (2, 2), 'Z': (2, -2), 'R': (4, 0),
    'Y': (0, 0), 'S': (8, 0), 'T': (6, -2)
}

DEFAULT_EDGES = [
    ('U','W','C'), ('U','V','B'), ('W','V','A'), ('W','X','D'), ('W','Y','O'),
    ('V','Y','L'), ('Y','X','E'), ('Y','Z','N'), ('V','Z','J'), ('X','R','M'),
    ('X','Z','F'), ('Z','R','P'), ('Z','T','K'), ('R','S','I'), ('R','T','G'), ('S','T','H')
]

def run():
    st.markdown("#### Live Line Graph Converter")
    
    version = st.selectbox(
        "Choose Line Graph Method:",
        ["With NetworkX", "Without NetworkX"],
        key="exp5_version"
    )
    
    st.write("Original graph defined with 9 vertices (U, V, W, X, Y, Z, R, S, T) and 16 labeled edges.")
    
    # 1. Create original graph G
    G = nx.Graph()
    for u, v, w in DEFAULT_EDGES:
        G.add_edge(u, v, label=w, weight=w) # weight is label string
        
    if version == "With NetworkX":
        L = nx.line_graph(G)
        # Nodes of L are tuples of original nodes, e.g. ('U', 'W')
        # Map nodes of L to their original edge label for clean visualization
        labels_L = {}
        for e in L.nodes():
            # Check edge attributes in G
            u, v = e
            lbl = G[u][v].get('label', f"{u}-{v}")
            labels_L[e] = lbl
            
        pos_L = nx.spring_layout(L, seed=42)
        
        # Plot
        fig, ax = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={'width_ratios': [1, 2]})
        
        # Original Graph
        nx.draw(G, DEFAULT_POS, with_labels=True, node_color='lightblue', edge_color='gray', node_size=800, ax=ax[0])
        # Draw edge labels
        edge_labels = {(u, v): G[u][v]['label'] for u, v in G.edges()}
        nx.draw_networkx_edge_labels(G, DEFAULT_POS, edge_labels=edge_labels, ax=ax[0])
        ax[0].set_title("ORIGINAL GRAPH", fontweight="bold")
        ax[0].axis('off')
        
        # Line Graph
        nx.draw(L, pos_L, labels=labels_L, node_color='lightgreen', edge_color='black', node_size=800, ax=ax[1])
        ax[1].set_title("CONVERTED LINE GRAPH", fontweight="bold")
        ax[1].axis('off')
        
        st.pyplot(fig)
        plt.clf()
        
    else:
        # Without NetworkX
        edge_nodes = DEFAULT_EDGES
        L_edges = []
        for e1, e2 in itertools.combinations(edge_nodes, 2):
            # Check if they share endpoints in the original graph
            if set(e1[:2]) & set(e2[:2]):
                L_edges.append((e1, e2))
                
        # Generate stable positions for line nodes
        # Use deterministic seed for random positions so it doesn't jump
        random.seed(42)
        pos_L = {e: (random.uniform(-4, 8), random.uniform(-4, 4)) for e in edge_nodes}
        
        fig, ax = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={'width_ratios': [1, 2]})
        
        # Draw Original Graph manually
        for (u, v, w) in DEFAULT_EDGES:
            x = [DEFAULT_POS[u][0], DEFAULT_POS[v][0]]
            y = [DEFAULT_POS[u][1], DEFAULT_POS[v][1]]
            ax[0].plot(x, y, color='gray', zorder=1)
            ax[0].text((x[0]+x[1])/2, (y[0]+y[1])/2, w, color='red', fontweight='bold', zorder=3)
            
        for n, (x, y) in DEFAULT_POS.items():
            ax[0].scatter(x, y, color='lightblue', s=500, edgecolors='black', zorder=2)
            ax[0].text(x, y, n, ha='center', va='center', fontweight='bold')
        ax[0].set_title("ORIGINAL GRAPH", fontweight="bold")
        ax[0].axis('off')
        
        # Draw Line Graph manually
        for (e1, e2) in L_edges:
            x = [pos_L[e1][0], pos_L[e2][0]]
            y = [pos_L[e1][1], pos_L[e2][1]]
            ax[1].plot(x, y, color='black', zorder=1)
            
        for e, (x, y) in pos_L.items():
            ax[1].scatter(x, y, color='lightgreen', s=600, edgecolors='black', zorder=2)
            ax[1].text(x, y, e[2], ha='center', va='center', fontweight='bold')
        ax[1].set_title("CONVERTED LINE GRAPH", fontweight="bold")
        ax[1].axis('off')
        
        st.pyplot(fig)
        plt.clf()

def run_default():
    print("Running default Line Graph conversion...")
    
    # 1. With NetworkX
    G = nx.Graph()
    for u, v, w in DEFAULT_EDGES:
        G.add_edge(u, v, label=w)
    L = nx.line_graph(G)
    print("Original Graph Vertices:", G.number_of_nodes(), "Edges:", G.number_of_edges())
    print("Converted Line Graph Vertices:", L.number_of_nodes(), "Edges:", L.number_of_edges())
    
    fig, ax = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={'width_ratios': [1, 2]})
    nx.draw(G, DEFAULT_POS, with_labels=True, node_color='lightblue', ax=ax[0])
    edge_labels = {(u, v): G[u][v]['label'] for u, v in G.edges()}
    nx.draw_networkx_edge_labels(G, DEFAULT_POS, edge_labels=edge_labels, ax=ax[0])
    ax[0].set_title("ORIGINAL GRAPH")
    
    labels_L = {e: G[e[0]][e[1]]['label'] for e in L.nodes()}
    pos_L = nx.spring_layout(L, seed=42)
    nx.draw(L, pos_L, labels=labels_L, node_color='lightgreen', ax=ax[1])
    ax[1].set_title("CONVERTED LINE GRAPH")
    plt.show()
    plt.clf()
