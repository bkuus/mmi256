import os
import base64
from dash import Output, Input, State, callback, html, no_update, ALL, ctx

UPLOAD_DIRECTORY = "uploads"

# --- Callback 1: Toggle Gallery Modal ---
@callback(
    Output("gallery-modal", "is_open"),
    [Input("open-gallery-btn", "n_clicks"), Input("close-gallery-btn", "n_clicks")],
    [State("gallery-modal", "is_open")],
)
def toggle_gallery_modal(n_open, n_close, is_open):
    if n_open or n_close:
        return not is_open
    return is_open


# --- Callback 2: Load Images into Grid ---
@callback(
    Output("gallery-container", "children"),
    Input("gallery-modal", "is_open")
)
def load_gallery_images(is_open):
    if not is_open:
        return no_update

    if not os.path.exists(UPLOAD_DIRECTORY):
        return html.P("No uploads folder found.", className="text-center w-100")

    images_divs = []
    try:
        # Sort by time so newest are first
        files = sorted(
            os.listdir(UPLOAD_DIRECTORY), 
            key=lambda x: os.path.getmtime(os.path.join(UPLOAD_DIRECTORY, x)), 
            reverse=True
        )
        
        for filename in files:
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                
                src = f"/uploads/{filename}"
                
                images_divs.append(
                    html.Img(
                        src=src,
                        id={'type': 'gallery-thumb', 'index': filename},
                        n_clicks=0,
                        style={
                            'width': '100%',
                            'aspectRatio': '1 / 1',  # Forces Square Shape
                            'objectFit': 'cover',    # Crops content to fit square
                            'borderRadius': '8px',
                            'border': '4px solid black',
                            'cursor': 'pointer',
                            'transition': 'transform 0.1s'
                        },
                        className="gallery-image-hover"
                    )
                )
    except Exception as e:
        return html.Div(f"Error loading images: {e}", className="text-danger")

    if not images_divs:
        return html.P("No images saved yet.", className="text-center w-100")

    return images_divs


# --- Callback 3: Handle Click on Gallery Image ---
@callback(
    Output("output-image-upload", "children", allow_duplicate=True),
    Output("current-image-store", "data", allow_duplicate=True),
    Output("gallery-modal", "is_open", allow_duplicate=True),
    
    Input({'type': 'gallery-thumb', 'index': ALL}, 'n_clicks'),
    State({'type': 'gallery-thumb', 'index': ALL}, 'src'), 
    prevent_initial_call=True
)
def select_gallery_image(n_clicks, srcs):
    if not any(n_clicks):
        return no_update, no_update, no_update

    triggered_id = ctx.triggered_id
    if not triggered_id:
        return no_update, no_update, no_update

    selected_filename = triggered_id['index']
    
    # 1. Path for Display
    selected_src_display = f"/uploads/{selected_filename}"

    # 2. Base64 for API
    file_path = os.path.join(UPLOAD_DIRECTORY, selected_filename)
    encoded_image_data = None
    
    try:
        with open(file_path, "rb") as f:
            data = f.read()
            encoded = base64.b64encode(data).decode("utf-8")
            
            # Simple MIME type detection
            mime = "image/png"
            if selected_filename.lower().endswith((".jpg", ".jpeg")):
                mime = "image/jpeg"
            elif selected_filename.lower().endswith(".gif"):
                mime = "image/gif"
            
            # Construct the Data URI
            encoded_image_data = f"data:{mime};base64,{encoded}"
            
    except Exception as e:
        print(f"Error reading/encoding file for gallery selection: {e}")
        return no_update, no_update, no_update


    # Visual Layout for Selected Image
    visual_layout = html.Div([
        html.Div([
            html.H3("Selected from Gallery", className="fw-bold", style={"color": "black", "marginBottom": "0"}),
            html.P(f"File: {selected_filename}", className="text-muted", style={"fontSize": "0.9rem"}),
        ], style={
            "backgroundColor": "#ECE8E5", 
            "padding": "20px", 
            "borderRadius": "15px", 
            "display": "inline-block", 
            "marginBottom": "25px",
            "maxWidth": "80%"
        }),

        html.Div(
            html.Img(
                src=selected_src_display, 
                style={
                    "width": "75%", 
                    "border": "20px solid #ECE8E5", 
                    "borderRadius": "8px"
                }
            )
        )
    ], style={"textAlign": "center", "marginBottom": "50px"}) 

    return visual_layout, encoded_image_data, False