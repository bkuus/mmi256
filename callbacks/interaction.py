from dash import Output, Input, State, callback, html, dcc, no_update
import dash_bootstrap_components as dbc
import os
import sys
import base64
import datetime
import utils.api_client as api 

UPLOAD_DIRECTORY = "uploads"
if not os.path.exists(UPLOAD_DIRECTORY):
    os.makedirs(UPLOAD_DIRECTORY)

@callback(
    Output("output-image-upload", "children", allow_duplicate=True),
    Output("current-image-store", "data", allow_duplicate=True),
    Output("chat-history", "data", allow_duplicate=True),
    
    Input("btn-submit", "n_clicks"),
    State("user-prompt", "value"),
    State("model-dropdown", "value"),
    State("current-image-store", "data"),
    State("output-image-upload", "children"),
    State("chat-history", "data"),
    prevent_initial_call=True
)
def handle_interaction(n_clicks, prompt, model, current_image, current_children, history):
    if not prompt:
        return dbc.Alert("Please enter a prompt.", color="warning"), no_update, no_update
    
    if current_children is None: current_children = []
    if not isinstance(current_children, list): current_children = [current_children]
    # Filter welcome message
    current_children = [c for c in current_children if not (isinstance(c, dict) and c.get('props', {}).get('id') == "welcome-message")]
    
    if history is None: history = []

    # --- Scenario A: DALL-E 3 (Image Generation) ---
    if model == "dalle":
        generated_data = api.direct_generation(prompt)
        
        if not generated_data:
            return dbc.Alert("Image Generation Failed.", color="danger"), no_update, no_update

        # Save generated image
        try:
            if "," in generated_data:
                header, content_string = generated_data.split(',')
                decoded = base64.b64decode(content_string)
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"gen_{timestamp}.png"
                with open(os.path.join(UPLOAD_DIRECTORY, filename), 'wb') as f:
                    f.write(decoded)
        except Exception as e:
            print(f"Error saving file: {e}", file=sys.stderr)

        # Render Image Result
        layout = html.Div([
            html.Div([
                html.H3("Generated Result", className="fw-bold", style={"color": "black", "marginBottom": "5px"}),
                html.P(f"Prompt: {prompt}", className="text-muted small")
            ], style={"backgroundColor": "#ECE8E5", "padding": "20px", "borderRadius": "15px", "display": "inline-block", "marginBottom": "20px"}),
            
            html.Div(html.Img(src=generated_data, style={"width": "75%", "border": "20px solid #ECE8E5", "borderRadius": "8px"}))
        ], style={"textAlign": "center", "marginBottom": "50px"})

        updated_history = current_children + [layout]
        
        # Update Chat History
        history.append({"role": "user", "content": prompt})
        history.append({"role": "assistant", "content": f"I generated an image based on the prompt: '{prompt}'."})
        
        return updated_history, generated_data, history

    # --- Scenario B: GPT-4o (Text/Vision Analysis) ---
    elif model == "gpt":
        response_text = api.direct_chat(prompt, current_image, history=history)
        
        # Render Text Result
        layout = html.Div([
            html.Div([
                html.H3("GPT-4o Response", className="fw-bold", style={"color": "black", "marginBottom": "5px"}),
                html.P("Analysis based on prompt & image context" if current_image else "Analysis based on prompt", className="text-muted small")
            ], style={"backgroundColor": "#ECE8E5", "padding": "20px", "borderRadius": "15px", "display": "inline-block", "marginBottom": "20px"}),
            
            html.Div([
                dcc.Markdown(response_text, style={"textAlign": "left", "fontSize": "1.1rem", "color": "#ECE8E5", "backgroundColor": "#323232", "padding": "20px", "borderRadius": "10px"})
            ], style={"width": "80%", "margin": "0 auto"})
        ], style={"textAlign": "center"})

        updated_history = current_children + [layout]

        # Append new exchange to history
        history.append({"role": "user", "content": prompt})
        history.append({"role": "assistant", "content": response_text})
        
        return updated_history, no_update, history

    return no_update, no_update, no_update