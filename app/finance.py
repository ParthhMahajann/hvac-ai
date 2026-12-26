from math import ceil
def calculator(fee,cost,value,direct,enhanced,usual,enhanced_paid,usual_paid):
    if enhanced<=0 or usual<=0 or not 0<=enhanced_paid<=enhanced or not 0<=usual_paid<=usual:
        return {'reliable':False,'reason':'Missing or invalid comparison'}
    margin=value-direct
    lift=enhanced_paid/enhanced-usual_paid/usual
    extra=lift*enhanced
    return {'reliable':True,'lift_pp':round(lift*100,6),'extra_jobs':round(extra,6),'net_contribution':round(extra*margin-fee-cost),'break_even':ceil((fee+cost)/margin) if margin>0 else None}
