
"""Period over period emissions comparison."""
def compare(current, prior):
    if prior<0 or current<0: raise ValueError("totals must be non-negative")
    delta=round(current-prior,2)
    pct=None if prior==0 else round(delta/prior*100,2)
    return {"current":current,"prior":prior,"delta":delta,"pct_change":pct}
def direction(cmp): return "up" if cmp["delta"]>0 else ("down" if cmp["delta"]<0 else "flat")
