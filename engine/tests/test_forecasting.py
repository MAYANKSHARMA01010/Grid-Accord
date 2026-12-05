import importlib.util
from pathlib import Path
import unittest
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('forecast',ROOT/'engine/src/grid_accord/forecasting/day_ahead.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class ForecastTests(unittest.TestCase):
    def test_daily_issue_inputs_are_available(self):
        index=pd.date_range('2024-01-01',periods=96*20,freq='15min',tz='UTC')
        y=pd.Series(np.arange(len(index),dtype=float),index=index)
        x=m.features(y)
        for t in index[96*7:]:
            for lag in m.LAGS:
                source=t-pd.Timedelta(minutes=15*lag)
                self.assertLessEqual(source+pd.Timedelta(minutes=15),t.normalize())
                self.assertEqual(x.loc[t,f'lag_{lag}'],y.loc[source])

    def test_future_targets_do_not_change_same_day_predictions(self):
        idx=pd.date_range('2024-01-01',periods=96*50,freq='15min')
        y=pd.Series(10+np.sin(np.arange(len(idx))*2*np.pi/96),index=idx)
        val=idx[96*25];test=idx[96*35]
        _,a=m.benchmark(y,val,test)
        changed=y.copy();changed.loc[test:test+pd.Timedelta(hours=23,minutes=45)]+=100
        _,b=m.benchmark(changed,val,test)
        np.testing.assert_allclose(a.loc[test:test+pd.Timedelta(hours=23,minutes=45),'ridge'],b.loc[test:test+pd.Timedelta(hours=23,minutes=45),'ridge'])

    def test_missing_holdout_not_filled(self):
        idx=pd.date_range('2024-01-01',periods=96*50,freq='15min')
        y=pd.Series(np.sin(np.arange(len(idx))/10),index=idx);point=idx[96*40];y.loc[point]=np.nan
        summary,pred=m.benchmark(y,idx[96*25],idx[96*35])
        self.assertNotIn(point,pred.index)
        self.assertLess(summary['test_rows_scored'],summary['test_candidate_rows'])
