import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx
import math
import textwrap

def is_graphical_scratch(seq):
    seq = sorted(seq, reverse=True)
    while seq:
        if seq[0] < 0:
            return False
        d = seq.pop(0)
        if d > len(seq):
            return False
        for i in range(d):
            seq[i] -= 1
        seq = sorted(seq, reverse=True)
    return True

def make_graph_nx(seq):
    names = [f"V{i+1}" for i in range(len(seq))]
    G = nx.Graph()
    G.add_nodes_from(names)
    data = [[names[i], seq[i]] for i in range(len(seq))]
    steps = [[G.copy(), seq.copy()]]
    
    while True:
        data.sort(key=lambda x: x[1], reverse=True)
        # Check if all degrees are 0
        if all(x[1] == 0 for x in data):
            break
            
        u, d = data[0][0], data[0][1]
        if d > len(data) - 1:
            return None, None
            
        # Connect to next d nodes
        for i in range(1, d + 1):
            v, deg = data[i][0], data[i][1]
            if deg <= 0:
                return None, None
            G.add_edge(u, v)
            data[i][1] = deg - 1
            
        data[0][1] = 0
        current_deg_seq = [0] * len(seq)
        # Map back to original order
        for name, deg in data:
            idx = int(name.replace("V", "")) - 1
            current_deg_seq[idx] = deg
        steps.append([G.copy(), current_deg_seq])
        
    return G, steps

def make_graph_scratch(seq):
    n = len(seq)
    degree_list = [(i, seq[i]) for i in range(n)]
    edges = []
    graphs = [[[], seq.copy()]]
    
    while True:
        degree_list.sort(key=lambda x: x[1], reverse=True)
        if all(x[1] == 0 for x in degree_list):
            break
            
        u, d = degree_list.pop(0)
        if d > len(degree_list):
            return None, None
            
        for i in range(d):
            v, deg = degree_list[i]
            edges.append((u, v))
            degree_list[i] = (v, deg - 1)
            
        # Save remaining degree sequence in original index order
        # map back
        curr_deg = [0] * n
        curr_deg[u] = 0
        for v, deg in degree_list:
            curr_deg[v] = deg
        graphs.append([edges.copy(), curr_deg])
        
    return list(range(n)), edges, graphs

def draw_one_nx(ax, G, pos, step, rem):
    nx.draw_networkx_nodes(G, pos, node_color="pink", edgecolors="black", node_size=800, ax=ax)
    nx.draw_networkx_edges(G, pos, edge_color="black", ax=ax)
    nx.draw_networkx_labels(G, pos, font_weight="bold", ax=ax)
    seq_text = "[" + ", ".join(str(x) for x in rem) + "]"
    rem_text = textwrap.fill("Remaining sequence: " + seq_text, width=28, break_long_words=False)
    ax.set_title(f"Step {step}", fontsize=12, pad=20)
    ax.text(0.5, 1.01, rem_text, transform=ax.transAxes, ha="center", va="bottom", fontsize=8)
    ax.axis("off")

def draw_one_scratch(ax, nodes, edges, pos, step, rem):
    # Draw edges
    for (u, v) in edges:
        x = [pos[u][0], pos[v][0]]
        y = [pos[u][1], pos[v][1]]
        ax.plot(x, y, color='black')
    # Draw nodes
    for node in nodes:
        ax.scatter(pos[node][0], pos[node][1], s=800, c='pink', edgecolors='black', zorder=2)
        ax.text(pos[node][0], pos[node][1], str(node+1), ha='center', va='center', fontweight='bold', zorder=3)
        
    seq_text = "[" + ", ".join(str(x) for x in rem) + "]"
    rem_text = textwrap.fill("Remaining sequence: " + seq_text, width=28, break_long_words=False)
    ax.set_title(f"Step {step}", fontsize=12, pad=20)
    ax.text(0.5, 1.01, rem_text, transform=ax.transAxes, ha="center", va="bottom", fontsize=8)
    ax.axis("off")

def run():
    st.markdown("#### Live Havel-Hakimi Graphical Sequence Checker")
    
    version = st.selectbox(
        "Choose Havel-Hakimi Version:",
        ["With NetworkX", "Without NetworkX"],
        key="exp4_version"
    )
    
    seq_input = st.text_input(
        "Enter Degree Sequence (separated by space):", 
        "4 3 3 2 2", 
        key="exp4_seq"
    )
    
    try:
        deg_seq = list(map(int, seq_input.strip().split()))
    except ValueError:
        st.error("Please enter a valid sequence of integers.")
        return

    if not deg_seq:
        st.warning("Please enter a degree sequence.")
        return
        
    # Check if graphical
    if version == "With NetworkX":
        is_graphical = nx.is_graphical(deg_seq)
    else:
        is_graphical = is_graphical_scratch(deg_seq.copy())
        
    st.write(f"**Degree Sequence:** {deg_seq}")
    
    if not is_graphical:
        st.error("❌ The sequence is **NOT GRAPHICAL**! A simple graph cannot be formed.")
        return
        
    st.success("✅ The sequence is **GRAPHICAL**! Below is the step-by-step construction of the graph:")

    if version == "With NetworkX":
        G, steps = make_graph_nx(deg_seq.copy())
        if steps is None:
            st.error("Error in graph construction.")
            return
            
        pos = nx.circular_layout(G)
        total = len(steps)
        cols = 3
        rows = math.ceil(total / cols)
        
        fig, axes = plt.subplots(rows, cols, figsize=(12, 4 * rows))
        axes_flat = [axes] if total == 1 else (list(axes.flat) if hasattr(axes, 'flat') else [axes])
        
        for i in range(total):
            draw_one_nx(axes_flat[i], steps[i][0], pos, i, steps[i][1])
            
        for i in range(total, len(axes_flat)):
            axes_flat[i].axis('off')
            
        plt.tight_layout()
        st.pyplot(fig)
        plt.clf()
        
    else:
        # Without NetworkX
        nodes, edges, graphs = make_graph_scratch(deg_seq.copy())
        if graphs is None:
            st.error("Error in graph construction.")
            return
            
        # circular positions
        n = len(nodes)
        pos = {}
        for i in range(n):
            angle = 2 * math.pi * i / n
            pos[i] = (math.cos(angle), math.sin(angle))
            
        total = len(graphs)
        cols = 3
        rows = math.ceil(total / cols)
        
        fig, axes = plt.subplots(rows, cols, figsize=(12, 4 * rows))
        axes_flat = [axes] if total == 1 else (list(axes.flat) if hasattr(axes, 'flat') else [axes])
        
        for i in range(total):
            draw_one_scratch(axes_flat[i], nodes, graphs[i][0], pos, i, graphs[i][1])
            
        for i in range(total, len(axes_flat)):
            axes_flat[i].axis('off')
            
        plt.tight_layout()
        st.pyplot(fig)
        plt.clf()

def run_default():
    # Run the default sequence from the manual: [4, 3, 3, 2, 2]
    # We will print text and show plots
    print("Running default Havel-Hakimi step-wise construction...")
    seq = [4, 3, 3, 2, 2]
    print("Input sequence:", seq)
    
    # 1. Check with nx
    if nx.is_graphical(seq):
        print("Sequence is graphical: YES")
        G, steps = make_graph_nx(seq)
        print(f"Total construction steps: {len(steps)}")
        for idx, (g, rem) in enumerate(steps):
            print(f"  Step {idx}: Remaining degrees = {rem}, Edges added = {list(g.edges())}")
            
        # Draw steps
        pos = nx.circular_layout(G)
        fig, axes = plt.subplots(2, 3, figsize=(12, 8))
        axes_flat = list(axes.flat)
        for i in range(len(steps)):
            draw_one_nx(axes_flat[i], steps[i][0], pos, i, steps[i][1])
        for i in range(len(steps), len(axes_flat)):
            axes_flat[i].axis('off')
        plt.tight_layout()
        plt.show()
        plt.clf()
    else:
        print("Sequence is graphical: NO")
