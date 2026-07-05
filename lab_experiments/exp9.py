import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import numpy as np

# Default Eulerian Graph from the manual
NODES_9 = ['A', 'B', 'C', 'D', 'E', 'F']
DEFAULT_EDGES_9 = [
    ('A', 'E'), ('A', 'F'), ('E', 'D'), ('D', 'F'),
    ('A', 'D'), ('A', 'B'), ('B', 'C'), ('C', 'D')
]
DEFAULT_POS_9 = {
    'F': (0, 0), 'B': (2, 2), 'C': (2, -2),
    'D': (-2, -2), 'A': (-2, 2), 'E': (-4, 0)
}

def check_eulerian_scratch(nodes, edges):
    # Check degree evenness
    adj = {n: set() for n in nodes}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
        
    for n in nodes:
        if len(adj[n]) % 2 != 0:
            return False, f"Vertex {n} has odd degree: {len(adj[n])}."
            
    # Check connectivity of non-isolated vertices
    active_nodes = [n for n in nodes if len(adj[n]) > 0]
    if not active_nodes:
        return True, "Valid (Empty graph)"
        
    visited = set()
    def dfs(u):
        visited.add(u)
        for v in adj[u]:
            if v not in visited:
                dfs(v)
                
    dfs(active_nodes[0])
    
    if len(visited) != len(active_nodes):
        return False, "Graph is disconnected (active components separated)."
        
    return True, "Valid Eulerian Graph"

def get_eulerian_circuit_scratch(nodes, edges):
    adj = {n: list() for n in nodes}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
        
    curr_path = [nodes[0]]
    circuit = []
    
    adj_copy = {n: list(adj[n]) for n in nodes}
    
    while curr_path:
        curr_v = curr_path[-1]
        if adj_copy[curr_v]:
            next_v = adj_copy[curr_v].pop()
            adj_copy[next_v].remove(curr_v)
            curr_path.append(next_v)
        else:
            circuit.append(curr_path.pop())
            
    return circuit[::-1]

def draw_graph_eulerian(ax, G, pos, circuit_edges, title):
    nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=800, edge_color='gray', ax=ax)
    if circuit_edges:
        # Highlight circuit edges
        nx.draw_networkx_edges(G, pos, edgelist=circuit_edges, edge_color='red', width=3, ax=ax)
        
        # Add labels to the circuit order
        edge_order_labels = {}
        for idx, (u, v) in enumerate(circuit_edges):
            # Check edge direction or representation in pos
            edge_order_labels[(u, v)] = f"#{idx+1}"
        
        # We need to render the labels
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_order_labels, font_color='red', font_size=8, ax=ax)
        
    ax.set_title(title, fontweight="bold")
    ax.axis('off')

def draw_graph_eulerian_manual(ax, nodes, edges, pos, circuit_edges, title):
    # Draw original edges in gray
    for u, v in edges:
        x = [pos[u][0], pos[v][0]]
        y = [pos[u][1], pos[v][1]]
        ax.plot(x, y, color='gray', zorder=1)
        
    # Draw highlighted edges in red
    if circuit_edges:
        for idx, (u, v) in enumerate(circuit_edges):
            x = [pos[u][0], pos[v][0]]
            y = [pos[u][1], pos[v][1]]
            ax.plot(x, y, color='red', linewidth=3, zorder=2)
            ax.text((x[0]+x[1])/2, (y[0]+y[1])/2 + 0.1, f"#{idx+1}", color='red', fontweight='bold', fontsize=8, zorder=3)
            
    # Draw nodes
    for n in nodes:
        ax.scatter(pos[n][0], pos[n][1], s=600, color='lightblue', edgecolors='black', zorder=4)
        ax.text(pos[n][0], pos[n][1], str(n), ha='center', va='center', fontweight='bold')
        
    ax.set_title(title, fontweight="bold")
    ax.axis('off')

def run():
    st.markdown("#### Live Eulerian Circuit Finder")
    
    version = st.selectbox(
        "Choose Isomorphism Method:",
        ["With NetworkX", "Without NetworkX"],
        key="exp9_version"
    )
    
    input_type = st.radio(
        "Graph Input Type:",
        ["Default Eulerian Graph", "Custom Graph (Editable Matrix)"],
        key="exp9_input_type"
    )
    
    if input_type == "Default Eulerian Graph":
        nodes = NODES_9
        edges = DEFAULT_EDGES_9
        pos = DEFAULT_POS_9
    else:
        num_vertices = st.slider("Number of Vertices:", 3, 8, 5, key="exp9_vertices")
        node_names = [f"V{i+1}" for i in range(num_vertices)]
        init_mat = np.zeros((num_vertices, num_vertices), dtype=int)
        
        # Populate connected Eulerian default for 4 vertices
        if num_vertices == 4:
            init_mat = [
                [0, 1, 1, 0],
                [1, 0, 1, 2], # multiple edges not fully supported by nx eulerian except multigraph, we stick to simple graph
                [1, 1, 0, 0],
                [0, 2, 0, 0] # let's just make it a clean cycle
            ]
            # Cycle 4 is clean eulerian:
            init_mat = [
                [0, 1, 0, 1],
                [1, 0, 1, 0],
                [0, 1, 0, 1],
                [1, 0, 1, 0]
            ]
            
        df = pd.DataFrame(
            init_mat,
            columns=node_names,
            index=node_names
        )
        
        st.write("Edit the adjacency matrix (0 means no edge, 1 means single undirected edge):")
        edited_df = st.data_editor(
            df,
            use_container_width=True,
            hide_index=False,
            key="matrix_input_exp9"
        )
        
        mat = edited_df.to_numpy()
        nodes = node_names
        edges = []
        for i in range(num_vertices):
            for j in range(i+1, num_vertices):
                if mat[i][j] != 0:
                    edges.append((node_names[i], node_names[j]))
                    
        # Compute layout positions
        g_temp = nx.Graph(edges)
        pos = nx.spring_layout(g_temp, seed=42) if len(edges) > 0 else {n: (0, 0) for n in nodes}

    if not edges:
        st.warning("Please define some edges by entering non-zero weights in the matrix.")
        return

    # Check Eulerian
    if version == "With NetworkX":
        G = nx.Graph(edges)
        is_eulerian = nx.is_eulerian(G)
        msg = "Graph is Eulerian" if is_eulerian else "Graph degrees are not all even or it is disconnected"
    else:
        is_eulerian, msg = check_eulerian_scratch(nodes, edges)

    st.write(f"**Vertices:** {len(nodes)} | **Edges:** {len(edges)}")
    
    if not is_eulerian:
        st.error(f"❌ **NOT EULERIAN:** {msg}")
        # Draw original graph anyway
        fig, ax = plt.subplots(figsize=(6, 5))
        if version == "With NetworkX":
            draw_graph_eulerian(ax, nx.Graph(edges), pos, [], "Original Graph (No Eulerian Circuit)")
        else:
            draw_graph_eulerian_manual(ax, nodes, edges, pos, [], "Original Graph (No Eulerian Circuit)")
        st.pyplot(fig)
        return
        
    st.success("✅ **EULERIAN GRAPH!** Eulerian Circuit found.")
    
    # Solve circuit
    if version == "With NetworkX":
        G = nx.Graph(edges)
        circuit = list(nx.eulerian_circuit(G))
        # circuit is a list of tuples, e.g. [('A', 'E'), ('E', 'D'), ...]
    else:
        circuit_nodes = get_eulerian_circuit_scratch(nodes, edges)
        circuit = [(circuit_nodes[i], circuit_nodes[i+1]) for i in range(len(circuit_nodes)-1)]

    # Print route
    route_str = " ➔ ".join([u for u, v in circuit] + [circuit[-1][1]])
    st.write("**Eulerian Circuit Route:**")
    st.code(route_str)

    # Plotting
    fig, ax = plt.subplots(figsize=(7, 6))
    if version == "With NetworkX":
        draw_graph_eulerian(ax, G, pos, circuit, "Eulerian Circuit")
    else:
        draw_graph_eulerian_manual(ax, nodes, edges, pos, circuit, "Eulerian Circuit")
        
    st.pyplot(fig)
    plt.clf()

def run_default():
    print("Running default Eulerian Circuit finder on the 6-vertex Eulerian graph...")
    G = nx.Graph()
    G.add_edges_from(DEFAULT_EDGES_9)
    
    if nx.is_eulerian(G):
        circuit = list(nx.eulerian_circuit(G))
        path = [circuit[0][0]] + [v for u, v in circuit]
        print("Eulerian Circuit Found: YES")
        print("Circuit Path:", " -> ".join(path))
        
        # Plotting original and circuit side-by-side
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        draw_graph_eulerian(axes[0], G, DEFAULT_POS_9, [], "Original Graph")
        draw_graph_eulerian(axes[1], G, DEFAULT_POS_9, circuit, "Eulerian Circuit Traversal")
        plt.tight_layout()
        plt.show()
        plt.clf()
    else:
        print("Eulerian Circuit Found: NO")
