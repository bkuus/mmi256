import base64
import os
import datetime  
from dash import callback, Output, Input, State, html

# Define where to save images
UPLOAD_DIRECTORY = "uploads"

if not os.path.exists(UPLOAD_DIRECTORY):
    os.makedirs(UPLOAD_DIRECTORY)

def save_file_to_disk(contents, filename):
    if contents is None:
        return None

    # 1. Parse the string
    try:
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)

        # 2. Create a Unique Filename
        name, ext = os.path.splitext(filename)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_filename = f"{name}_{timestamp}{ext}"

        # 3. Save with the new unique name
        file_path = os.path.join(UPLOAD_DIRECTORY, unique_filename)
        
        with open(file_path, 'wb') as f:
            f.write(decoded)
            
        print(f"Saved upload as: {unique_filename}")
        return unique_filename
        
    except Exception as e:
        print(f"Error saving file: {e}")
        return None

@callback(
    Output("output-image-upload", "children"), 
    Output("current-image-store", "data"),     
    Input("upload-image", "contents"),
    State("upload-image", "filename"), 
    prevent_initial_call=True
)
def update_output(contents, filename):
    if contents is None:
        return html.Div(), None

    save_file_to_disk(contents, filename)

    # Create the layout to display the image
    layout = html.Div([
        # Styled Text Box
        html.Div([
            html.H3("Original Upload", className="fw-bold", style={"color": "black", "marginBottom": "0px"}),
        ], style={
            "backgroundColor": "#ECE8E5", 
            "padding": "15px", 
            "borderRadius": "10px", 
            "display": "inline-block", 
            "marginBottom": "20px"
        }),

        # Styled Image
        html.Img(src=contents, style={
            "width": "75%", 
            "border": "10px solid #ECE8E5", 
            "borderRadius": "8px"
        })
    ], style={"textAlign": "center"})

    return layout, contents