import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import math
import numpy as np
import pandas as pd
from utils.ui import get_adjacency_matrix_input

# DSU implementation for scratch Kruskal
class DisjointSet:
    def __init__(self, vertices):
        self.parent = {v: v for v in vertices}
        self.rank = {v: 0 for v in vertices}

    def find(self, item):
        if self.parent[item] == item:
            return item
        self.parent[item] = self.find(self.parent[item])
        return self.parent[item]

    def union(self, set1, set2):
        root1 = self.find(set1)
        root2 = self.find(set2)

        if root1 != root2:
            if self.rank[root1] > self.rank[root2]:
                self.parent[root2] = root1
            elif self.rank[root1] < self.rank[root2]:
                self.parent[root1] = root2
            else:
                self.parent[root2] = root1
                self.rank[root1] += 1
            return True
        return False

# Default connected weighted matrix for 5 vertices
DEFAULT_MATRIX = [
    [0, 2, 0, 6, 0],
    [2, 0, 3, 8, 5],
    [0, 3, 0, 0, 7],
    [6, 8, 0, 0, 9],
    [0, 5, 7, 9, 0]
]

def create_graph_from_adj(n, mat):
    G = nx.Graph()
    for i in range(n):
        G.add_node(i + 1)
    for i in range(n):
        for j in range(i + 1, n):
            val = mat[i][j]
            if val != 0:
                G.add_edge(i + 1, j + 1, weight=val)
    return G

def kruskal_steps_nx(G):
    # Sort edges
    edges = sorted(G.edges(data=True), key=lambda x: x[2]["weight"])
    mst_edges = []
    steps = []
    cost = 0
    temp = nx.Graph()
    temp.add_nodes_from(G.nodes())
    
    for u, v, d in edges:
        temp.add_edge(u, v)
        if not nx.is_forest(temp):
            temp.remove_edge(u, v)
        else:
            mst_edges.append((u, v))
            cost += d["weight"]
            steps.append((mst_edges.copy(), cost))
            
        if len(mst_edges) == len(G.nodes()) - 1:
            break
            
    return steps, cost

def kruskal_steps_scratch(nodes, edges):
    # Sort edges by weight
    sorted_edges = sorted(edges, key=lambda x: x[2])
    mst_edges = []
    steps = []
    cost = 0
    dsu = DisjointSet(nodes)
    
    for u, v, w in sorted_edges:
        if dsu.union(u, v):
            mst_edges.append((u, v))
            cost += w
            steps.append((mst_edges.copy(), cost))
            
        if len(mst_edges) == len(nodes) - 1:
            break
            
    return steps, cost

def draw_graph_step(ax, G, pos, mst_edges, step):
    nx.draw_networkx_nodes(G, pos, node_color="pink", edgecolors="black", node_size=600, ax=ax)
    nx.draw_networkx_edges(G, pos, edge_color="gray", ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=mst_edges, edge_color="red", width=3, ax=ax)
    nx.draw_networkx_labels(G, pos, font_weight="bold", ax=ax)
    
    labels = nx.get_edge_attributes(G, "weight")
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, ax=ax, font_size=8)
    ax.set_title(f"Step {step}", fontweight="bold")
    ax.axis("off")

def draw_graph_manual_step(ax, nodes, edges, pos, mst_edges, step):
    # Draw non-MST edges in gray
    for u, v, w in edges:
        if (u, v) not in mst_edges and (v, u) not in mst_edges:
            x = [pos[u][0], pos[v][0]]
            y = [pos[u][1], pos[v][1]]
            ax.plot(x, y, color='gray', linestyle='--', zorder=1)
            ax.text((x[0]+x[1])/2, (y[0]+y[1])/2, str(w), color='black', fontsize=8, zorder=3)
            
    # Draw MST edges in red
    for u, v in mst_edges:
        # Find weight
        w = 0
        for x, y, weight in edges:
            if (x == u and y == v) or (x == v and y == u):
                w = weight
                break
        x = [pos[u][0], pos[v][0]]
        y = [pos[u][1], pos[v][1]]
        ax.plot(x, y, color='red', linewidth=3, zorder=2)
        ax.text((x[0]+x[1])/2, (y[0]+y[1])/2, str(w), color='red', fontweight='bold', fontsize=8, zorder=3)
        
    # Draw nodes
    for n in nodes:
        ax.scatter(pos[n][0], pos[n][1], s=600, color='pink', edgecolors='black', zorder=4)
        ax.text(pos[n][0], pos[n][1], str(n), ha='center', va='center', fontweight='bold', zorder=5)
        
    ax.set_title(f"Step {step}", fontweight="bold")
    ax.axis('off')

def run():
    st.markdown("#### Live Kruskal's MST Visualizer")
    
    version = st.selectbox(
        "Choose Kruskal's Version:",
        ["With NetworkX", "Without NetworkX"],
        key="exp6_version"
    )
    
    num_vertices = st.slider("Select Number of Vertices:", 3, 8, 5, key="exp6_vertices")
    
    # Initialize editable dataframe with DEFAULT_MATRIX if size matches
    node_names = [f"V{i+1}" for i in range(num_vertices)]
    
    if num_vertices == 5:
        init_mat = DEFAULT_MATRIX
    else:
        init_mat = np.zeros((num_vertices, num_vertices), dtype=int)
        
    df = pd.DataFrame(
        init_mat,
        columns=node_names,
        index=node_names
    )
    
    st.write("Edit the weighted adjacency matrix below (0 means no edge):")
    edited_df = st.data_editor(
        df,
        use_container_width=True,
        hide_index=False,
        key=f"matrix_input_exp6_{num_vertices}"
    )
    
    mat = edited_df.to_numpy()
    
    if st.button("Run Kruskal's Algorithm", type="primary"):
        G = create_graph_from_adj(num_vertices, mat)
        
        # Check connectivity
        if not nx.is_connected(G):
            st.error("❌ The graph is disconnected! Kruskal's algorithm requires a connected graph to form a spanning tree.")
            # Let's still try to show forest steps
            
        nodes = list(range(1, num_vertices + 1))
        edges = []
        for i in range(num_vertices):
            for j in range(i+1, num_vertices):
                w = mat[i][j]
                if w != 0:
                    edges.append((i+1, j+1, w))
                    
        if not edges:
            st.warning("Please define some edges by entering non-zero weights.")
            return

        if version == "With NetworkX":
            steps, cost = kruskal_steps_nx(G)
        else:
            steps, cost = kruskal_steps_scratch(nodes, edges)

        if not steps:
            st.error("No edges could be added to MST.")
            return

        st.success(f"✅ Spanning Tree generated successfully! Total MST Cost: **{cost}**")
        
        # Plotting step-by-step
        pos = nx.circular_layout(G)
        total = len(steps)
        cols = 3
        rows = math.ceil(total / cols)
        
        fig, axes = plt.subplots(rows, cols, figsize=(12, 4 * rows))
        axes_flat = [axes] if total == 1 else (list(axes.flat) if hasattr(axes, 'flat') else [axes])
        
        for i in range(total):
            if version == "With NetworkX":
                draw_graph_step(axes_flat[i], G, pos, steps[i][0], i + 1)
            else:
                draw_graph_manual_step(axes_flat[i], nodes, edges, pos, steps[i][0], i + 1)
                
        for i in range(total, len(axes_flat)):
            axes_flat[i].axis('off')
            
        plt.tight_layout()
        st.pyplot(fig)
        plt.clf()

def run_default():
    print("Running default Kruskal's MST algorithm on a 5-vertex graph...")
    print("Default Adjacency Matrix:")
    for row in DEFAULT_MATRIX:
        print("  ", row)
        
    G = create_graph_from_adj(5, DEFAULT_MATRIX)
    steps, cost = kruskal_steps_nx(G)
    
    print("\nSteps of Kruskal MST (Edges added):")
    for idx, (edges_mst, partial_cost) in enumerate(steps):
        print(f"  Step {idx+1}: Added edges {edges_mst}, partial cost = {partial_cost}")
    print("Total MST cost =", cost)

    # Plotting
    pos = nx.circular_layout(G)
    total = len(steps)
    cols = 3
    rows = math.ceil(total / cols)
    
    fig, axes = plt.subplots(rows, cols, figsize=(12, 8))
    axes_flat = list(axes.flat)
    for i in range(total):
        draw_graph_step(axes_flat[i], G, pos, steps[i][0], i + 1)
    for i in range(total, len(axes_flat)):
        axes_flat[i].axis('off')
    plt.suptitle("Kruskal's MST steps")
    plt.tight_layout()
    plt.show()
    plt.clf()
