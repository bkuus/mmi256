from dash import Output, callback, Input, State, html, no_update
import os
import base64
import datetime
import utils.api_client as api 

UPLOAD_DIRECTORY = "uploads"
if not os.path.exists(UPLOAD_DIRECTORY):
    os.makedirs(UPLOAD_DIRECTORY)

@callback(
    Output("help-popup", "is_open"),
    Input("help-button", "n_clicks"),
    State("help-popup", "is_open"),
    prevent_initial_call=True,
)
def toggle_scratch_modal(n_clicks, is_open):
    if n_clicks:
        return not is_open
    return is_open

# --- Toggle Fields Logic ---
@callback(
    Output("scratch-collapse-style-text", "is_open"),  
    Output("scratch-collapse-positive", "is_open"),
    Output("scratch-collapse-negative", "is_open"),
    Output("scratch-collapse-pos-weight", "is_open"),
    Output("scratch-collapse-neg-weight", "is_open"),
    
    Input("scratch-style-dropdown", "value"),
    Input("scratch-positive-dropdown", "value"),
    Input("scratch-negative-dropdown", "value"),
)
def toggle_scratch_fields(style_drop_val, pos_val, neg_val):
    # Style Text Input Toggle (only if 'other' is selected)
    style_other = (style_drop_val == 'other')

    # Constraint Toggles
    pos_other = (pos_val == 'other')
    neg_other = (neg_val == 'other')
    pos_slider_open = bool(pos_val)
    neg_slider_open = bool(neg_val)
    
    return style_other, pos_other, neg_other, pos_slider_open, neg_slider_open

# --- Generate Callback ---
@callback(
    Output("output-image-upload", "children", allow_duplicate=True),
    Output("current-image-store", "data", allow_duplicate=True),
    Output("help-popup", "is_open", allow_duplicate=True),
    Output("scratch-loading-dummy", "children"),
    Output("chat-history", "data", allow_duplicate=True), 
    
    Input("btn-scratch-generate", "n_clicks"),
    
    State("scratch-subject-input", "value"),
    
    State("scratch-style-dropdown", "value"),
    State("scratch-style-input", "value"),
    
    State("scratch-positive-dropdown", "value"),
    State("scratch-positive-input", "value"),
    State("scratch-negative-dropdown", "value"),
    State("scratch-negative-input", "value"),
    State("scratch-positive-weight", "value"),
    State("scratch-negative-weight", "value"),
    State("output-image-upload", "children"),
    State("chat-history", "data"), 
    prevent_initial_call=True
)
def generate_scratch_image(n_clicks, 
                           sub_txt, 
                           style_drop, style_txt_input,
                           pos_drop, pos_txt, 
                           neg_drop, neg_txt,
                           pos_weight, neg_weight,
                           current_children, history):
    
    if not sub_txt:
        # If no subject is typed, we can't proceed
        pass

    if current_children is None: current_children = []
    if not isinstance(current_children, list): current_children = [current_children]
    current_children = [c for c in current_children if not (isinstance(c, dict) and c.get('props', {}).get('id') == "welcome-message")]
    
    if history is None: history = []

    # 1. Determine Style Arguments
    final_style = style_txt_input if style_drop == 'other' else style_drop

    # 2. Determine Constraints
    final_pos = pos_txt if pos_drop == 'other' else pos_drop
    final_neg = neg_txt if neg_drop == 'other' else neg_drop

    actual_pos_weight = pos_weight if pos_weight is not None else 5
    actual_neg_weight = -abs(neg_weight) if neg_weight is not None else -5

    # 3. Call API
    generated_data = api.generate_scratch(
        sub_txt, 
        final_style, 
        final_pos, final_neg, 
        actual_pos_weight, actual_neg_weight, 
        history=history
    )

    if not generated_data:
        return no_update, no_update, True, "", no_update

    # 4. Save to Disk
    try:
        if "," in generated_data:
            header, content_string = generated_data.split(',')
            decoded = base64.b64decode(content_string)
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"scratch_gen_{timestamp}.png"
            file_path = os.path.join(UPLOAD_DIRECTORY, filename)
            with open(file_path, 'wb') as f:
                f.write(decoded)
    except Exception as e:
        print(f"Error saving: {e}")

    # 5. Create Visual Result
    styled_prompt_text = f"Generated: {sub_txt}. "
    if final_style:
        styled_prompt_text += f"Style: {final_style}. "
        
    if final_pos: styled_prompt_text += f"Include: {final_pos}. "
    if final_neg: styled_prompt_text += f"Avoid: {final_neg}."

    visual_layout = html.Div([
        html.Div([
            html.H3("Generated Image:", className="fw-bold", style={"color": "black", "marginBottom": "0"}),
            html.P(
                f"{styled_prompt_text}", 
                className="fw-light", 
                style={"fontSize": "1.2rem", "color": "black"}
            ),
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
                src=generated_data, 
                style={
                    "width": "75%", 
                    "border": "20px solid #ECE8E5", 
                    "borderRadius": "8px"
                }
            )
        ),
    ], style={"textAlign": "center", "marginBottom": "50px"})

    history.append({"role": "user", "content": styled_prompt_text})
    history.append({"role": "assistant", "content": "I generated a scratch image based on your specifications."})

    return current_children + [visual_layout], generated_data, False, "", history