import dash_bootstrap_components as dbc
from dash import html, dcc

def create_gallery_modal():
    return dbc.Modal(
        [
            # Header
            dbc.ModalHeader(
                dbc.ModalTitle("Photo History", className="fw-bold", style={"color": "black"}), 
                close_button=True
            ),

            # Body
            dbc.ModalBody([
                html.H6("Select an image to load it", className="mb-3 text-muted", style={"fontSize": "0.9rem"}),
                
                dcc.Loading(
                    id="loading-gallery",
                    type="circle",
                    color="black", 
                    children=html.Div(id='gallery-container', style={
                        'display': 'grid',
                        'gridTemplateColumns': 'repeat(3, 1fr)', 
                        'gap': '15px',
                        'padding': '10px'
                    }) 
                )
            ]),
            
            # Footer
            dbc.ModalFooter(
                dbc.Button(
                    "Close", 
                    id="close-gallery-btn", 
                    className="ms-auto fw-bold", 
                    n_clicks=0,
                    color="light", 
                    style={
                        "border": "3px solid black",
                        "backgroundColor": "white", 
                        "color": "black",
                        "borderRadius": "10px",
                        "minWidth": "100px"
                    }
                )
            ),
        ],
        id="gallery-modal",
        size="lg",           
        is_open=False,       
        scrollable=True,     
        centered=True        
    )