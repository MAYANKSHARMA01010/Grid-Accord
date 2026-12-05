import json
import unittest
from pathlib import Path
import httpx
from backend.app.main import create_app

ROOT=Path(__file__).resolve().parents[2]

class ApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.app=create_app()
        self.client=httpx.AsyncClient(transport=httpx.ASGITransport(app=self.app),base_url='http://test')
    async def asyncTearDown(self):await self.client.aclose()
    async def test_health_scenarios_and_reports(self):
        self.assertEqual((await self.client.get('/api/v1/health')).status_code,200)
        self.assertIn('shared_network',(await self.client.get('/api/v1/scenarios')).json())
        self.assertEqual((await self.client.get('/api/v1/reports/audit')).status_code,200)
        self.assertEqual((await self.client.get('/api/v1/reports/unknown')).status_code,404)
    async def test_run_retrieve_and_eviction(self):
        response=await self.client.post('/api/v1/runs',json={'policy':'optimised'})
        self.assertEqual(response.status_code,201,response.text)
        record=response.json();self.assertEqual(record['result']['vehicles_ready'],6)
        self.assertEqual((await self.client.get('/api/v1/runs/'+record['id'])).json(),record)
        self.assertEqual((await self.client.get('/api/v1/runs/missing')).status_code,404)
        for i in range(20):
            r=await self.client.post('/api/v1/runs',json={'policy':'baseline','scenario_id':'three_buildings'})
            self.assertEqual(r.status_code,201)
        self.assertEqual((await self.client.get('/api/v1/runs/'+record['id'])).status_code,404)
    async def test_reject_bad_inputs_and_unknown_fields(self):
        for payload in [{'policy':'unknown'},{'policy':'baseline'},{'path':'/etc/passwd'},
                        {'policy':'rolling'},{'policy':'rolling','forecast_pv_kw':[0],'actual_pv_kw':[0]},
                        {'forecast_pv_kw':[1]}]:
            self.assertEqual((await self.client.post('/api/v1/runs',json=payload)).status_code,422)
        s=json.loads((ROOT/'configs/scenarios/shared_network.json').read_text())
        for mutate in ('duplicate','pv','booking','battery'):
            bad=json.loads(json.dumps(s))
            if mutate=='duplicate':bad['vehicles'][1]['id']=bad['vehicles'][0]['id']
            if mutate=='pv':bad['buildings'][0]['pv_kw']=[-1]*32
            if mutate=='booking':bad['vehicles'][0]['departure_slot']=100
            if mutate=='battery':bad['battery']['initial_kwh']=100
            self.assertEqual((await self.client.post('/api/v1/runs',json={'scenario':bad})).status_code,422)
    async def test_busy_returns_conflict_and_releases(self):
        self.app.state.runs.execution.acquire()
        try:self.assertEqual((await self.client.post('/api/v1/runs',json={})).status_code,409)
        finally:self.app.state.runs.execution.release()
        self.assertEqual((await self.client.post('/api/v1/runs',json={})).status_code,201)
    async def test_rolling_adapter(self):
        payload={'policy':'rolling','forecast_pv_kw':[0]*32,'actual_pv_kw':[0]*32}
        r=await self.client.post('/api/v1/runs',json=payload)
        self.assertEqual(r.status_code,201,r.text)
        self.assertEqual(r.json()['result']['replans'],32)
