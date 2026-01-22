# Import packages
from dash import Dash, html, dcc
import dash_bootstrap_components as dbc
import flask
import os

# Import widgets
from widgets import help_popup, app_gallery, accordions

help_popup_widget = help_popup.create_help_popup()
create_gallery_popup = app_gallery.create_gallery_modal()
image_as_style_guide_acc = accordions.image_as_style_guide_acc()
find_elements_acc = accordions.find_element_accordion()
qa_acc = accordions.question_answering_accordion()
reasoning_acc = accordions.visual_reasoning_accordion()

# Import callbacks
import callbacks.images 
import callbacks.help_button
import callbacks.gallery
import callbacks.generate
import callbacks.analysis
import callbacks.accordion_sync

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

# App Layout
app.layout = dbc.Container([
    # Store to hold the current image data (shared between callbacks)
    dcc.Store(id="current-image-store", storage_type="memory"),
    
    # Store to hold conversation history
    dcc.Store(id="chat-history", storage_type="memory", data=[]),
    
    dbc.Row([
        # --- Left Column: Inputs & Controls (Width 4) ---
        dbc.Col([
            
            help_popup_widget,
            
            # Upload & Help Buttons
            html.Div([
                dcc.Upload(
                    id="upload-image",  
                    multiple=False,
                    children=html.Div(
                        [html.I(className="bi bi-box-arrow-up"),],
                        className="box" 
                    )
                ),
                dbc.Button(
                    [html.I(className="bi bi-stars"),], 
                    className="box", 
                    outline=True, 
                    color="light", 
                    id="help-button"
                ),
            ], className="d-flex gap-5 justify-content-center mb-5 mt-5"),

            # 1. Style Guide Accordion
            dbc.Accordion(
                [image_as_style_guide_acc],
                id="accordion-style",
                className="accordion",
                start_collapsed=True
            ),

            # 2. Find Elements Accordion
            dbc.Accordion(
                [find_elements_acc],
                id="accordion-find", 
                className="accordion", 
                start_collapsed=True
            ),

            # 3. Question Answering Accordion
            dbc.Accordion(
                [qa_acc],
                id="accordion-cot", 
                className="accordion", 
                start_collapsed=True
            ),

            # 4. Visual Reasoning Accordion
            html.Div(
                [
                    html.Hr(className="breaker"),
                    html.Br(),
                    dbc.Accordion(
                        [reasoning_acc],
                        id="accordion-reasoning", 
                        className="accordion", 
                        start_collapsed=True
                    ),
                ],
                className="mt-5" 
            ),

        ], width=4, className="col4"),

        # --- Middle Column: Image Output (Width 6) ---
        dbc.Col([
            dcc.Loading(
                id="loading-1",
                type="default", 
                children=html.Div(
                    id="output-image-upload", 
                    className="mt-4",
                    children=[
                        html.Div([
                            html.H1("Welcome!", className="fw-bold display-3 mb-3", style={"color": "#ECE8E5"}),
                            html.H3("Let's get started.", className="fw-light", style={"opacity": "0.7", "color": "#ECE8E5"})
                        ], id="welcome-message", style={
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

# Run the app
if __name__ == '__main__':
    app.run(debug=True)