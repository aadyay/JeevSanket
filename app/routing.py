"""Placeholder for Kavya's route-ordering module; do not use for production routing."""
def order_queue(cases, start=None):
    items=[{'case_id':c.get('case_id'),'order':i+1,'leg_km':0.0} for i,c in enumerate(cases)]
    return {'items':items,'total_km':0.0,'baseline_km':0.0}
