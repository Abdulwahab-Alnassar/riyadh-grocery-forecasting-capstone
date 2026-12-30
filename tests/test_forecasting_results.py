"""Recompute key statistics from the exported forecasting artifacts."""
import ast
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
MODELS = {"Seasonal Naive", "Holt-Winters", "Theta", "SARIMA", "Prophet", "LightGBM"}
METHODS = {"LightGBM conformal", "SARIMA native", "Prophet native", "Theta native", "LightGBM quantile"}
def read(name, **kw): return pd.read_csv(R / name, **kw)
def wape(p): return 100 * (p.actual-p.prediction).abs().sum()/p.actual.abs().sum()

def test_dataset():
    f=ROOT/"data"/"riyadh_grocery.csv"
    assert hashlib.sha256(f.read_bytes()).hexdigest()=="b19ad57eebc2ee88fc1508d8bc5312a1346a16d1166ead5b91ad0bfe7a8347d3"
    d=pd.read_csv(f,parse_dates=["date"])
    assert len(d)==1096 and d.date.is_unique and d.units_sold.ge(0).all()
    assert d.date.tolist()==list(pd.date_range("2023-01-01","2025-12-31",freq="D"))

@pytest.mark.parametrize("prefix,n",[("selection",5),("rolling",5),("calibration",6)])
def test_forecast_origins(prefix,n):
    b=read(f"{prefix}_fold_boundaries.csv",parse_dates=["train_start","train_end","test_start","test_end"])
    p=read(f"{prefix}_predictions.csv",parse_dates=["origin","date"])
    assert len(b)==n and set(p.model)==MODELS
    assert (b.train_end+pd.Timedelta(days=1)==b.test_start).all()
    assert (b.test_end-b.test_start).dt.days.eq(27).all()
    assert p.groupby(["model","fold"]).size().eq(28).all()
    assert p.groupby(["model","fold"]).date.nunique().eq(28).all()
    assert (p.origin<p.date).all() and np.isfinite(p.prediction).all()
    for row in b.itertuples():
        fold=p[p.fold==row.fold]
        assert fold.origin.eq(row.train_end).all()
        assert fold.date.min()==row.test_start and fold.date.max()==row.test_end
    if prefix=="rolling": assert b.train_n.eq(730).all()
    else: assert b.train_start.nunique()==1

def test_matched_windows():
    e=read("selection_fold_boundaries.csv")
    r=read("rolling_fold_boundaries.csv")
    pd.testing.assert_frame_equal(e[["test_start","test_end"]],r[["test_start","test_end"]])

def test_separate_test():
    sel=read("selection_fold_boundaries.csv")
    cal=read("calibration_fold_boundaries.csv")
    final=read("final_test_predictions.csv")
    assert sel.test_end.max()<cal.test_start.min() and cal.test_end.max()<final.date.min()
    assert final.date.nunique()==28 and set(final.model)==MODELS

@pytest.mark.parametrize("window,prefix",[("expanding","selection"),("rolling","rolling")])
def test_window_metrics(window,prefix):
    p=read(f"{prefix}_predictions.csv")
    table=read("window_comparison.csv").query("window == @window").set_index("model")
    assert set(table.index)==MODELS
    for name,group in p.groupby("model"):
        row=table.loc[name]
        assert np.isclose(row.WAPE_pct,wape(group))
        assert np.isclose(row.MAE,(group.actual-group.prediction).abs().mean())
        assert np.isclose(row.RMSE,np.sqrt(np.mean((group.actual-group.prediction)**2)))
        mase=[np.mean(np.abs(f.actual-f.prediction))/f.seasonal_scale.iloc[0] for _,f in group.groupby("fold")]
        assert np.isclose(row.mean_fold_MASE_s7,np.mean(mase))

def test_sarima_grid():
    g=read("sarima_aic_grid.csv")
    c=json.loads((R/"run_config.json").read_text())
    valid=g[g.converged & np.isfinite(g.aic)].sort_values("aic")
    assert len(g)==24 and len(valid)>0
    assert tuple(c["sarima_order"])==ast.literal_eval(valid.iloc[0].order)
    assert tuple(c["sarima_seasonal_order"])==ast.literal_eval(valid.iloc[0].seasonal_order)
    assert read("sarima_ljung_box.csv").lb_pvalue.between(0,1).all()

def test_frozen_selection():
    s=read("selection_summary.csv").set_index("model")
    order=["Seasonal Naive","Holt-Winters","Theta","SARIMA","Prophet","LightGBM"]
    expected=next(m for m in order if s.loc[m].WAPE_pct <= s.WAPE_pct.min()*1.02)
    config=json.loads((R/"run_config.json").read_text())
    final=read("final_test_metrics.csv")
    assert config["selected_before_calibration"]==expected
    assert final.loc[final.selected_before_test,"model"].tolist()==[expected]

def test_calibration_ranks():
    p=read("calibration_predictions.csv")
    r=read("calibration_radii.csv")
    assert len(r)==len(MODELS)*4
    for name,group in r.groupby("model"):
        prev=0
        for row in group.sort_values("band").itertuples():
            errors=np.sort(p[(p.model==name)&(p.band==row.band)].absolute_error)
            assert len(errors)==42 and row.rank==int(np.ceil(43*.9))
            assert np.isclose(row.raw_radius,errors[row.rank-1])
            assert np.isclose(row.used_radius,max(prev,row.raw_radius))
            prev=row.used_radius

def test_final_metrics():
    p=read("final_test_predictions.csv")
    table=read("final_test_metrics.csv").set_index("model")
    for name,g in p.groupby("model"):
        assert len(g)==28 and (g.lower_90<=g.prediction).all() and (g.prediction<=g.upper_90).all()
        row=table.loc[name]
        assert np.isclose(row.WAPE_pct,wape(g))
        assert np.isclose(row.MAE,np.mean(np.abs(g.actual-g.prediction)))
        assert np.isclose(row.RMSE,np.sqrt(np.mean((g.actual-g.prediction)**2)))
        assert np.isclose(row.coverage_pct,100*((g.actual>=g.lower_90)&(g.actual<=g.upper_90)).mean())
        assert np.isclose(row.mean_interval_width,(g.upper_90-g.lower_90).mean())

@pytest.mark.parametrize("method", sorted(METHODS))
def test_interval_method(method):
    p=read("interval_predictions.csv").query("method == @method")
    r=read("interval_comparison.csv").set_index("method").loc[method]
    f=read("final_test_predictions.csv")
    assert len(p)==28 and p.date.tolist()==f.loc[f.model == r.model,"date"].tolist()
    assert np.isfinite(p[["lower_90","upper_90"]]).all().all()
    assert (p.lower_90<=p.upper_90).all() and p.lower_90.ge(0).all()
    assert np.isclose(r.coverage_pct,100*((p.actual>=p.lower_90)&(p.actual<=p.upper_90)).mean())
    assert np.isclose(r.mean_width,(p.upper_90-p.lower_90).mean())
    if method=="LightGBM quantile":
        for col,q,out in [("lower_90",.05,"pinball_lower"),("upper_90",.95,"pinball_upper")]:
            e=p.actual-p[col]
            assert np.isclose(r[out],np.maximum(q*e,(q-1)*e).mean())

def test_recursive_features():
    for name,point in [("recursive_feature_audit.csv","prediction"),("quantile_recursive_audit.csv","point_prediction")]:
        r=read(name)
        assert len(r)==28
        np.testing.assert_allclose(r.lag_1.iloc[1:],r[point].iloc[:-1])

def test_future_forecast():
    f=read("next_28_day_forecast.csv",parse_dates=["date","forecast_origin"])
    assert f.date.tolist()==list(pd.date_range("2026-01-01",periods=28,freq="D"))
    assert f.forecast_origin.eq(pd.Timestamp("2025-12-31")).all()
    assert (f.lower_90<=f.prediction).all() and (f.prediction<=f.upper_90).all()

def test_export_integrity():
    checks=read("integrity_checks.csv")
    assert len(checks)>=19 and checks.passed.all()
