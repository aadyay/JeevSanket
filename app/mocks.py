"""Stable sample payloads used by the union/extra mock routes in A1."""
from .config import DISCLAIMER

def union_cases(): return {'items':[{'case_id':'C-DEMO-01','animal_id':'TAG001','level':'amber','urgent':True,'status':'open','village_id':'V01','created_at':'2026-01-01T09:00:00+00:00'}]}
def union_alerts(): return {'items':[{'alert_id':'AL-DEMO-01','cluster':'Simulated cluster','village_ids':['V01','V02'],'case_ids':['C-DEMO-01'],'first_case_at':'2026-01-01T09:00:00+00:00','fired_at':'2026-01-01T10:00:00+00:00','simulated':True}]}
def union_payouts(): return {'items':[{'payout_id':'PO-DEMO-01','case_id':'C-DEMO-01','paravet_id':'U-P01','amount':75,'status':'pending_union_approval','created_at':'2026-01-01T09:00:00+00:00'}]}
def union_roi(): return {'animals':100,'annual_fee_per_animal':60,'estimated_visits':25,'visit_pay':75,'estimated_annual_cost':7875,'loss_avoided_per_case':200,'simulated':True}
def union_benchmarks(): return {'triage':{'label':'starter placeholder','cases_tested':0},'routing':{'baseline_km':0,'total_km':0},'outbreak':{'simulated':True,'reporting_delay_days':[0,1,2,3]}}
def photo(case_id): return {'case_id':case_id,'photo_path':'uploads/demo-photo-placeholder.jpg','status':'simulated','message':DISCLAIMER}
def reminders(): return {'items':[]}
def fastforward(days): return {'days_advanced':days,'followups_created':0,'notifications_sent':0,'message':'Demo clock advanced. This is guidance, not a diagnosis.'}
def reset(): return {'reset':True,'message':'Demo reset requested.'}
def seed_outbreak(): return {'seeded':True,'simulated':True,'alert':union_alerts()['items'][0]}

# Aadya endpoint examples (kept here as contract fixtures for future client work).
def login(): return {'access_token':'SIMULATED_TOKEN','token_type':'bearer','user':{'user_id':'U-F01','role':'farmer','name':'Demo Farmer 1','village_id':'V01'}}
def me(): return {'user_id':'U-F01','role':'farmer','name':'Demo Farmer 1','village_id':'V01'}
def villages(): return {'items':[{'village_id':'V01','name':'Simulated Village 1','lat':15.20,'lon':75.70,'simulated':True}]}
def intake(): return {'case_id':'CASE-DEMO-01','symptoms':['not_eating','milk_drop_or_blood'],'heard_text':'cow not eating, milk is low','modifiers':[],'confidence':0.85,'confirmed':False}
def confirmation(): return {'case_id':'CASE-DEMO-01','level':'amber','urgent':True,'reasons':['Reported signs need timely review'],'message':'Please contact a paravet. '+DISCLAIMER,'next':'paravet','ask_again':False}
def animal(): return {'animal_id':'TMP-DEMO01','id_type':'temporary','nickname':'Demo cow','species':'cow','owner_user_id':'U-F01','village_id':'V01'}
def case(): return {'case_id':'CASE-DEMO-01','animal_id':'TAG001','village_id':'V01','symptoms':['not_eating'],'modifiers':[],'confidence':0.85,'confirmed':False,'level':None,'urgent':None,'reasons':[],'message':'','status':'draft','created_at':'2026-01-01T09:00:00+00:00'}
def queue(): return {'items':[{'order':1,'case_id':'CASE-DEMO-01','animal_id':'TAG001','level':'amber','urgent':True,'heard_text':'cow not eating','village':{'name':'Simulated Village 1','lat':15.20,'lon':75.70},'leg_km':0.0}],'total_km':0.0,'baseline_km':0.0}
def notification(): return {'notification_id':'NT-DEMO01','to_user_id':'U-P01','case_id':'CASE-DEMO-01','message':'A new simulated case is ready. '+DISCLAIMER,'channel':'in_app','status':'sent','created_at':'2026-01-01T09:00:00+00:00','acknowledged_at':None}
def payout(): return {'payout_id':'PO-DEMO01','case_id':'CASE-DEMO-01','paravet_id':'U-P01','amount':75,'status':'pending_family_confirmation','created_at':'2026-01-01T09:00:00+00:00'}
def history(): return {'animal':animal(),'events':[],'reminders':[]}
