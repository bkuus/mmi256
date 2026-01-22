from dash import html, dcc
import dash_bootstrap_components as dbc

def image_as_style_guide_acc():
    return dbc.AccordionItem(
                [                     
                    # --- 1. Subject Selection ---
                    html.Label([html.H4("Generate an image of", className="fw-bold mt-3 mb-2", style={"color": "black"})], className="fw-bold small"),
                    dbc.Textarea(
                        id="gen-subject-dropdown",
                        placeholder="Describe what to generate...",
                        style={"height": "100px"},
                        className="mb-2"
                    ),
                    
                    dbc.Collapse(
                        dbc.Input(id="gen-subject-input", placeholder="Type subject here...", className="mb-3"),
                        id="collapse-subject",
                        is_open=False
                    ),
                    
                    html.Hr(),
                    
                    # --- 2. Method Selection ---
                    html.Label("Choose Style/Transformation Method:", className="fw-bold small mb-2"),
                    dbc.RadioItems(
                        id="gen-method-selector",
                        options=[
                            {"label": "Use current image as Style Reference", "value": "standard"},
                            {"label": "Use Input → Output Pair to show a style change", "value": "paired"},
                        ],
                        value="standard",
                        className="mb-3",
                    ),

                    # Standard Style Guide Text
                    dbc.Collapse(
                        html.H6("Using the style of the currently selected image.", className="mb-3 text-muted", style={"fontSize": "0.9rem"}),
                        id="collapse-gen-standard-text",
                        is_open=True
                    ),

                    # Paired Image Prompting Uploads
                    dbc.Collapse(
                        [
                            html.P("Upload a pair to define a visual change:", className="text-muted small mb-1"),
                            dbc.Row([
                                dbc.Col([
                                    dcc.Upload(
                                        id='gen-pair-input',
                                        children=html.Div(['1. Base image (input)']),
                                        style={
                                            'width': '100%', 'height': '50px', 'lineHeight': '50px',
                                            'borderWidth': '1px', 'borderStyle': 'dashed', 'borderRadius': '5px',
                                            'textAlign': 'center', 'marginBottom': '10px', 'fontSize': '0.7rem'
                                        },
                                    ),
                                    html.Div(id="gen-pair-input-preview") # Preview
                                ], width=6),
                                dbc.Col([
                                    dcc.Upload(
                                        id='gen-pair-output',
                                        children=html.Div(['2. Style change applied (output)']),
                                        style={
                                            'width': '100%', 'height': '50px', 'lineHeight': '50px',
                                            'borderWidth': '1px', 'borderStyle': 'dashed', 'borderRadius': '5px',
                                            'textAlign': 'center', 'marginBottom': '10px', 'fontSize': '0.7rem'
                                        },
                                    ),
                                    html.Div(id="gen-pair-output-preview") # Preview
                                ], width=6),
                            ], className="mb-2"),
                        ],
                        id="collapse-gen-paired-fields",
                        is_open=False
                    ),

                    html.Hr(),
                    html.H4("Optional:", className="fw-bold mt-3 mb-2", style={"color": "black"}),

                    # --- 3. Positive Constraint ---
                    html.Label("Ensure image has / is:", className="fw-bold small"),
                    dcc.Dropdown(
                        id="gen-positive-dropdown",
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
                        dbc.Input(id="gen-positive-input", placeholder="Type attributes here...", className="mb-3"),
                        id="collapse-positive",
                        is_open=False
                    ),
                    
                    # --- Collapsible Positive Weight Slider ---
                    dbc.Collapse(
                        [
                            html.Label("How important is this? (1-10)", className="fw-bold small mt-1"),
                            dcc.Slider(
                                id="gen-positive-weight",
                                min=1, max=10, step=1, value=5,
                                marks = {1: '1', 2: '2', 3: '3', 4: '4', 5: '5', 6: '6', 7: '7', 8: '8', 9: '9', 10: '10'},
                                className="mb-3"
                            ),
                        ],
                        id="collapse-pos-weight",
                        is_open=False
                    ),

                    # --- 4. Negative Constraint ---
                    html.Label("Ensure image doesn't have / is:", className="fw-bold small"),
                    dcc.Dropdown(
                        id="gen-negative-dropdown",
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
                        dbc.Input(id="gen-negative-input", placeholder="Type exclusions here...", className="mb-3"),
                        id="collapse-negative",
                        is_open=False
                    ),
                    
                    # --- Collapsible Negative Weight Slider ---
                    dbc.Collapse(
                        [
                            html.Label("How important is this exclusion? (1-10)", className="fw-bold small mt-1"),
                            dcc.Slider(
                                id="gen-negative-weight",
                                min=1, max=10, step=1, value=5,
                                marks = {1: '1', 2: '2', 3: '3', 4: '4', 5: '5', 6: '6', 7: '7', 8: '8', 9: '9', 10: '10'},
                                className="mb-3"
                            ),
                        ],
                        id="collapse-neg-weight",
                        is_open=False
                    ),

                    # --- Generate Button ---
                    dbc.Button(
                        ["Generate ", html.I(className="bi bi-stars ms-2")], 
                        id="btn-generate-style", 
                        color="dark",
                        outline=True, 
                        className="button w-100 fw-bold mt-3"
                    ),
                ],
                title="Use image as style guide to generate new image"
            )

def find_element_accordion():
    return dbc.AccordionItem(
        [
            html.Label("What would you like to find in this image?", className="fw-bold small mb-2"),
            dcc.Dropdown(
                id="find-element-dropdown",
                options=[
                    {'label': 'Objects & Items', 'value': 'objects'},
                    {'label': 'Color Palette', 'value': 'colors'},
                    {'label': 'Art Style', 'value': 'style'},
                    {'label': 'Other:', 'value': 'custom'},
                ],
                placeholder="Select detection type...",
                className="mb-2"
            ),
            dbc.Collapse(
                dbc.Input(id="find-element-custom", placeholder="Describe what to find...", className="mb-2"),
                id="collapse-find-custom",
                is_open=False
            ),
            dbc.Button(
                ["Analyze Image ", html.I(className="bi bi-search ms-2")],
                id="btn-find-element",
                color="dark",
                outline=True,
                className="button w-100 fw-bold mt-3"
            ),
        ],
        title="Find / recognize an element of the image"
    )

def question_answering_accordion():
    return dbc.AccordionItem(
        [
            html.Label("Ask a question about this image:", className="fw-bold small mb-2"),
            dbc.Textarea(
                id="cot-question-input",
                placeholder="e.g., How do the subjects in this image relate? or What is the primary function or purpose of the main subject?",
                style={"height": "100px"},
                className="mb-3"
            ),
            html.Label("What way of thinking would you prefer?", className="fw-bold small mb-1"),
            dbc.RadioItems(
                id="cot-detail-level",
                options=[
                    {"label": "By breaking the question down through subquestions", "value": "ddcot"},
                    {"label": "By linking all available information together", "value": "got"},
                ],
                value="ddcot",
                inline=True,
                className="mb-3"
            ),
            dbc.Button(
                ["Get Answer ", html.I(className="bi bi-chat-left-text ms-2")],
                id="btn-cot-ask",
                color="dark",
                outline=True,
                className="button w-100 fw-bold mt-3"
            ),
        ],
        title="Ask a question based on the image"
    )

def visual_reasoning_accordion():
    return dbc.AccordionItem(
        [
            html.Label("Complex Visual Reasoning Task:", className="fw-bold small mb-2"),
            html.P(
                "This tool breaks down complex questions into visual reasoning steps.", 
                className="text-muted small mb-3"
            ),
            dbc.Textarea(
                id="reasoning-question-input",
                placeholder="e.g., What could this scene have looked like an hour prior? or after describing a scenario, ask: What would be unusual about this? ",
                style={"height": "100px"},
                className="mb-3"
            ),
            dbc.Button(
                ["Ask Question", html.I(className="bi bi-chat-left-text ms-2")],
                id="btn-visual-reasoning",
                color="dark",
                outline=True,
                className="button w-100 fw-bold mt-3"
            ),
        ],
        title="Ask a question using images as reasoning"
    )