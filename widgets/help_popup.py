import dash_bootstrap_components as dbc
from dash import html, dcc

def create_help_popup():
    return dbc.Modal(
        [
            # --- Header ---
            dbc.ModalHeader(
                dbc.ModalTitle("Generate from Scratch", style={"color": "black"}), 
                close_button=True
            ),
            
            # --- Body ---
            dbc.ModalBody([
                html.P("Create a completely new image based on a text prompt.", className="text-muted small mb-3", style={"color": "black"}),

                # --- 1. Subject ---
                html.Label("Generate an image of:", className="fw-bold small", style={"color": "black"}),
                dbc.Input(
                    id="scratch-subject-input", 
                    placeholder="Describe what to generate...", 
                    className="mb-3"
                ),

                html.Hr(),
                html.H4("Visual Style:", className="fw-bold mt-3 mb-2", style={"color": "black"}),

                # --- 2. Style Selection ---
                dcc.Dropdown(
                    id="scratch-style-dropdown",
                    options=[
                        {'label': 'Photorealistic', 'value': 'photorealistic'},
                        {'label': 'Cyberpunk', 'value': 'cyberpunk'},
                        {'label': 'Oil Painting', 'value': 'oil_painting'},
                        {'label': '3D Render', 'value': '3d_render'},
                        {'label': 'Sketch', 'value': 'sketch'},
                        {'label': 'Other (free space to type)', 'value': 'other'},
                    ],
                    placeholder="Select style...",
                    className="mb-2"
                ),
                dbc.Collapse(
                    dbc.Input(id="scratch-style-input", placeholder="Type custom style here...", className="mb-3"),
                    id="scratch-collapse-style-text",
                    is_open=False
                ),

                html.Hr(),
                html.H4("Optional:", className="fw-bold mt-3 mb-2", style={"color": "black"}),

                # --- 3. Positive Constraint ---
                html.Label("Ensure image has / is:", className="fw-bold small", style={"color": "black"}),
                dcc.Dropdown(
                    id="scratch-positive-dropdown",
                    options=[
                        {'label': 'Realistic', 'value': 'realistic'},
                        {'label': 'Cartoony', 'value': 'cartoony'},
                        {'label': 'Humans', 'value': 'humans'},
                        {'label': 'Other (free space to type)', 'value': 'other'},
                    ],
                    placeholder="Select attributes...",
                    className="mb-2"
                ),
                dbc.Collapse(
                    dbc.Input(id="scratch-positive-input", placeholder="Type attributes here...", className="mb-3"),
                    id="scratch-collapse-positive",
                    is_open=False
                ),
                
                # --- Collapsible Positive Weight Slider ---
                dbc.Collapse(
                    [
                        html.Label("How important is this? (1-10)", className="fw-bold small mt-1"),
                        dcc.Slider(
                            id="scratch-positive-weight",
                            min=1, max=10, step=1, value=5,
                            marks = {1: '1', 2: '2', 3: '3', 4: '4', 5: '5', 6: '6', 7: '7', 8: '8', 9: '9', 10: '10'},
                            className="mb-3"
                        ),
                    ],
                    id="scratch-collapse-pos-weight",
                    is_open=False
                ),

                # --- 4. Negative Constraint ---
                html.Label("Ensure image doesn't have / is:", className="fw-bold small", style={"color": "black"}),
                dcc.Dropdown(
                    id="scratch-negative-dropdown",
                    options=[
                        {'label': 'Realistic', 'value': 'realistic'},
                        {'label': 'Cartoony', 'value': 'cartoony'},
                        {'label': 'Humans', 'value': 'humans'},
                        {'label': 'Other (free space to type)', 'value': 'other'},
                    ],
                    placeholder="Select exclusions...",
                    className="mb-2"
                ),
                dbc.Collapse(
                    dbc.Input(id="scratch-negative-input", placeholder="Type exclusions here...", className="mb-3"),
                    id="scratch-collapse-negative",
                    is_open=False
                ),
                
                # --- Collapsible Negative Weight Slider ---
                dbc.Collapse(
                    [
                        html.Label("How important is this exclusion? (1-10)", className="fw-bold small mt-1"),
                        dcc.Slider(
                            id="scratch-negative-weight",
                            min=1, max=10, step=1, value=5,
                            marks = {1: '1', 2: '2', 3: '3', 4: '4', 5: '5', 6: '6', 7: '7', 8: '8', 9: '9', 10: '10'},
                            className="mb-3"
                        ),
                    ],
                    id="scratch-collapse-neg-weight",
                    is_open=False
                ),
            ]),
            
            # --- Footer ---
            dbc.ModalFooter([
                html.Div(
                    dcc.Loading(
                        id="loading-scratch",
                        type="circle",
                        color="black",
                        children=html.Div(id="scratch-loading-dummy", style={"display": "none"})
                    ),
                    className="me-3" 
                ),
                
                dbc.Button(
                    ["Generate", html.I(className="bi bi-stars ms-2")], 
                    id="btn-scratch-generate", 
                    color="dark",
                    outline=True,
                    className="button fw-bold",
                    style={"minWidth": "150px"},
                    n_clicks=0 
                )
            ]),
        ],
        id="help-popup",
        size="lg",
        is_open=False,
    )