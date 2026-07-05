import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import math
import numpy as np
import pandas as pd

# Default 6-node weighted adjacency matrix matching manual
DEFAULT_MATRIX_7 = [
    # A  B  C  D  E  F
    [ 0, 3, 5, 9, 0, 0], # A
    [ 3, 0, 3, 4, 7, 0], # B
    [ 5, 3, 0, 2, 6, 8], # C
    [ 9, 4, 2, 0, 2, 2], # D
    [ 0, 7, 6, 2, 0, 5], # E
    [ 0, 0, 8, 2, 5, 0]  # F
]

NODES_7 = ['A', 'B', 'C', 'D', 'E', 'F']

DEFAULT_POS_7 = {
    'A': (-4, 0), 'B': (-2, 2), 'C': (-2, -2),
    'D': (2, 2), 'E': (2, -2), 'F': (4, 0)
}

def dijkstra_steps_nx(G, source):
    dist = {node: float('inf') for node in G.nodes()}
    dist[source] = 0
    visited = set()
    steps = []
    visited_order = []
    
    while len(visited) < len(G.nodes()):
        # Find minimum distance unvisited node
        unvisited = {node: dist[node] for node in G.nodes() if node not in visited}
        if not unvisited or min(unvisited.values()) == float('inf'):
            break
            
        current = min(unvisited, key=unvisited.get)
        visited.add(current)
        visited_order.append(current)
        
        for neighbor in G.neighbors(current):
            if neighbor not in visited:
                weight = G[current][neighbor]['weight']
                new_dist = dist[current] + weight
                if new_dist < dist[neighbor]:
                    dist[neighbor] = new_dist
                    
        steps.append((dist.copy(), visited.copy(), visited_order.copy()))
        
    return steps, dist, visited_order

def dijkstra_steps_scratch(nodes, edges, source):
    # build adjacency dictionary
    adj = {n: {} for n in nodes}
    for u, v, w in edges:
        adj[u][v] = w
        adj[v][u] = w
        
    dist = {node: float('inf') for node in nodes}
    dist[source] = 0
    visited = set()
    steps = []
    visited_order = []
    
    while len(visited) < len(nodes):
        unvisited = {node: dist[node] for node in nodes if node not in visited}
        if not unvisited or min(unvisited.values()) == float('inf'):
            break
            
        current = min(unvisited, key=unvisited.get)
        visited.add(current)
        visited_order.append(current)
        
        for neighbor, weight in adj[current].items():
            if neighbor not in visited:
                new_dist = dist[current] + weight
                if new_dist < dist[neighbor]:
                    dist[neighbor] = new_dist
                    
        steps.append((dist.copy(), visited.copy(), visited_order.copy()))
        
    return steps, dist, visited_order

def draw_graph_step(ax, G, pos, dist, visited, visited_order, current_step_idx):
    # Nodes visited so far (up to this step index)
    visited_nodes = visited_order[:current_step_idx+1]
    
    # Node colors
    node_colors = []
    for node in G.nodes():
        if node in visited_nodes:
            node_colors.append("orange")
        else:
            node_colors.append("lightblue")
            
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, edgecolors="black", node_size=1000, ax=ax)
    nx.draw_networkx_edges(G, pos, edge_color="gray", ax=ax)
    
    # Node labels: name and distance value
    labels = {}
    for node in G.nodes():
        d_val = dist.get(node, float('inf'))
        d_str = "∞" if d_val == float('inf') else str(int(d_val))
        labels[node] = f"{node}\n{d_str}"
        
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=8, font_weight="bold", ax=ax)
    
    edge_labels = nx.get_edge_attributes(G, "weight")
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, ax=ax, font_size=7)
    
    ax.set_title(f"Step {current_step_idx + 1}", fontweight="bold")
    ax.axis("off")

def draw_graph_manual_step(ax, nodes, edges, pos, dist, visited, visited_order, current_step_idx):
    visited_nodes = visited_order[:current_step_idx+1]
    
    # Draw edges
    for u, v, w in edges:
        x = [pos[u][0], pos[v][0]]
        y = [pos[u][1], pos[v][1]]
        ax.plot(x, y, color='gray', zorder=1)
        ax.text((x[0]+x[1])/2, (y[0]+y[1])/2, str(w), color='black', fontsize=7, zorder=3)
        
    # Draw nodes
    for n in nodes:
        color = "orange" if n in visited_nodes else "lightblue"
        ax.scatter(pos[n][0], pos[n][1], s=800, color=color, edgecolors='black', zorder=2)
        d_val = dist.get(n, float('inf'))
        d_str = "∞" if d_val == float('inf') else str(int(d_val))
        ax.text(pos[n][0], pos[n][1], f"{n}\n{d_str}", ha='center', va='center', fontweight='bold', fontsize=8, zorder=3)
        
    ax.set_title(f"Step {current_step_idx + 1}", fontweight="bold")
    ax.axis('off')

def run():
    st.markdown("#### Live Dijkstra's Shortest Path Simulator")
    
    version = st.selectbox(
        "Choose Dijkstra's Version:",
        ["With NetworkX", "Without NetworkX"],
        key="exp7_version"
    )
    
    source = st.selectbox("Select Source Vertex:", NODES_7, index=0, key="exp7_source")
    
    # Editable matrix
    df = pd.DataFrame(
        DEFAULT_MATRIX_7,
        columns=NODES_7,
        index=NODES_7
    )
    
    st.write("Edit the weighted adjacency matrix (0 means no edge):")
    edited_df = st.data_editor(
        df,
        use_container_width=True,
        hide_index=False,
        key="matrix_input_exp7"
    )
    
    mat = edited_df.to_numpy()
    
    if st.button("Run Dijkstra's Algorithm", type="primary"):
        G = nx.Graph()
        for i, u in enumerate(NODES_7):
            G.add_node(u)
        edges = []
        for i in range(len(NODES_7)):
            for j in range(i+1, len(NODES_7)):
                w = mat[i][j]
                if w != 0:
                    G.add_edge(NODES_7[i], NODES_7[j], weight=w)
                    edges.append((NODES_7[i], NODES_7[j], w))
                    
        if not edges:
            st.warning("Please define some edges by entering non-zero weights.")
            return

        if version == "With NetworkX":
            steps, final_dist, visited_order = dijkstra_steps_nx(G, source)
        else:
            steps, final_dist, visited_order = dijkstra_steps_scratch(NODES_7, edges, source)

        if not steps:
            st.error("Dijkstra failed. Check connectivity.")
            return

        st.success(f"✅ Dijkstra execution complete! Shortest paths computed from source **{source}**.")
        st.write("**Visited Order:**", " ➔ ".join(visited_order))
        
        # Display distances
        dist_df = pd.DataFrame([final_dist], index=["Shortest Distance"])
        st.table(dist_df)

        # Plot step-by-step
        total = len(steps)
        cols = 3
        rows = math.ceil(total / cols)
        
        fig, axes = plt.subplots(rows, cols, figsize=(12, 4 * rows))
        axes_flat = [axes] if total == 1 else (list(axes.flat) if hasattr(axes, 'flat') else [axes])
        
        for i in range(total):
            # Pass intermediate distance dict
            curr_dist, curr_visited, curr_visited_order = steps[i]
            if version == "With NetworkX":
                draw_graph_step(axes_flat[i], G, DEFAULT_POS_7, curr_dist, curr_visited, visited_order, i)
            else:
                draw_graph_manual_step(axes_flat[i], NODES_7, edges, DEFAULT_POS_7, curr_dist, curr_visited, visited_order, i)
                
        for i in range(total, len(axes_flat)):
            axes_flat[i].axis('off')
            
        plt.tight_layout()
        st.pyplot(fig)
        plt.clf()

def run_default():
    print("Running default Dijkstra's shortest path from source node A...")
    G = nx.Graph()
    # Edges from manual
    edges = [
        ('A','B',3), ('A','C',5), ('B','C',3),
        ('B','D',4), ('C','D',2), ('C','E',6),
        ('D','E',2), ('D','F',2), ('E','F',5),
        ('A','D',9), ('C','F',8), ('B','E',7)
    ]
    G.add_weighted_edges_from(edges)
    
    steps, dist, visited_order = dijkstra_steps_nx(G, 'A')
    
    print("Visit Order:", visited_order)
    print("\nDistance Matrix (Step-wise):\n")
    print("Step\tA\tB\tC\tD\tE\tF")
    for i, (step_dist, _, _) in enumerate(steps):
        row = []
        for n in NODES_7:
            val = step_dist.get(n, float('inf'))
            row.append("∞" if val == float('inf') else str(int(val)))
        print(f"{i+1}\t" + "\t".join(row))
        
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes_flat = list(axes.flat)
    for i in range(len(steps)):
        draw_graph_step(axes_flat[i], G, DEFAULT_POS_7, steps[i][0], steps[i][1], visited_order, i)
    for i in range(len(steps), len(axes_flat)):
        axes_flat[i].axis('off')
    plt.suptitle("Dijkstra Algorithm")
    plt.tight_layout()
    plt.show()
    plt.clf()
