import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Config & Text Diff Tool", layout="wide")

st.title("📄 Professional File & Text Compare Tool")
st.caption("Upload files or paste text side-by-side to highlight differences instantly.")

# Toolbar Row 1: Syntax & Theme
tool_col1, tool_col2 = st.columns(2)

with tool_col1:
    language = st.selectbox(
        "Syntax Highlighting", 
        ["text/plain", "apacheconf", "xml", "json", "yaml", "sql", "python", "javascript"],
        index=0
    )

with tool_col2:
    theme_choice = st.selectbox(
        "Editor Theme",
        ["Dark (VS Dark)", "Light (VS Light)", "High Contrast (Dark)"],
        index=0
    )

# Map human-readable names to Monaco theme IDs
theme_map = {
    "Dark (VS Dark)": "vs-dark",
    "Light (VS Light)": "vs",
    "High Contrast (Dark)": "hc-black"
}
selected_monaco_theme = theme_map[theme_choice]

# Toolbar Row 2: View Controls & Quick Actions
ctl_col1, ctl_col2, ctl_col3, ctl_col4 = st.columns([1.5, 1.5, 1, 1])

with ctl_col1:
    view_mode = st.radio("View Mode", ["Side-by-Side", "Inline"], horizontal=True)
    render_side_by_side = True if view_mode == "Side-by-Side" else False

with ctl_col2:
    ignore_whitespace = st.checkbox("Ignore Whitespace", value=False)

with ctl_col3:
    if st.button("🔄 Swap Texts"):
        # Swap session state values if present
        curr_ta1 = st.session_state.get("ta1", "")
        curr_ta2 = st.session_state.get("ta2", "")
        st.session_state["ta1"] = curr_ta2
        st.session_state["ta2"] = curr_ta1
        st.rerun()

with ctl_col4:
    if st.button("🗑️ Clear All"):
        st.session_state.clear()
        st.rerun()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Original")
    uploaded_file1 = st.file_uploader("Upload Original File", type=None, key="file1")
    default_text1 = uploaded_file1.getvalue().decode("utf-8") if uploaded_file1 else ""
    text1 = st.text_area("Original Text", value=default_text1, height=180, placeholder="Paste or upload original text...", key="ta1")

with col2:
    st.subheader("Modified")
    uploaded_file2 = st.file_uploader("Upload Modified File", type=None, key="file2")
    default_text2 = uploaded_file2.getvalue().decode("utf-8") if uploaded_file2 else ""
    text2 = st.text_area("Modified Text", value=default_text2, height=180, placeholder="Paste or upload modified text...", key="ta2")

if text1 or text2:
    st.markdown("---")
    
    # Escape special characters for JS string insertion
    safe_text1 = text1.replace('\\', '\\\\').replace('`', '\\`').replace('$', '\\$')
    safe_text2 = text2.replace('\\', '\\\\').replace('`', '\\`').replace('$', '\\$')
    
    # Dynamic background matching chosen theme so there are no ugly white borders
    bg_color = "#ffffff" if selected_monaco_theme == "vs" else "#1e1e1e"
    if selected_monaco_theme == "hc-black":
        bg_color = "#000000"

    diff_component = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            html, body {{ margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden; background-color: {bg_color}; }}
            #container {{ width: 100%; height: 600px; }}
        </style>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/require.js/2.3.6/require.min.js"></script>
    </head>
    <body>
        <div id="container"></div>
        <script>
            require.config({{ paths: {{ 'vs': 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.34.1/min/vs' }}}});
            require(['vs/editor/editor.main'], function() {{
                var originalModel = monaco.editor.createModel(`{safe_text1}`, '{language}');
                var modifiedModel = monaco.editor.createModel(`{safe_text2}`, '{language}');

                var diffEditor = monaco.editor.createDiffEditor(document.getElementById('container'), {{
                    theme: '{selected_monaco_theme}',
                    automaticLayout: true,
                    renderSideBySide: {str(render_side_by_side).lower()},
                    ignoreTrimWhitespace: {str(ignore_whitespace).lower()},
                    readOnly: true,
                    scrollBeyondLastLine: false,
                    minimap: {{ enabled: true }}
                }});

                diffEditor.setModel({{
                    original: originalModel,
                    modified: modifiedModel
                }});
            }});
        </script>
    </body>
    </html>
    """
    
    components.html(diff_component, height=620, scrolling=False)

# Footer
st.markdown("---")
st.markdown("☕ [Support this free tool](https://buymeacoffee.com)")