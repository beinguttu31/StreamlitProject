import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np

# Set up page configurations for this specific tab
st.set_page_config(page_title="Experiment 1", page_icon="📊", layout="wide")

st.title("Experiment No. 1")
st.caption("Date of Execution: 03 / 02 / 2026")

# Organise your content into clean horizontal tabs
tab1, tab2, tab3 = st.tabs(["📚 Theory & Aim", "💻 Program Code", "🚀 Live Output & Execution"])

with tab1:
    st.header("Aim")
    st.write("Implement basic graph such as Null graph, complete graph, wheel graph, path graph, complete bipartite graph, cycle graph.")
    
    st.header("Theory")
    st.write("""
    A Null Graph is a graph that contains vertices but no edges between them. In this type of graph, all vertices are isolated, meaning none of them are connected to each other. If a null graph has n vertices, it will have zero edges, and the degree of every vertex will be zero. It is usually denoted as Nₙ and represents a completely disconnected structure.
A Complete Graph is a simple graph in which every pair of distinct vertices is connected by a unique edge. This means each vertex is connected to all other vertices in the graph. A complete graph with n vertices is denoted by Complete graph Kₙ and contains n(n−1)/2 edges. The degree of each vertex in a complete graph is n−1. It represents a fully connected network.
A Wheel Graph is formed by connecting a single central vertex to all vertices of a cycle graph. In other words, it consists of a cycle with an additional vertex (called the hub) that is connected to every vertex of the cycle. A wheel graph with n vertices is denoted by Wheel graph Wₙ. It looks like a wheel with spokes, where the outer cycle forms the rim and the central vertex forms the hub.
A Path Graph is a graph in which vertices are arranged in a straight line, and each vertex is connected only to its immediate next vertex. It is a simple graph with no cycles. A path graph with n vertices is denoted by Path graph Pₙ and contains n−1 edges. The two end vertices have degree 1, while all other vertices have degree 2.
A Complete Bipartite Graph is a bipartite graph in which the vertex set is divided into two disjoint sets, and every vertex of one set is connected to every vertex of the other set. However, there are no edges between vertices within the same set. It is denoted by Complete bipartite graph Kₘ,ₙ, where m and n represent the number of vertices in the two sets. It contains m×n edges.
A Cycle Graph is a graph in which vertices are connected in a closed chain, forming a single cycle. Each vertex is connected to exactly two other vertices. A cycle graph with n vertices is denoted by Cycle graph Cₙ and contains n edges. Every vertex in a cycle graph has degree 2, and it forms a closed loop structure. 
In this program, functions from both Matplotlib and NetworkX are used to create and visualize different types of graphs. From Matplotlib, the function plt.subplots() is used to create a figure with multiple subplots arranged in a 2×3 grid so that six graphs can be displayed at once. The function plt.tight_layout() adjusts the spacing between the subplots to prevent overlapping of titles and graphs, while plt.show() is used to display the final output window. Inside each subplot, ax.set_title() sets the title of the graph, and ax.axis('off') removes the axis lines and ticks to give a clean graph-theory style representation.
From NetworkX, several graph-creation functions are used. The function nx.empty_graph(n) creates a null graph with only vertices and no edges. The function nx.complete_graph(n) generates a complete graph in which every pair of vertices is connected. The nx.path_graph(n) function creates a path graph where vertices are connected in a straight line. The function nx.complete_bipartite_graph(m, n) constructs a complete bipartite graph with two disjoint vertex sets where each vertex of one set is connected to every vertex of the other set. The nx.cycle_graph(n) function forms a cycle graph in which vertices form a closed loop, and nx.wheel_graph(n) creates a wheel graph consisting of a central vertex connected to all vertices of a cycle. For visualization, the function nx.draw() is used to draw the graph with specified node size, color, edge color, labels, and axis. Layout functions such as nx.spring_layout() automatically position nodes using a force-directed algorithm, while nx.bipartite_layout() arranges bipartite graphs into two separate layers. Additionally, NumPy functions like np.linspace(), np.cos(), and np.sin() are used to manually calculate circular positions for nodes in certain graphs. Together, these functions help in creating, positioning, and displaying various graph structures clearly.
    """)

with tab2:
    st.header("Program Source Code")
    
    # You can showcase both versions using a selectbox selection container
    code_version = st.selectbox("Select Code Framework Style to View:", ["With NetworkX Framework", "Without NetworkX Framework"])
    
    if code_version == "With NetworkX Framework":
        # Paste your raw NetworkX script inside these three single quotes
                    networkx_code = '''import matplotlib.pyplot as plt
            import networkx as nx
            import numpy as np
            def draw_graph(G, title, ax, pos=None):
            if pos is None:
            pos = nx.spring_layout(G, seed=42)
            nx.draw(G, pos, with_labels=True, node_size=600, node_color='skyblue', edge_color='black', ax=ax)
            ax.set_title(title)
            ax.axis('off')
            def circle_positions(n):
            angles = np.linspace(0, 2*np.pi, n, endpoint=False)
            return {i: (np.cos(angles[i]), np.sin(angles[i])) for i in range(n)}
            def wheel_positions(n):
            pos = {}
            center = 0 # center node
            pos[center] = (0, 0)
            # outer nodes
            angles = np.linspace(0, 2*np.pi, n-1, endpoint=False)
            for i, ang in enumerate(angles, start=1):
            pos[i] = (np.cos(ang), np.sin(ang))
            return pos
            def create_graph(graph_type):
            if graph_type == "N5":
            return nx.empty_graph(5)
            elif graph_type == "K6":
            return nx.complete_graph(6)
            elif graph_type == "P5":
            return nx.path_graph(5)
            elif graph_type == "K3,4":
            return nx.complete_bipartite_graph(3, 4)
            elif graph_type == "C8":
            return nx.cycle_graph(8)
            elif graph_type == "W6":
            return nx.wheel_graph(6)
            else:
            raise ValueError("Unknown graph type")
            def main():
            graphs = ["N5", "K6", "P5", "K3,4", "C8", "W6"]
            # Create a 2x3 grid of subplots
            fig, axes = plt.subplots(2, 3, figsize=(15, 10))
            for ax, g in zip(axes.flatten(), graphs):
            G = create_graph(g)
            if g == "W6":
            pos = wheel_positions(len(G.nodes()))
            elif g in ["N5", "K6", "C8", "P5"]:
            pos = circle_positions(len(G.nodes()))
            elif g == "K3,4":
            pos = nx.bipartite_layout(G, nodes=range(3))
            else:
            pos = None
            draw_graph(G, g, ax, pos)
            plt.tight_layout()
            plt.show()
            if __name__ == "__main__":
            main()

        '''
        st.code(networkx_code, language='python')
    else:
        # Paste your raw non-NetworkX script inside these three single quotes
                    pure_code = '''import matplotlib.pyplot as plt
            import numpy as np
            def draw_graph(nodes, edges, title, ax, pos):
                for (u, v) in edges:
                    x = [pos[u][0], pos[v][0]]
                    y = [pos[u][1], pos[v][1]]
                    ax.plot(x, y, color='black')
                x = [pos[n][0] for n in nodes]
                y = [pos[n][1] for n in nodes]
                ax.scatter(x, y, s=600, color='skyblue', edgecolors='black')
                for n in nodes:
                    ax.text(pos[n][0], pos[n][1], str(n),
                            ha='center', va='center')
                ax.set_title(title)
                ax.axis('off')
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
            def create_graph(graph_type):
                nodes = []
                edges = []
                if graph_type == "N5":
                    nodes = list(range(5))
                elif graph_type == "K6":
                    nodes = list(range(6))
                    for i in nodes:
                        for j in nodes:
                            if i < j:
                                edges.append((i, j))
                elif graph_type == "P5":
                    nodes = list(range(5))
                    for i in range(4):
                        edges.append((i, i+1))
                elif graph_type == "K3,4":
                    nodes = list(range(7))
                    for i in range(3):
                        for j in range(3, 7):
                            edges.append((i, j))
                elif graph_type == "C8":
                    nodes = list(range(8))
                    for i in range(8):
                        edges.append((i, (i+1) % 8))
                elif graph_type == "W6":
                    nodes = list(range(6))
                    for i in range(1, 6):
                        edges.append((0, i)) 
                    for i in range(1, 6):
                        edges.append((i, 1 + (i % 5)))
                else:
                    raise ValueError("Unknown graph type")
                return nodes, edges
            def main():
                graphs = ["N5", "K6", "P5", "K3,4", "C8", "W6"]
                fig, axes = plt.subplots(2, 3, figsize=(15, 10))
                for ax, g in zip(axes.flatten(), graphs):
                    nodes, edges = create_graph(g)
                    if g == "W6":
                        pos = wheel_positions(len(nodes))
                    elif g == "K3,4":
                        pos = bipartite_positions(3, 4)
                    else:
                        pos = circle_positions(len(nodes))
                    draw_graph(nodes, edges, g, ax, pos)
                plt.tight_layout()
                plt.show()
            if __name__ == "__main__":
                main()

        '''
        st.code(pure_code, language='python')

with tab3:
    st.header("Interactive Parameters & Live Graphics")
    
    # Use interactive widgets here to capture immediate user configurations
    v_count = st.slider("Select number of nodes dynamically:", min_value=3, max_value=12, value=5)
    
    # Generate live processing visualizations dynamically
    G = nx.complete_graph(v_count)
    fig, ax = plt.subplots(figsize=(6, 4))
    nx.draw(G, nx.circular_layout(G), with_labels=True, node_color='skyblue', edge_color='gray', node_size=600)
    
    # Display the active rendering figure dynamically inside the web app panel
    st.pyplot(fig)
    
    st.success("Conclusion: Basic graph such as Null graph, complete graph, wheel graph, path graph, complete bipartite graph, cycle graph were successfully implemented.")