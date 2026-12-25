"""Validate an emissions ledger before it becomes a disclosure."""
REQUIRED=["scope","category","activity","unit","factor","factor_source","owner","period"]
def validate(rows):
    errors=[]
    for i,r in enumerate(rows,1):
        for f in REQUIRED:
            if r.get(f) in (None,""): errors.append(f"row {i}: missing {f}")
        if r.get("scope") not in (1,2,3,"1","2","3"): errors.append(f"row {i}: scope must be 1, 2 or 3")
        try:
            if float(r.get("activity",0))<0: errors.append(f"row {i}: activity cannot be negative")
            if float(r.get("factor",0))<=0: errors.append(f"row {i}: factor must be positive")
        except (TypeError,ValueError): errors.append(f"row {i}: activity and factor must be numbers")
    return errors
def total_tco2e(rows):
    return round(sum(float(r["activity"])*float(r["factor"]) for r in rows)/1000,4)
