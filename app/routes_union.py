"""Kavya-owned union routes.

Union routes use real database/intelligence outputs when available and keep
explicitly simulated fallbacks for the demo.
"""

from fastapi import APIRouter, Depends, HTTPException

from .auth import require_role
from . import db, mocks, roi, outbreak, routing, config

router = APIRouter()


@router.get('/union/cases')
def cases(user=Depends(require_role('union'))):
    items = db.list_cases()
    if not items:
        return mocks.union_cases()

    return {
        'items': [
            {
                'case_id': case['case_id'],
                'animal_id': case['animal_id'],
                'level': case['level'],
                'urgent': case['urgent'],
                'status': case['status'],
                'village_id': case['village_id'],
                'created_at': case['created_at'],
            }
            for case in items
        ]
    }


@router.get('/union/alerts')
def alerts(user=Depends(require_role('union'))):
    events = []

    for case in db.list_cases():
        events.append({
            'case_id': case['case_id'],
            'village_id': case['village_id'],
            'type': 'case',
            'created_at': case['created_at'],
        })

    detected = outbreak.detect(events, db.now())
    if detected:
        return {'items': detected}

    return mocks.union_alerts()


@router.get('/union/payouts')
def payouts(user=Depends(require_role('union'))):
    items = db.list_payouts()
    return {'items': items} if items else mocks.union_payouts()


@router.post('/union/payouts/{payout_id}/approve')
def approve(payout_id: str, user=Depends(require_role('union'))):
    payout = db.get_payout(payout_id)

    if not payout:
        raise HTTPException(404, 'Payout not found')

    if payout['status'] != 'pending_union_approval':
        raise HTTPException(
            409,
            'Payout is not awaiting union approval'
        )

    return db.set_payout_status(payout_id, 'approved')


@router.get('/union/roi')
def roi_summary(user=Depends(require_role('union'))):
    animals = db.list_animals()

    if not animals:
        return mocks.union_roi()

    return roi.compute(
        animals=animals,
        loss_avoided=config.LOSS_AVOIDED,
        fee=config.FEE,
        visit_rate=config.VISIT_RATE,
        visit_pay=config.VISIT_PAY,
    )


@router.get('/union/benchmarks')
def benchmarks(user=Depends(require_role('union'))):
    cases = db.list_cases()

    routing_result = routing.order_queue(cases)

    return {
        'triage': {
            'label': 'deterministic rule engine',
            'cases_tested': len(cases),
        },
        'routing': {
            'baseline_km': routing_result['baseline_km'],
            'total_km': routing_result['total_km'],
        },
        'outbreak': {
            'simulated': True,
            'reporting_delay_days': [0, 1, 2, 3],
        },
    }
