"""Placeholder for Kavya's ROI module; estimates must be labelled simulated."""
def compute(animals, loss_avoided, fee, visit_rate, visit_pay):
    count=len(animals); visits=count*visit_rate
    return {'animal_count':count,'annual_fee_total':count*fee,'estimated_visits':visits,'estimated_visit_cost':visits*visit_pay,'estimated_annual_cost':count*fee+visits*visit_pay,'loss_avoided_per_case':loss_avoided,'simulated':True}
