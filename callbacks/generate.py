from dash import Output, Input, State, callback, html, no_update
import dash_bootstrap_components as dbc
import utils.api_client as api 
from .images import save_file_to_disk

@callback(
    Output("collapse-subject", "is_open"),
    Output("collapse-positive", "is_open"),
    Output("collapse-negative", "is_open"),
    Output("collapse-pos-weight", "is_open"),
    Output("collapse-neg-weight", "is_open"),
    Output("collapse-gen-standard-text", "is_open"), 
    Output("collapse-gen-paired-fields", "is_open"), 
    
    Input("gen-subject-dropdown", "value"),
    Input("gen-positive-dropdown", "value"),
    Input("gen-negative-dropdown", "value"),
    Input("gen-method-selector", "value"),
)
def toggle_other_fields(subject_val, pos_val, neg_val, method_val):
    subj_other = (subject_val == 'other')
    pos_other = (pos_val == 'other')
    neg_other = (neg_val == 'other')
    pos_slider_open = bool(pos_val)
    neg_slider_open = bool(neg_val)
    
    is_standard = (method_val == "standard")
    is_paired = (method_val == "paired")
    
    return subj_other, pos_other, neg_other, pos_slider_open, neg_slider_open, is_standard, is_paired


@callback(
    Output("output-image-upload", "children", allow_duplicate=True),
    Output("current-image-store", "data", allow_duplicate=True),
    Output("chat-history", "data", allow_duplicate=True), 
    
    Input("btn-generate-style", "n_clicks"),
    State("current-image-store", "data"),
    State("gen-subject-dropdown", "value"),
    State("gen-subject-input", "value"),
    State("gen-positive-dropdown", "value"),
    State("gen-positive-input", "value"),
    State("gen-negative-dropdown", "value"),
    State("gen-negative-input", "value"),
    State("gen-positive-weight", "value"),
    State("gen-negative-weight", "value"),
    State("gen-method-selector", "value"),   
    State("gen-pair-input", "contents"),     
    State("gen-pair-output", "contents"),    
    State("output-image-upload", "children"),
    State("chat-history", "data"), 
    prevent_initial_call=True
)
def generate_image(n_clicks, current_image_data, 
                   sub_drop, sub_txt, 
                   pos_drop, pos_txt, 
                   neg_drop, neg_txt,
                   pos_weight, neg_weight,
                   method_val, pair_input, pair_output, 
                   current_children, history):
    
    if not current_image_data:
        return dbc.Alert("No reference image found! Please upload one first.", color="warning"), no_update, no_update

    if current_children is None: current_children = []
    if not isinstance(current_children, list): current_children = [current_children]
    current_children = [c for c in current_children if not (isinstance(c, dict) and c.get('props', {}).get('id') == "welcome-message")]
    
    if history is None: history = []

    final_subject = sub_txt if sub_drop == 'other' else sub_drop
    final_pos = pos_txt if pos_drop == 'other' else pos_drop
    final_neg = neg_txt if neg_drop == 'other' else neg_drop
    actual_pos_weight = pos_weight if pos_weight is not None else 5
    actual_neg_weight = -abs(neg_weight) if neg_weight is not None else -5

    # Logic Branch: Paired vs Standard
    if method_val == "paired":
        new_generated_image = api.generate_with_style(
            current_image_data, final_subject, final_pos, final_neg, 
            actual_pos_weight, actual_neg_weight, 
            example_pair=(pair_input, pair_output), 
            history=history
        )
        styled_prompt_text = f"Processed {final_subject} using the uploaded Input→Output visual task."
    else:
        new_generated_image = api.generate_with_style(
            current_image_data, final_subject, final_pos, final_neg, 
            actual_pos_weight, actual_neg_weight,
            history=history
        )
        styled_prompt_text = f"Generated {final_subject} in the style of the selected image."

    if new_generated_image:
        save_file_to_disk(new_generated_image, "styled_result.png")

    if final_pos: styled_prompt_text += f" Include: {final_pos}."
    if final_neg: styled_prompt_text += f" Avoid: {final_neg}."

    visual_layout = html.Div([
        html.Div([
            html.H3("Style/Transformation Result", className="fw-bold", style={"color": "black", "marginBottom": "0"}),
            html.P(styled_prompt_text, className="fw-light", style={"color": "black", "fontSize": "1.2rem"}),
        ], style={
            "backgroundColor": "#ECE8E5", "padding": "20px", "borderRadius": "15px", 
            "display": "inline-block", "marginBottom": "25px",
        }),
        html.Div(html.Img(src=new_generated_image, style={"width": "75%", "border": "20px solid #ECE8E5", "borderRadius": "8px"})),
    ], style={"textAlign": "center", "marginBottom": "50px"})
    
    history.append({"role": "user", "content": styled_prompt_text})
    history.append({"role": "assistant", "content": "I generated a style-transferred image."})
    
    return current_children + [visual_layout], new_generated_image, history

# --- Preview Callback for Accordion ---
@callback(
    Output("gen-pair-input-preview", "children"),
    Output("gen-pair-output-preview", "children"),
    Input("gen-pair-input", "contents"),
    Input("gen-pair-output", "contents"),
    State("gen-pair-input", "filename"),
    State("gen-pair-output", "filename"),
)
def update_paired_previews(input_content, output_content, input_name, output_name):
    def render_preview(content, name):
        if content is None:
            return None
        save_file_to_disk(content, name)
        return html.Div([
            html.Img(src=content, style={"height": "40px", "width": "auto", "marginRight": "10px", "borderRadius": "4px"}),
            html.Span(name, style={"fontSize": "0.7rem", "overflow": "hidden", "textOverflow": "ellipsis", "whiteSpace": "nowrap", "maxWidth": "100px"})
        ], style={"display": "flex", "alignItems": "center", "justifyContent": "center", "marginTop": "5px"})

    return render_preview(input_content, input_name), render_preview(output_content, output_name)