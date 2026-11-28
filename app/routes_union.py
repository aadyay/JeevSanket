"""Kavya-owned union routes. A1 provides stable mock responses until her merge."""
from fastapi import APIRouter, Depends, HTTPException
from .auth import require_role
from . import mocks, db
router=APIRouter()
@router.get('/union/cases')
def cases(user=Depends(require_role('union'))): return mocks.union_cases()
@router.get('/union/alerts')
def alerts(user=Depends(require_role('union'))): return mocks.union_alerts()
@router.get('/union/payouts')
def payouts(user=Depends(require_role('union'))): return {'items':db.list_payouts()} if db.list_payouts() else mocks.union_payouts()
@router.post('/union/payouts/{payout_id}/approve')
def approve(payout_id:str,user=Depends(require_role('union'))):
    p=db.get_payout(payout_id)
    if not p: raise HTTPException(404,'Payout not found')
    if p['status']!='pending_union_approval': raise HTTPException(409,'Payout is not awaiting union approval')
    return db.set_payout_status(payout_id,'approved')
@router.get('/union/roi')
def roi(user=Depends(require_role('union'))): return mocks.union_roi()
@router.get('/union/benchmarks')
def benchmarks(user=Depends(require_role('union'))): return mocks.union_benchmarks()
