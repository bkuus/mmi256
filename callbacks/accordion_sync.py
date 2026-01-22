from dash import callback, Output, Input, no_update, ctx

@callback(
    Output("accordion-style", "active_item"),
    Output("accordion-find", "active_item"),
    Output("accordion-cot", "active_item"),
    Output("accordion-reasoning", "active_item"),
    
    Input("accordion-style", "active_item"),
    Input("accordion-find", "active_item"),
    Input("accordion-cot", "active_item"),
    Input("accordion-reasoning", "active_item"),
)
def sync_accordions(style_item, find_item, cot_item, reas_item):
    """
    Ensures that only one accordion is open at a time.
    When one accordion opens (value becomes truthy/item-0), 
    we explicitly set the others to None (closed).
    """
    if not ctx.triggered:
        return no_update, no_update, no_update, no_update
        
    triggered_id = ctx.triggered_id
    
    # If the triggered accordion is OPENING (item is not None), close the others.
    if triggered_id == "accordion-style" and style_item:
        return style_item, None, None, None
        
    if triggered_id == "accordion-find" and find_item:
        return None, find_item, None, None
        
    if triggered_id == "accordion-cot" and cot_item:
        return None, None, cot_item, None
        
    if triggered_id == "accordion-reasoning" and reas_item:
        return None, None, None, reas_item

    return no_update, no_update, no_update, no_update