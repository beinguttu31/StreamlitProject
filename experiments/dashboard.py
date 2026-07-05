import streamlit as st
from utils.lab_data import LAB_DATA

EXPERIMENTS_INFO = [
    {"num": "1", "name": "Basic Graphs", "desc": "Null graph, complete graph, wheel graph, path graph, complete bipartite graph, cycle graph."},
    {"num": "2", "name": "Graph Isomorphism", "desc": "Verify structural equivalence between two graphs using VF2 and permutation mapping algorithms."},
    {"num": "3", "name": "Subgraphs", "desc": "Generate induced subgraphs, spanning subgraphs, spanning trees, and edge-induced subgraphs."},
    {"num": "4", "name": "Degree Sequence", "desc": "Verify graphical sequences and construct step-by-step graphs using Havel-Hakimi Algorithm."},
    {"num": "5", "name": "Line Graph", "desc": "Convert a graph into its line graph where edges represent vertices and adjacency is defined by shared endpoints."},
    {"num": "6", "name": "Kruskal MST", "desc": "Find and build the Minimum Spanning Tree of a weighted graph using Kruskal's greedy algorithm."},
    {"num": "7", "name": "Shortest Path", "desc": "Find the shortest paths between nodes in a graph using Dijkstra's algorithm step-by-step."},
    {"num": "8", "name": "Walks & Trails", "desc": "Inspect open and closed walks, trails, and paths to determine graph reachability and connectivity."},
    {"num": "9", "name": "Eulerian Circuit", "desc": "Verify Fleury's and Hierholzer's algorithms to trace Eulerian paths and circuits in a graph."},
    {"num": "10", "name": "Hamiltonian Circuit", "desc": "Identify and verify Hamiltonian paths and circuits in a graph using Dirac's and Ore's theorems."},
    {"num": "11", "name": "Greedy Vertex Colouring", "desc": "Implement greedy graph vertex coloring algorithms to determine chromatic numbers and color distributions."}
]

def navigate_to_page(page_name):
    st.session_state.sidebar_nav = page_name

def render_dashboard():
    # 3-column layout for experiment cards
    cols = st.columns(3)
    
    for i, exp in enumerate(EXPERIMENTS_INFO):
        col = cols[i % 3]
        with col:
            # HTML Card for background styling
            st.markdown(f"""
                <div class="exp-card">
                    <div class="exp-card-header">
                        <span class="exp-card-num">Exp {exp["num"]}</span>
                        <span class="exp-card-name">{exp["name"]}</span>
                    </div>
                    <div class="exp-card-desc">
                        {exp["desc"]}
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            # Button for navigation
            target_page = f"{exp['num']} {exp['name']}"
            st.button("Open Experiment &rarr;", key=f"btn_dash_{exp['num']}", use_container_width=True, on_click=navigate_to_page, args=(target_page,))
