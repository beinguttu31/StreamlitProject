import streamlit as st
import importlib
import contextlib
import io
import matplotlib.pyplot as plt
import os
from utils.lab_data import LAB_DATA

EXPERIMENT_MAP = {
    "Basic Graphs": "exp1",
    "Graph Isomorphism": "exp2",
    "Subgraphs": "exp3",
    "Degree Sequence": "exp4",
    "Line Graph": "exp5",
    "Kruskal MST": "exp6",
    "Shortest Path": "exp7",
    "Walks & Trails": "exp8",
    "Eulerian Circuit": "exp9",
    "Hamiltonian Circuit": "exp10",
    "Greedy Vertex Colouring": "exp11"
}

def mock_show(*args, **kwargs):
    """Intercepts plt.show() and natively renders the plot in Streamlit."""
    st.pyplot(plt.gcf())
    plt.clf()

def render(experiment_name):
    # Clean leading numbers/spaces (e.g., "1 Basic Graphs" -> "Basic Graphs")
    import re
    clean_name = experiment_name
    match = re.match(r"^\d+\s+(.*)$", experiment_name)
    if match:
        clean_name = match.group(1)
        
    exp_id = EXPERIMENT_MAP.get(clean_name)
    if not exp_id:
        st.error("Experiment not found in mapping.")
        return
        
    exp_num = exp_id.replace("exp", "")
    data = LAB_DATA.get(exp_num)
    
    if not data:
        st.error(f"Experiment data not found for Exp {exp_num}.")
        return

    # Load module dynamically
    try:
        module = importlib.import_module(f"lab_experiments.{exp_id}")
        importlib.reload(module)
    except Exception as e:
        st.error(f"Error loading experiment script: {e}")
        return

    # Render Title and Aim outside/above tabs
    st.markdown(f"### Experiment {exp_num}")
    st.markdown(f"""
        <div class="aim-container">
            <strong>Aim:</strong> {data["aim"]}
        </div>
    """, unsafe_allow_html=True)

    # Tabs (Cleaned without emojis)
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Theory", 
        "Algorithm", 
        "Source Code", 
        "Run Simulator", 
        "Output & Conclusion"
    ])
    
    with tab1:
        st.markdown("### Theory")
        # Format paragraph breaks cleanly
        theory_text = data["theory"].replace("\n", "\n\n")
        st.markdown(theory_text)
        
    with tab2:
        st.markdown("### Step-by-Step Algorithm")
        st.markdown(data["algorithm"])
        
    with tab3:
        st.markdown("### Reference Source Code")
        
        # Toggle between NX and Without NX if both exist
        has_nx = bool(data["code_with_nx"].strip())
        has_without_nx = bool(data["code_without_nx"].strip())
        
        if has_nx and has_without_nx:
            code_mode = st.radio(
                "Choose Implementation Version:",
                ["With NetworkX Library", "Without NetworkX Library (From Scratch)"],
                horizontal=True,
                key=f"code_mode_{exp_id}"
            )
            if "Without" in code_mode:
                st.code(data["code_without_nx"], language='python')
            else:
                st.code(data["code_with_nx"], language='python')
        elif has_nx:
            st.info("Showing standard implementation (Using NetworkX).")
            st.code(data["code_with_nx"], language='python')
        elif has_without_nx:
            st.info("Showing from-scratch implementation (Without NetworkX).")
            st.code(data["code_without_nx"], language='python')
        else:
            st.warning("No source code available in database.")
            
    with tab4:
        st.markdown("### Live Simulator")
        st.write("Configure the inputs below and click run to simulate the graph theory computations dynamically.")
        st.markdown("---")
        
        if hasattr(module, "run"):
            try:
                module.run()
            except Exception as e:
                st.error(f"Execution Error in Simulator: {e}")
                import traceback
                st.code(traceback.format_exc(), language='text')
        else:
            st.error("Interactive simulator function `run()` not found in the module.")
            
    with tab5:
        st.markdown("### Output & Conclusion")
        st.write("Click below to run the experiment.")
        
        if st.button("Generate Output", type="primary", key=f"btn_ref_{exp_id}"):
            st.session_state[f'run_ref_{exp_id}'] = True
            
        if st.session_state.get(f'run_ref_{exp_id}'):
            st.markdown("---")
            with st.spinner("Generating output..."):
                # Intercept stdout and plt.show
                original_show = plt.show
                plt.show = mock_show
                f_out = io.StringIO()
                
                try:
                    with contextlib.redirect_stdout(f_out):
                        if hasattr(module, "run_default"):
                            # Run the default version. We reload the module to clean state.
                            importlib.reload(module)
                            module.run_default()
                        else:
                            st.warning("No default runner function `run_default()` found.")
                except Exception as e:
                    st.error(f"Reference Execution Error: {e}")
                finally:
                    # Restore plt.show
                    plt.show = original_show
                
                # Render captured text output
                text_output = f_out.getvalue()
                if text_output.strip():
                    st.markdown("**Console Output:**")
                    st.code(text_output, language='text')
                
                st.markdown("---")
                st.markdown("### Conclusion")
                st.success(data["conclusion"])
