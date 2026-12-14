import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch
import httpx
from backend.app.main import create_app

ROOT=Path(__file__).resolve().parents[2]

class PublicDemoTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        with patch.dict(os.environ, {'GRID_ACCORD_DEMO_MODE':'1'}):
            self.app=create_app()
        self.client=httpx.AsyncClient(transport=httpx.ASGITransport(app=self.app),base_url='http://test')
    async def asyncTearDown(self):await self.client.aclose()
    async def test_rejects_custom_network_and_unknown_forecast(self):
        s=json.loads((ROOT/'configs/scenarios/shared_network.json').read_text())
        s['grid_limit_kw']=100
        r=await self.client.post('/api/v1/runs',json={'scenario':s})
        self.assertEqual(r.status_code,422)
        r=await self.client.post('/api/v1/runs',json={'policy':'rolling','forecast_pv_kw':[0]*32,'actual_pv_kw':[0]*32})
        self.assertEqual(r.status_code,422)
    async def test_cache_and_persistence_adapter(self):
        class Store:
            def __init__(self):self.records={}
            def put(self,record):self.records[record['id']]=record
            def get(self,key):return self.records.get(key)
        self.app.state.runs.store=Store()
        r=(await self.client.post('/api/v1/runs',json={'policy':'coordinated'})).json()
        cached=(await self.client.post('/api/v1/runs',json={'policy':'coordinated'})).json()
        self.assertNotEqual(r['id'],cached['id'])
        self.assertEqual(r['result'],cached['result'])
        self.app.state.runs.runs.clear()
        self.assertEqual((await self.client.get('/api/v1/runs/'+r['id'])).json(),r)
    async def test_global_rate_limit(self):
        for _ in range(40):
            r=await self.client.post('/api/v1/runs',json={'policy':'coordinated'})
            self.assertEqual(r.status_code,201)
        r=await self.client.post('/api/v1/runs',json={'policy':'coordinated'})
        self.assertEqual(r.status_code,429)
        self.assertEqual(r.headers['retry-after'],'60')


class PooledConnectionTests(unittest.TestCase):
    def test_timeout_is_transaction_local_not_startup_option(self):
        from backend.app.services.storage import PostgresRunStore
        from unittest.mock import MagicMock
        store=object.__new__(PostgresRunStore)
        store.dsn='postgresql://test.invalid/example'
        conn=MagicMock()
        with patch('backend.app.services.storage.psycopg.connect', return_value=conn) as connect:
            self.assertIs(store.connect(),conn)
        connect.assert_called_once_with(store.dsn,connect_timeout=15)
        conn.execute.assert_called_once_with("SELECT set_config('statement_timeout', '10000', true)")
