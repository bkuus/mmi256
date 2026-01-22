from dash import Output, Input, State, callback, html, dcc, no_update
import dash_bootstrap_components as dbc
import utils.api_client as api
from .images import save_file_to_disk

# --- Toggle Custom Input for Detection ---
@callback(
    Output("collapse-find-custom", "is_open"),
    Input("find-element-dropdown", "value")
)
def toggle_find_custom(value):
    return value == 'custom'

# --- Helper: Standardized layout for results ---
def create_result_layout(title, subtitle, content_string, image_src=None):
    safe_content = str(content_string) if content_string else ""

    children = [
        html.Div([
            html.H3(title, className="fw-bold", style={"color": "black", "marginBottom": "0"}),
            html.P(subtitle, className="text-muted small", style={"marginBottom": "0", "marginTop": "5px"}),
        ], style={
            "backgroundColor": "#ECE8E5", 
            "padding": "20px", 
            "borderRadius": "15px", 
            "display": "inline-block", 
            "marginBottom": "25px",
            "maxWidth": "90%",
            "textAlign": "left"
        })
    ]
    
    # Conditionally add the generated image if it exists
    if image_src:
        children.append(
            html.Div(
                html.Img(src=image_src, style={"width": "60%", "borderRadius": "8px", "border": "4px solid #ECE8E5", "marginBottom": "20px"}),
                style={"textAlign": "center"}
            )
        )

    children.append(html.Div([
            html.H5("Result:", className="fw-bold", style={"color": "#ECE8E5", "marginTop": "10px", "marginBottom": "10px"}),
            dcc.Markdown(
                safe_content, 
                style={"color": "#ECE8E5", "fontSize": "1.1rem", "textAlign": "left", "lineHeight": "1.6"}
            )
        ], style={"maxWidth": "85%", "margin": "0 auto"}))
        
    return html.Div(children, style={"textAlign": "center", "marginBottom": "50px"})


# --- 1. Find Elements ---
@callback(
    Output("output-image-upload", "children", allow_duplicate=True),
    Output("chat-history", "data", allow_duplicate=True), 
    Input("btn-find-element", "n_clicks"),
    State("current-image-store", "data"),
    State("find-element-dropdown", "value"),
    State("find-element-custom", "value"),
    State("output-image-upload", "children"),
    State("chat-history", "data"), 
    prevent_initial_call=True
)
def analyze_image_elements(n_clicks, image_data, drop_val, custom_text, current_children, history):
    if not image_data: return dbc.Alert("No image loaded!", color="warning"), no_update
    
    if current_children is None: current_children = []
    if not isinstance(current_children, list): current_children = [current_children]
    current_children = [c for c in current_children if not (isinstance(c, dict) and c.get('props', {}).get('id') == "welcome-message")]
    
    if history is None: history = []

    api_result = api.analyze_elements(image_data, drop_val, custom_text, history=history)

    new_result = create_result_layout("Image Analysis:", f"Task: {drop_val}", api_result)
    
    history.append({"role": "user", "content": f"Analyze this image for: {drop_val if drop_val != 'custom' else custom_text}"})
    history.append({"role": "assistant", "content": api_result})
    
    return current_children + [new_result], history


# --- 2. Q&A ---
@callback(
    Output("output-image-upload", "children", allow_duplicate=True),
    Output("chat-history", "data", allow_duplicate=True), 
    Input("btn-cot-ask", "n_clicks"),
    State("current-image-store", "data"),
    State("cot-question-input", "value"),
    State("cot-detail-level", "value"),
    State("output-image-upload", "children"),
    State("chat-history", "data"), 
    prevent_initial_call=True
)
def answer_image_question(n_clicks, image_data, question, detail, current_children, history):
    if not image_data: return dbc.Alert("No image loaded!", color="warning"), no_update
    if not question: return dbc.Alert("Please type a question.", color="danger"), no_update

    if current_children is None: current_children = []
    if not isinstance(current_children, list): current_children = [current_children]
    current_children = [c for c in current_children if not (isinstance(c, dict) and c.get('props', {}).get('id') == "welcome-message")]
    
    if history is None: history = []

    answer = api.simple_vqa(image_data, question, detail, history=history)

    new_result = create_result_layout("Visual Q&A", f"Q: {question}", answer)

    history.append({"role": "user", "content": question})
    history.append({"role": "assistant", "content": answer})

    return current_children + [new_result], history


# --- 3. Visual Reasoning ---
@callback(
    Output("output-image-upload", "children", allow_duplicate=True),
    Output("chat-history", "data", allow_duplicate=True), 
    Output("current-image-store", "data", allow_duplicate=True), 
    Input("btn-visual-reasoning", "n_clicks"),
    State("current-image-store", "data"),
    State("reasoning-question-input", "value"),
    State("output-image-upload", "children"),
    State("chat-history", "data"), 
    prevent_initial_call=True
)
def perform_visual_reasoning(n_clicks, image_data, question, current_children, history):
    
    if not question: 
        return dbc.Alert("Please enter a reasoning task.", color="danger"), no_update, no_update

    if current_children is None: current_children = []
    if not isinstance(current_children, list): current_children = [current_children]
    current_children = [c for c in current_children if not (isinstance(c, dict) and c.get('props', {}).get('id') == "welcome-message")]
    
    if history is None: history = []

    reasoning_result, generated_image = api.visual_reasoning(image_data, question, history=history)

    if generated_image:
        save_file_to_disk(generated_image, "visual_reasoning.png")

    new_result = create_result_layout("Visual Reasoning:", f"Task: {question}", reasoning_result, image_src=generated_image)
    
    history.append({"role": "user", "content": f"Reasoning Task: {question}"})
    history.append({"role": "assistant", "content": reasoning_result})

    new_store_data = generated_image if generated_image else no_update

    return current_children + [new_result], history, new_store_data