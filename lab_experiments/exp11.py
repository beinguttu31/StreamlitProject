import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import PathPatch
from matplotlib.path import Path
import networkx as nx
import pandas as pd
import numpy as np

# Helper functions for Sudoku graph coloring
def vertex(row, col):
    return row * 4 + col + 1

def build_sudoku_graph():
    G = nx.Graph()
    G.add_nodes_from(range(1, 17))
    
    # Rows, columns, boxes edges
    for row in range(4):
        for col1 in range(4):
            for col2 in range(col1 + 1, 4):
                G.add_edge(vertex(row, col1), vertex(row, col2))
                
    for col in range(4):
        for row1 in range(4):
            for row2 in range(row1 + 1, 4):
                G.add_edge(vertex(row1, col), vertex(row2, col))
                
    for box_row in range(2):
        for box_col in range(2):
            cells = []
            for r in range(box_row * 2, box_row * 2 + 2):
                for c in range(box_col * 2, box_col * 2 + 2):
                    cells.append(vertex(r, c))
            for i in range(len(cells)):
                for j in range(i + 1, len(cells)):
                    G.add_edge(cells[i], cells[j])
    return G

def greedy_coloring_scratch(nodes, edges):
    # build adjacency
    adj = {n: set() for n in nodes}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
        
    coloring = {}
    # order nodes (standard sorted)
    sorted_nodes = sorted(nodes)
    
    for u in sorted_nodes:
        # find colors of neighbors
        neighbor_colors = {coloring[v] for v in adj[u] if v in coloring}
        
        # find smallest available color index
        color = 0
        while color in neighbor_colors:
            color += 1
        coloring[u] = color
        
    return coloring

def run():
    st.markdown("#### Live Greedy Graph Coloring Simulator")
    
    version = st.selectbox(
        "Choose Coloring Method:",
        ["With NetworkX", "Without NetworkX"],
        key="exp11_version"
    )
    
    app_type = st.radio(
        "Select Application Mode:",
        ["Standard Graph Coloring (Interactive Matrix)", "4x4 Sudoku Graph Coloring (From Manual)"],
        key="exp11_app_type"
    )
    
    if app_type == "Standard Graph Coloring (Interactive Matrix)":
        num_vertices = st.slider("Number of Vertices:", 3, 8, 5, key="exp11_vertices")
        node_names = [f"V{i+1}" for i in range(num_vertices)]
        
        # Default connected cycle + some edges
        init_mat = np.zeros((num_vertices, num_vertices), dtype=int)
        for i in range(num_vertices):
            init_mat[i][(i+1)%num_vertices] = 1
            init_mat[(i+1)%num_vertices][i] = 1
        # add diagonal edge to force 3 colors
        if num_vertices >= 4:
            init_mat[0][2] = 1
            init_mat[2][0] = 1
            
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
            key="matrix_input_exp11"
        )
        
        mat = edited_df.to_numpy()
        nodes = node_names
        edges = []
        for i in range(num_vertices):
            for j in range(i+1, num_vertices):
                if mat[i][j] != 0:
                    edges.append((node_names[i], node_names[j]))
                    
        if not edges:
            st.warning("Please define some edges.")
            return
            
        # Coloring
        if version == "With NetworkX":
            G = nx.Graph(edges)
            coloring = nx.coloring.greedy_color(G, strategy="largest_first")
        else:
            coloring = greedy_coloring_scratch(nodes, edges)
            
        # Render coloring results
        num_colors = len(set(coloring.values()))
        st.success(f"✅ Coloring Complete! Chromatic Number (greedy estimate) = **{num_colors}**")
        
        # Define color map
        colors_palette = ["#D94F4F", "#4DB86B", "#4A90D9", "#E6C13D", "#9C27B0", "#FF9800", "#00BCD4", "#795548"]
        node_colors = [colors_palette[coloring[n] % len(colors_palette)] for n in nodes]
        
        # Plot
        fig, ax = plt.subplots(figsize=(6, 5))
        G_temp = nx.Graph(edges)
        pos = nx.spring_layout(G_temp, seed=42)
        nx.draw(G_temp, pos, with_labels=True, node_color=node_colors, node_size=800, edge_color="gray", ax=ax)
        ax.axis('off')
        st.pyplot(fig)
        plt.clf()
        
    else:
        # Sudoku graph coloring
        st.write("Solving a 4x4 Sudoku board using greedy graph coloring. Rows, columns, and 2x2 boxes form cliques of size 4.")
        
        # Build graph
        G = build_sudoku_graph()
        nodes = list(G.nodes())
        edges = list(G.edges())
        
        if version == "With NetworkX":
            coloring = nx.coloring.greedy_color(G, strategy="independent_set")
        else:
            # without networkx
            coloring = greedy_coloring_scratch(nodes, edges)
            
        num_colors = len(set(coloring.values()))
        st.success(f"✅ Sudoku Solved! Unique numbers (colors) used: **{num_colors}**")
        
        # Convert coloring to Sudoku board grid
        solved_board = [[0]*4 for _ in range(4)]
        for row in range(4):
            for col in range(4):
                v = vertex(row, col)
                # Assign number (color + 1)
                solved_board[row][col] = coloring.get(v, 0) + 1
                
        st.write("**Solved Sudoku Board Grid:**")
        st.table(pd.DataFrame(solved_board, columns=["Col 1", "Col 2", "Col 3", "Col 4"], index=["Row 1", "Row 2", "Row 3", "Row 4"]))
        
        # Plotting the curved Sudoku graph connections (similar to manual)
        pos = {}
        for row in range(4):
            for col in range(4):
                v = vertex(row, col)
                pos[v] = (col * 3.0, (3 - row) * 3.0)
                
        fig, ax = plt.subplots(figsize=(10, 9))
        ax.set_facecolor("#F8F8F8")
        fig.patch.set_facecolor("#F8F8F8")
        
        color_hex = {0: "#D94F4F", 1: "#4DB86B", 2: "#4A90D9", 3: "#E6C13D"}
        node_colors = [color_hex[coloring[n] % 4] for n in sorted(G.nodes())]
        
        # Draw base graph
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=1200, edgecolors="#333333", ax=ax)
        
        # Draw edges categorized by row, column, box with curved lines
        row_edges_set = set()
        for row in range(4):
            for col1 in range(4):
                for col2 in range(col1 + 1, 4):
                    row_edges_set.add(frozenset([vertex(row, col1), vertex(row, col2)]))
                    
        col_edges_set = set()
        for col in range(4):
            for row1 in range(4):
                for row2 in range(row1 + 1, 4):
                    col_edges_set.add(frozenset([vertex(row1, col), vertex(row2, col)]))
                    
        sub_edges_set = set()
        for box_row in range(2):
            for box_col in range(2):
                cells = [vertex(r, c) for r in range(box_row * 2, box_row * 2 + 2) for c in range(box_col * 2, box_col * 2 + 2)]
                for i in range(len(cells)):
                    for j in range(i + 1, len(cells)):
                        sub_edges_set.add(frozenset([cells[i], cells[j]]))
                        
        col_only = col_edges_set - row_edges_set
        sub_only = sub_edges_set - row_edges_set - col_edges_set
        
        def to_tuples(edge_set):
            return [tuple(sorted(e)) for e in sorted(edge_set)]
            
        row_edge_list = to_tuples(row_edges_set)
        col_edge_list = to_tuples(col_only)
        sub_edge_list = to_tuples(sub_only)
        
        def assign_curvatures(edge_list, base_rad):
            res = []
            for i, e in enumerate(edge_list):
                sign = 1 if i % 2 == 0 else -1
                res.append((e, sign * base_rad))
            return res
            
        row_curved = assign_curvatures(row_edge_list, 0.15)
        col_curved = assign_curvatures(col_edge_list, 0.15)
        sub_curved = assign_curvatures(sub_edge_list, 0.25)
        
        for (u, v), rad in row_curved:
            nx.draw_networkx_edges(G, pos, edgelist=[(u, v)], edge_color="#888888", width=1.0, connectionstyle=f"arc3,rad={rad}", ax=ax)
        for (u, v), rad in col_curved:
            nx.draw_networkx_edges(G, pos, edgelist=[(u, v)], edge_color="#5599CC", width=1.0, connectionstyle=f"arc3,rad={rad}", ax=ax)
        for (u, v), rad in sub_curved:
            nx.draw_networkx_edges(G, pos, edgelist=[(u, v)], edge_color="#CC7733", width=1.0, connectionstyle=f"arc3,rad={rad}", ax=ax)
            
        # Draw node labels representing solved Sudoku values
        value_labels = {v: str(solved_board[(v - 1)//4][(v - 1)%4]) for v in G.nodes()}
        nx.draw_networkx_labels(G, pos, labels=value_labels, font_size=12, font_color="white", font_weight="bold", ax=ax)
        
        # Draw small offset labels representing vertex numbers
        offset_pos = {v: (pos[v][0], pos[v][1] + 0.45) for v in G.nodes()}
        vertex_labels = {v: str(v) for v in G.nodes()}
        nx.draw_networkx_labels(G, offset_pos, labels=vertex_labels, font_size=7, font_color="#333333", ax=ax)
        
        ax.set_ylim(-1.5, 9.5)
        legend_patches = [
            mpatches.Patch(color="#D94F4F", label="Red ➔ Value 1"),
            mpatches.Patch(color="#4DB86B", label="Green ➔ Value 2"),
            mpatches.Patch(color="#4A90D9", label="Blue ➔ Value 3"),
            mpatches.Patch(color="#E6C13D", label="Yellow ➔ Value 4")
        ]
        ax.legend(handles=legend_patches, loc="lower center", ncol=4, title="Node Color ➔ Sudoku Value")
        ax.axis('off')
        
        st.pyplot(fig)
        plt.clf()

def run_default():
    print("Running default Greedy Graph Coloring on 4x4 Sudoku grid...")
    G = build_sudoku_graph()
    
    # We color the graph
    coloring = greedy_coloring_scratch(list(G.nodes()), list(G.edges()))
    
    # Build solved board
    solved_board = [[0]*4 for _ in range(4)]
    for row in range(4):
        for col in range(4):
            v = vertex(row, col)
            solved_board[row][col] = coloring[v] + 1
            
    print("=" * 35)
    print("   Vertex  :  Degree")
    print("=" * 35)
    for node in G.nodes():
        print(f"   {node:<8}:  {G.degree(node)}")
    print("=" * 35)
    print()
    print("=" * 35)
    print("   Vertex  :  Assigned Colour")
    print("=" * 35)
    color_names = {0: "Red", 1: "Green", 2: "Blue", 3: "Yellow"}
    for node in sorted(coloring.keys()):
        print(f"   {node:<8}:  {color_names[coloring[node]]}")
    print("=" * 35)
    print()
    print("=" * 35)
    print("   Solved Sudoku Grid")
    print("=" * 35)
    for row in solved_board:
        print("   " + "   ".join(str(v) for v in row))
    print("=" * 35)
    
    # Draw graph
    pos = {}
    for row in range(4):
        for col in range(4):
            v = vertex(row, col)
            pos[v] = (col * 3.0, (3 - row) * 3.0)
            
    fig, ax = plt.subplots(figsize=(10, 9))
    color_hex = {0: "#D94F4F", 1: "#4DB86B", 2: "#4A90D9", 3: "#E6C13D"}
    node_colors = [color_hex[coloring[n] % 4] for n in sorted(G.nodes())]
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=1200, edgecolors="#333333", ax=ax)
    
    # Draw basic edges
    nx.draw_networkx_edges(G, pos, edge_color="#888888", width=1.0, ax=ax)
    
    value_labels = {v: str(solved_board[(v - 1)//4][(v - 1)%4]) for v in G.nodes()}
    nx.draw_networkx_labels(G, pos, labels=value_labels, font_size=12, font_color="white", font_weight="bold", ax=ax)
    
    ax.axis('off')
    plt.tight_layout()
    plt.show()
    plt.clf()
