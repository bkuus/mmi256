# Import packages
from dash import Dash, html, dcc
import dash_bootstrap_components as dbc
import flask
import os

# Import widgets
from widgets import app_gallery

# Import callbacks
import callbacks.images 
import callbacks.gallery
import callbacks.interaction

# Initialize the app
external_stylesheets = [dbc.themes.CERULEAN, dbc.icons.BOOTSTRAP]
app = Dash(__name__, external_stylesheets=external_stylesheets, suppress_callback_exceptions=True)

# Route to serve uploaded files
@app.server.route('/uploads/<path:filename>')
def serve_upload(filename):
    if not os.path.exists("uploads"):
        os.makedirs("uploads")
    return flask.send_from_directory(
        os.path.join(os.getcwd(), "uploads"), 
        filename
    )

# --- Initialize Widgets ---
create_gallery_popup = app_gallery.create_gallery_modal()

# --- App Layout (1-Column Input Variant) ---
app.layout = dbc.Container([
    dcc.Store(id="current-image-store", storage_type="memory"),
    
    # Store to hold conversation history
    dcc.Store(id="chat-history", storage_type="memory", data=[]),
    
    dbc.Row([
        # --- Left Column: Inputs (Width 4) ---
        dbc.Col([
            
            # 1. Upload Button
            html.Div([
                dcc.Upload(
                    id="upload-image",
                    multiple=False,
                    children=html.Div(
                        [html.I(className="bi bi-box-arrow-up"),],
                        className="box" 
                    )
                ),
            ], className="d-flex justify-content-center mb-5 mt-5"),

            html.Hr(className="breaker"),
            html.Br(),

            # 2. Main Controls Container 
            html.Div([
                
                # Model Selection
                dcc.Dropdown(
                    id="model-dropdown",
                    options=[
                        {'label': 'GPT-4o (Vision & Chatting)', 'value': 'gpt'},
                        {'label': 'DALL-E 3 (Image Generation)', 'value': 'dalle'},
                    ],
                    value=None,
                    clearable=False,
                    className="mb-3",
                    placeholder="-- Select model--"
                ),

                # Enter Prompt
                dbc.Textarea(
                    id="user-prompt",
                    placeholder="Type your request here...",
                    className="mb-3",
                    style={
                        "border": "3px solid black",
                        "borderRadius": "15px",
                        "backgroundColor": "#ECE8E5",
                        "color": "black",
                        "width": "100%",
                        "height": "400px",  
                        "padding": "10px",
                        "fontSize": "1.1rem"
                    }
                ),

                # Submit Button
                dbc.Button(
                    ["Submit ", html.I(className="bi bi-send-fill ms-2")],
                    id="btn-submit",
                    color="dark",
                    outline=True,
                    className="button w-100 fw-bold mt-3" 
                )
            ], style={"width": "80%", "margin": "0 auto"}),

        ], width=4, className="col4"),

        # --- Middle Column: Output (Width 6) ---
        dbc.Col([
            dcc.Loading(
                id="loading-main",
                type="default",
                children=html.Div(
                    id="output-image-upload", 
                    className="mt-4",
                    children=[
                        # Welcome Text
                        html.Div([
                            html.H1("Welcome!", className="fw-bold display-3 mb-3", style={"color": "#ECE8E5"}),
                            html.H3("Let's get started.", className="fw-light", style={"opacity": "0.7", "color": "#ECE8E5"})
                        ], style={
                            "marginTop": "20vh", 
                            "color": "#ECE8E5", 
                            "textAlign": "center"
                        })
                    ]
                )
            ),
        ], width=6, className="col6"),

        # --- Right Column: Gallery (Width 2) ---
        dbc.Col([
            dbc.Button(
                [html.I(className="bi bi-book"),], 
                id="open-gallery-btn", 
                className="box mt-5", 
                outline=True, 
                color="light"
            ),
            create_gallery_popup
        ], width=2, className="col2"),
        
    ]),

], fluid=True, className="body")

if __name__ == '__main__':
    app.run(debug=True)