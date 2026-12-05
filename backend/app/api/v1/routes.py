import json
from fastapi import APIRouter, HTTPException, Request
from backend.app.schemas.simulation import RunRequest
from backend.app.services.simulation import ROOT,SCENARIOS,REPORTS,BusyError

router=APIRouter()

@router.get('/health')
def health():return {'status':'ok','mode':'local research prototype'}

@router.get('/scenarios')
def scenarios():
    return {key:json.loads((ROOT/'configs/scenarios'/name).read_text()) for key,name in SCENARIOS.items()}

@router.post('/runs',status_code=201)
def run(payload:RunRequest,request:Request):
    try:return request.app.state.runs.run(payload)
    except BusyError as exc:raise HTTPException(409,str(exc)) from exc
    except ValueError as exc:raise HTTPException(422,str(exc)) from exc

@router.get('/runs/{run_id}')
def get_run(run_id:str,request:Request):
    result=request.app.state.runs.get(run_id)
    if result is None:raise HTTPException(404,'Run not found or evicted')
    return result

@router.get('/reports')
def reports():return {'reports':list(REPORTS)}

@router.get('/reports/{report_id}')
def report(report_id:str):
    if report_id not in REPORTS:raise HTTPException(404,'Unknown report')
    path=ROOT/REPORTS[report_id]
    if not path.exists():raise HTTPException(404,'Report not generated')
    return json.loads(path.read_text())
