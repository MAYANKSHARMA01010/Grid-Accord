"""Daily midnight forecasts: interval-average targets and strictly past-day inputs."""
import numpy as np
import pandas as pd

LAGS = (96, 192, 672)


def features(series):
    if not series.index.is_unique or not series.index.is_monotonic_increasing:
        raise ValueError('Unique sorted timestamps required')
    if not series.index.to_series().diff().iloc[1:].eq(pd.Timedelta(minutes=15)).all():
        raise ValueError('Regular 15-minute grid required')
    frame = pd.DataFrame({f'lag_{lag}': series.shift(lag) for lag in LAGS})
    slot = series.index.hour * 4 + series.index.minute / 15
    for harmonic in (1, 2):
        frame[f'sin_day_{harmonic}'] = np.sin(2*np.pi*harmonic*slot/96)
        frame[f'cos_day_{harmonic}'] = np.cos(2*np.pi*harmonic*slot/96)
    frame['sin_week'] = np.sin(2*np.pi*series.index.day_of_week/7)
    frame['cos_week'] = np.cos(2*np.pi*series.index.day_of_week/7)
    frame['sin_year'] = np.sin(2*np.pi*series.index.day_of_year/365.25)
    frame['cos_year'] = np.cos(2*np.pi*series.index.day_of_year/365.25)
    return frame


def fit(x, y, alpha):
    mean=x.mean(axis=0); scale=x.std(axis=0); scale[scale < 1e-12]=1
    z=np.column_stack([np.ones(len(x)),(x-mean)/scale])
    penalty=np.eye(z.shape[1])*alpha; penalty[0,0]=0
    weights=np.linalg.solve(z.T@z+penalty,z.T@y)
    return mean,scale,weights


def predict(model,x):
    mean,scale,weights=model
    return np.column_stack([np.ones(len(x)),(x-mean)/scale])@weights


def metrics(y,p):
    error=np.asarray(p)-np.asarray(y)
    return {'rows':len(error),'mae':float(np.mean(np.abs(error))), 'rmse':float(np.sqrt(np.mean(error**2))), 'bias':float(np.mean(error))}


def benchmark(series, validation_start, test_start, nonnegative=False):
    frame=features(series); y=series.to_numpy(dtype=float); x=frame.to_numpy(dtype=float)
    usable=np.isfinite(y)&np.isfinite(x).all(axis=1)
    train=usable&(series.index<validation_start)
    validation=usable&(series.index>=validation_start)&(series.index<test_start)
    test=usable&(series.index>=test_start)
    if min(train.sum(),validation.sum(),test.sum())<96:
        raise ValueError('Insufficient chronological coverage')
    clip=lambda p: np.maximum(p,0) if nonnegative else p
    choices=[]
    for alpha in (0.1,1.0,10.0,100.0):
        model=fit(x[train],y[train],alpha)
        choices.append((metrics(y[validation],clip(predict(model,x[validation])))['mae'],alpha))
    _,alpha=min(choices)
    model=fit(x[train|validation],y[train|validation],alpha)
    ridge=clip(predict(model,x[test])); daily=x[test,0]; weekly=x[test,2]
    result=pd.DataFrame({'actual':y[test], 'same_time_yesterday':daily, 'same_time_last_week':weekly,
                         'ridge':ridge},index=series.index[test])
    summary={'alpha_selected_on_validation':alpha,'train_rows':int(train.sum()),'validation_rows':int(validation.sum()),
             'test_candidate_rows':int((series.index>=test_start).sum()),'test_rows_scored':int(test.sum()),
             'test_start':result.index[0].isoformat(),'test_end':result.index[-1].isoformat(),
             'metrics':{col:metrics(result.actual,result[col]) for col in result.columns if col!='actual'}}
    summary['monthly_metrics']={str(month):{col:metrics(group.actual,group[col]) for col in result.columns if col!='actual'} for month,group in result.groupby(result.index.strftime('%Y-%m'))}
    return summary,result
