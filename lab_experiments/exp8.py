import streamlit as st
import matplotlib.pyplot as plt
import networkx as nx

# Default Graph from manual's walk, trail, path sequences
# Let's define a graph where those sequences are valid walks
DEFAULT_EDGES_8 = [
    ('A','B'), ('B','C'), ('C','D'), ('D','E'), ('E','A'),
    ('D','F'), ('F','A'), ('E','F'), ('A','D')
]

DEFAULT_POS_8 = {
    'A': (-2, 2),
    'B': (2, 2),
    'C': (3, -1),
    'D': (0, -2),
    'E': (-3, -1),
    'F': (0, 0)
}

def path_to_edges(path):
    return [(path[i], path[i+1]) for i in range(len(path)-1)]

def check_sequence_properties(nodes, edges, seq):
    if len(seq) < 2:
        return False, "Sequence must contain at least 2 vertices.", False, False, False

    # Check if consecutive vertices are connected
    edge_set = set()
    for u, v in edges:
        edge_set.add((u, v))
        edge_set.add((v, u))
        
    is_walk = True
    traversed_edges = []
    
    for i in range(len(seq)-1):
        u = seq[i]
        v = seq[i+1]
        if (u, v) not in edge_set:
            is_walk = False
            return False, f"Not a Walk: No edge exists between {u} and {v}.", False, False, False
        traversed_edges.append((min(u, v), max(u, v)))
        
    is_closed = (seq[0] == seq[-1])
    
    # Check Trail: no repeated edges
    is_trail = len(traversed_edges) == len(set(traversed_edges))
    
    # Check Path: no repeated vertices
    # If closed, first and last can repeat.
    if is_closed:
        middle_vertices = seq[:-1]
        is_path = len(middle_vertices) == len(set(middle_vertices))
    else:
        is_path = len(seq) == len(set(seq))
        
    return is_walk, "Valid Walk", is_trail, is_path, is_closed

def draw_graph_ref(ax, G, pos, path, title):
    nx.draw(G, pos, with_labels=True, node_color='skyblue', node_size=800, edge_color='gray', ax=ax)
    if path:
        path_edges = path_to_edges(path)
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='red', width=3, ax=ax)
    ax.set_title(title, fontweight="bold")
    ax.axis('off')

def draw_graph_manual_ref(ax, nodes, edges, pos, path, title):
    # Draw original edges
    for u, v in edges:
        x = [pos[u][0], pos[v][0]]
        y = [pos[u][1], pos[v][1]]
        ax.plot(x, y, color='gray', zorder=1)
        
    # Draw traversed edges in red
    if path:
        path_edges = path_to_edges(path)
        for u, v in path_edges:
            x = [pos[u][0], pos[v][0]]
            y = [pos[u][1], pos[v][1]]
            ax.plot(x, y, color='red', linewidth=3, zorder=2)
            
    # Draw nodes
    for n in nodes:
        ax.scatter(pos[n][0], pos[n][1], s=600, color='skyblue', edgecolors='black', zorder=3)
        ax.text(pos[n][0], pos[n][1], str(n), ha='center', va='center', fontweight='bold')
        
    ax.set_title(title, fontweight="bold")
    ax.axis('off')

def run():
    st.markdown("#### Live Walk, Trail & Path Checker")
    
    version = st.selectbox(
        "Choose Layout Library:",
        ["With NetworkX", "Without NetworkX"],
        key="exp8_version"
    )
    
    st.write("Using the default Graph with vertices: A, B, C, D, E, F")
    
    seq_input = st.text_input(
        "Enter Vertex Sequence (separated by space, e.g., `A B C D E A`):",
        "A B C D E A",
        key="exp8_seq"
    )
    
    seq = [x.strip().upper() for x in seq_input.strip().split() if x.strip()]
    
    # Validation
    nodes = list(DEFAULT_POS_8.keys())
    # check nodes exist
    for n in seq:
        if n not in nodes:
            st.error(f"❌ Vertex `{n}` does not exist in the graph.")
            return
            
    if not seq:
        st.warning("Please enter a vertex sequence.")
        return

    is_walk, msg, is_trail, is_path, is_closed = check_sequence_properties(nodes, DEFAULT_EDGES_8, seq)
    
    # Results
    st.write(f"**Your Sequence:** {' ➔ '.join(seq)}")
    
    if not is_walk:
        st.error(f"❌ {msg}")
    else:
        st.success("✅ Valid Walk!")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Walk Type:", "Closed" if is_closed else "Open")
        with col2:
            st.metric("Is a Trail? (No repeated edges):", "YES" if is_trail else "NO")
        with col3:
            st.metric("Is a Path? (No repeated nodes):", "YES" if is_path else "NO")
            
    # Draw
    fig, ax = plt.subplots(figsize=(6, 5))
    if version == "With NetworkX":
        G = nx.Graph(DEFAULT_EDGES_8)
        draw_graph_ref(ax, G, DEFAULT_POS_8, seq if is_walk else [], "Graph Path Representation")
    else:
        draw_graph_manual_ref(ax, nodes, DEFAULT_EDGES_8, DEFAULT_POS_8, seq if is_walk else [], "Graph Path Representation")
        
    st.pyplot(fig)
    plt.clf()

def run_default():
    print("Running default Walks, Trails and Paths generation...")
    # Generate subplots for 4 cases: Original Graph, Closed Walk, Closed Trail, Closed Path
    G = nx.Graph(DEFAULT_EDGES_8)
    
    closed_walk = ['A', 'B', 'C', 'D', 'F', 'D', 'E', 'A']
    closed_trail = ['A', 'B', 'C', 'D', 'F', 'A', 'D', 'E', 'A']
    closed_path = ['A', 'B', 'C', 'D', 'E', 'A']
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    draw_graph_ref(axes[0, 0], G, DEFAULT_POS_8, [], "Original Graph")
    draw_graph_ref(axes[0, 1], G, DEFAULT_POS_8, closed_walk, "Closed Walk\n(A➔B➔C➔D➔F➔D➔E➔A)")
    draw_graph_ref(axes[1, 0], G, DEFAULT_POS_8, closed_trail, "Closed Trail\n(A➔B➔C➔D➔F➔A➔D➔E➔A)")
    draw_graph_ref(axes[1, 1], G, DEFAULT_POS_8, closed_path, "Closed Path / Cycle\n(A➔B➔C➔D➔E➔A)")
    
    print("Closed Walk properties:")
    print("  Sequence:", closed_walk)
    print("  Is Walk:", True, "Is Trail:", False, "Is Path:", False)
    print("Closed Trail properties:")
    print("  Sequence:", closed_trail)
    print("  Is Walk:", True, "Is Trail:", True, "Is Path:", False)
    print("Closed Path properties:")
    print("  Sequence:", closed_path)
    print("  Is Walk:", True, "Is Trail:", True, "Is Path:", True)
    
    plt.tight_layout()
    plt.show()
    plt.clf()
