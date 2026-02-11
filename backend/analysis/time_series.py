import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
from statsmodels.tsa.stattools import adfuller, kpss
from statsmodels.graphics.tsaplots import plot_acf
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_absolute_error, mean_squared_error
import statsmodels.api as sm
from statsmodels.tsa.seasonal import STL
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

def extended_stationarity_check(series, seasonal_period=30, lags_acf=30):
    import warnings
    warnings.filterwarnings("ignore")
    import matplotlib.dates as mdates
    series = series.dropna().astype(float)
    results = {}
    def run_adf(x, regression='c'):
        try:
            out = adfuller(x, regression=regression, autolag='AIC')
            stat, p, nlags, nobs, crit, icbest = out
            return {
                'stat': stat, 'pvalue': p, 'usedlag': nlags,
                'nobs': nobs, 'crit': crit
            }
        except Exception as e:
            return {'error': str(e)}
    results['adf_c'] = run_adf(series, regression='c')
    results['adf_ct'] = run_adf(series, regression='ct')
    try:
        k_stat, k_p, k_lags, k_crit = kpss(series, regression='c', nlags="auto")
        results['kpss'] = {
            'stat': k_stat, 'pvalue': k_p, 'nlags': k_lags, 'crit': k_crit
        }
    except Exception as e:
        results['kpss'] = {'error': str(e)}
    roll_w = max(7, int(len(series) * 0.1))
    rolling_mean = series.rolling(window=roll_w).mean()
    rolling_std = series.rolling(window=roll_w).std()
    try:
        stl = STL(series, period=seasonal_period, robust=True)
        stl_res = stl.fit()
        stl_ok = True
        results['stl'] = {
            'seasonal_mean': float(stl_res.seasonal.mean()),
            'trend_mean': float(stl_res.trend.mean())
        }
    except Exception:
        stl_ok = False
        results['stl'] = {'error': 'STL failed'}
    diff1 = series.diff().dropna()
    results['adf_diff1'] = run_adf(diff1, regression='c')
    try:
        k_stat, k_p, _, _ = kpss(diff1, regression='c', nlags="auto")
        results['kpss_diff1'] = {'stat': k_stat, 'pvalue': k_p}
    except:
        results['kpss_diff1'] = {'error': 'KPSS diff1 failed'}
    if len(series) > seasonal_period * 2:
        sdiff = series.diff(seasonal_period).dropna()
        results['adf_seasonal_diff'] = run_adf(sdiff)
        try:
            k_stat, k_p, _, _ = kpss(sdiff, regression='c', nlags="auto")
            results['kpss_seasonal_diff'] = {'stat': k_stat, 'pvalue': k_p}
        except:
            results['kpss_seasonal_diff'] = {'error': 'KPSS seasonal failed'}
    else:
        results['adf_seasonal_diff'] = {'note': 'too short'}

    plt.style.use('seaborn-v0_8')
    safe_lags = min(lags_acf, len(series) // 2)
    n_plots = 3 + (1 if stl_ok else 0)
    fig, axes = plt.subplots(
        n_plots, 1,
        figsize=(16, 3.5 * n_plots),
        constrained_layout=True
    )
    if n_plots == 1:
        axes = [axes]
    for ax in axes:
        ax.grid(True, linestyle='--', linewidth=0.6, alpha=0.5)
        ax.tick_params(labelsize=10)
    idx = 0
    #Исходный ряд
    ax = axes[idx]; idx += 1
    ax.plot(series, label='Ряд', linewidth=2)
    ax.plot(rolling_mean, '--', label=f'Скользящее среднее ({roll_w})', linewidth=2)
    ax.plot(rolling_std, ':', label=f'Скользящее std ({roll_w})', linewidth=2)
    ax.set_title("Исходный временной ряд", fontsize=15)
    ax.legend(fontsize=10)
    #ACF
    ax = axes[idx]; idx += 1
    try:
        sm.graphics.tsa.plot_acf(series, lags=safe_lags, ax=ax)
        ax.set_title("ACF", fontsize=15)
    except Exception as e:
        ax.text(0.05, 0.5, f"ACF error: {e}")
    #PACF
    ax = axes[idx]; idx += 1
    try:
        sm.graphics.tsa.plot_pacf(series, lags=safe_lags, ax=ax, method='ywm')
        ax.set_title("PACF", fontsize=15)
    except Exception as e:
        ax.text(0.05, 0.5, f"PACF error: {e}")
    #STL
    if stl_ok:
        ax = axes[idx]
        ax.plot(stl_res.trend, label='Тренд', linewidth=2)
        ax.plot(stl_res.seasonal, label='Сезонность', linewidth=2)
        ax.plot(stl_res.resid, label='Остатки', linewidth=1.7)
        ax.set_title("STL-декомпозиция", fontsize=15)
        ax.legend(fontsize=10)
    plt.show()
    interp = []
    try:
        if results['adf_c']['pvalue'] < 0.05:
            interp.append("ADF: ряд вероятно стационарен.")
        else:
            interp.append("ADF: ряд нестационарен.")
    except:
        pass
    try:
        if results['kpss']['pvalue'] < 0.05:
            interp.append("KPSS: ряд НЕ стационарен.")
        else:
            interp.append("KPSS: ряд стационарен.")
    except:
        pass
    try:
        if results['adf_diff1']['pvalue'] < 0.05:
            interp.append("Первая разность стационарна → d=1 подходит.")
    except:
        pass
    results['interpretation'] = interp
    return results

def high_level_series_diagnostics(series, seasonal_period=7):
    result = {
        "length": len(series),
        "recommended_d": 0,
        "recommended_D": 0,
        "is_stationary": None,
        "has_trend": None,
        "has_seasonality": None,
        "suggested_models": []
    }
    if len(series) < 20:
        result["error"] = "Ряд слишком короткий для анализа."
        result["suggested_models"] = ["seasonal_naive"]
        return result
    stat = extended_stationarity_check(series, seasonal_period=seasonal_period)
    adf_p = stat["adf_c"].get("pvalue", 1)
    kpss_p = stat["kpss"].get("pvalue", 0)
    if adf_p < 0.05 and kpss_p > 0.05:
        result["is_stationary"] = True
        result["recommended_d"] = 0
    else:
        result["is_stationary"] = False
        result["recommended_d"] = 1
    trend_info = analyze_linear_trend(series)
    if trend_info and abs(trend_info["slope"]) > (0.01 * np.std(series)):
        result["has_trend"] = True
    else:
        result["has_trend"] = False
    try:
        stl = STL(series, period=seasonal_period).fit()
        seasonal_strength = np.var(stl.seasonal) / (np.var(stl.trend + stl.resid) + 1e-9)
        result["has_seasonality"] = seasonal_strength > 0.15
    except:
        result["has_seasonality"] = False
    if result["has_seasonality"] is True and result["is_stationary"] is False:
        result["recommended_D"] = 1
    else:
        result["recommended_D"] = 0
    models = []
    models.append("seasonal_naive")
    if result["is_stationary"] and not result["has_seasonality"]:
        models.append("arma")
    if not result["is_stationary"] and not result["has_seasonality"]:
        models.append("arima")
    if result["has_seasonality"]:
        models.append("sarima")
        models.append("holt_winters")
    result["suggested_models"] = models
    return result

def select_forecasting_model(diagnostics):
    if "error" in diagnostics:
        return "seasonal_naive"
    has_seasonality = diagnostics.get("has_seasonality", False)
    is_stationary = diagnostics.get("is_stationary", False)
    has_trend = diagnostics.get("has_trend", False)
    d = diagnostics.get("recommended_d", 0)
    D = diagnostics.get("recommended_D", 0)
    if diagnostics.get("length", 0) < 20:
        return "seasonal_naive"
    if has_seasonality:
        if has_trend:
            return "holt_winters"
        else:
            return "sarima"
    if is_stationary and d == 0:
        return "arma"
    if not is_stationary:
        return "arima"
    return "seasonal_naive"

def get_daily_balance_series(df):
    if 'date_operation' not in df.columns or 'balance_after' not in df.columns:
        print("Ошибка: нет нужных колонок.")
        return None
    if df.empty:
        return None
    df = df.copy()
    df['date_operation'] = pd.to_datetime(df['date_operation'])
    min_date = df['date_operation'].min().date()
    max_date = df['date_operation'].max().date()
    full_date_range = pd.date_range(start=min_date, end=max_date, freq='D')
    daily_balance_series = df.groupby(df['date_operation'].dt.date)['balance_after'].last()
    daily_balance_series.index = pd.to_datetime(daily_balance_series.index)
    daily_balance_series = daily_balance_series.reindex(full_date_range).ffill()
    return daily_balance_series

def analyze_linear_trend(daily_balance):
    if len(daily_balance) < 2:
        print("Ошибка: недостаточно данных для анализа линейного тренда.")
        return None
    days_numeric = list(range(0, len(daily_balance)))
    balances = daily_balance.values
    result = stats.linregress(days_numeric, balances)
    return {
        'slope': result.slope,
        'intercept': result.intercept,
        'r_value': result.rvalue,
        'p_value': result.pvalue,
        'std_err': result.stderr,
    }

def analyze_balance_seasonality(daily_balance):
    if len(daily_balance) < 14:
        print("Ошибка: недостаточно данных для анализа сезонности.")
        return None
    df = daily_balance.reset_index()
    df.columns = ['date', 'balance']
    df['weekday'] = df['date'].dt.weekday
    df['day_of_month'] = df['date'].dt.day
    df['is_weekend'] = df['weekday'] >= 5  
    weekend_balance = df[df['is_weekend']]['balance'].mean()
    workday_balance = df[~df['is_weekend']]['balance'].mean() 
    weekday_volatility = df.groupby('weekday')['balance'].std()
    most_stable_day = weekday_volatility.idxmin()
    most_unstable_day = weekday_volatility.idxmax()
    return {
        "balance_weekend_vs_workday": {
            "weekend_mean": round(weekend_balance, 2),
            "workday_mean": round(workday_balance, 2),
            "difference": round(weekend_balance - workday_balance, 2)
        },
        "balance_stability_by_day": {
            "most_stable_day": most_stable_day,
            "most_unstable_day": most_unstable_day,
            "stability_ranking": weekday_volatility.round(2).to_dict()
        }
    }

def seasonal_naive_forecast(daily_balance, days_to_forecast=7):
    if len(daily_balance) < 14:
        print("Ошибка. Недостаточно данных для сезонного наивного прогнозирования.")
        return None
    df = daily_balance.reset_index()
    df.columns = ['date', 'balance']
    df['weekday'] = df['date'].dt.weekday
    weekday_means = df.groupby('weekday')['balance'].mean()
    weekday_stds = df.groupby('weekday')['balance'].std()
    last_date = daily_balance.index[-1]
    forecast_dates = []
    forecast_values = []
    confidence_intervals = []
    for i in range(1, days_to_forecast + 1):
        forecast_date = last_date + pd.Timedelta(days=i)
        weekday = forecast_date.weekday()
        predicted_value = weekday_means[weekday]
        std_dev = weekday_stds[weekday] if not pd.isna(weekday_stds[weekday]) else weekday_means[weekday] * 0.1
        forecast_dates.append(forecast_date)
        forecast_values.append(predicted_value)
        confidence_intervals.append({
            'lower': round(predicted_value - std_dev, 2),
            'upper': round(predicted_value + std_dev, 2)
        })
    return {
        'forecast_dates': forecast_dates,
        'forecast_values': forecast_values,
        'confidence_intervals': confidence_intervals,
        'model_type': 'seasonal_average'
    }

def evaluate_forecast_accuracy(daily_balance, test_days=7, model_func=None):
    if len(daily_balance) < 14 + test_days:
        return {"error": f"Недостаточно данных для тестирования (нужно {14 + test_days} дней)"}
    if model_func is None:
        model_func = seasonal_naive_forecast
    train_data = daily_balance.iloc[:-test_days]
    test_data = daily_balance.iloc[-test_days:]
    forecast_result = model_func(train_data, test_days)
    actual = test_data.values
    predicted = np.array(forecast_result['forecast_values'])
    errors = np.abs(actual - predicted)
    mae = np.mean(errors)
    smape = np.mean(2 * np.abs(actual - predicted) / (np.abs(actual) + np.abs(predicted) + 1e-9)) * 100
    accuracy = max(0, 100 - smape)
    return {
        'mae': round(mae, 2),
        'smape': round(smape, 2),
        'accuracy': round(accuracy, 1),
        'test_period': f"{test_data.index[0].strftime('%Y-%m-%d')} - {test_data.index[-1].strftime('%Y-%m-%d')}",
        'details': list(zip(
            [d.strftime('%Y-%m-%d') for d in test_data.index],
            [round(p, 2) for p in predicted],
            test_data.values.round(2),
            [round(e, 2) for e in errors]
        )),
        'model_type': forecast_result.get('model_type', 'unknown')
    }

def arma_forecast(daily_balance, days_to_forecast=7, p=1, q=1):
    if len(daily_balance) < max(p, q) + 10:
        return {"error": f"Недостаточно данных для ARMA({p},{q}) модели"}   
    try:
        model = ARIMA(daily_balance, order=(p, 0, q))
        model_fitted = model.fit()
        forecast_result = model_fitted.get_forecast(steps=days_to_forecast)
        forecast_values = forecast_result.predicted_mean
        confidence_int = forecast_result.conf_int()
        last_date = daily_balance.index[-1]
        forecast_dates = [last_date + pd.Timedelta(days=i) for i in range(1, days_to_forecast + 1)]
        confidence_intervals = []
        for i in range(len(forecast_values)):
            confidence_intervals.append({
                'lower': round(confidence_int.iloc[i, 0], 2),
                'upper': round(confidence_int.iloc[i, 1], 2)
            })  
        return {
            'forecast_dates': forecast_dates,
            'forecast_values': [round(val, 2) for val in forecast_values],
            'confidence_intervals': confidence_intervals,
            'model_type': f'ARMA({p},{q})',
            'model_summary': str(model_fitted.summary()),
            'aic': round(model_fitted.aic, 2)
        }
    except Exception as e:
        return {"error": f"Ошибка при построении ARMA модели: {str(e)}"}
    
def find_best_arma_parameters(daily_balance, max_p=3, max_q=3):
    best_aic = np.inf
    best_order = (0, 0)
    for p in range(0, max_p + 1):
        for q in range(0, max_q + 1):
            if p == 0 and q == 0:
                continue
            try:
                model = ARIMA(daily_balance, order=(p, 0, q))
                model_fitted = model.fit()
                current_aic = model_fitted.aic
                if current_aic < best_aic:
                    best_aic = current_aic
                    best_order = (p, q)
            except:
                continue
    return best_order

def arima_forecast(daily_balance, days_to_forecast=7, p=1, d=1, q=1):
    try:
        model = ARIMA(daily_balance, order=(p, d, q))
        model_fitted = model.fit()
        forecast_result = model_fitted.get_forecast(steps=days_to_forecast)
        forecast_values = forecast_result.predicted_mean
        confidence_int = forecast_result.conf_int()
        last_date = daily_balance.index[-1]
        forecast_dates = [last_date + pd.Timedelta(days=i) for i in range(1, days_to_forecast + 1)]
        confidence_intervals = [
            {'lower': round(confidence_int.iloc[i, 0], 2),
             'upper': round(confidence_int.iloc[i, 1], 2)}
            for i in range(days_to_forecast)
        ]
        return {
            'forecast_dates': forecast_dates,
            'forecast_values': [round(v, 2) for v in forecast_values],
            'confidence_intervals': confidence_intervals,
            'model_type': f'ARIMA({p},{d},{q})',
            'aic': round(model_fitted.aic, 2),
            'model_summary': str(model_fitted.summary())
        }
    except Exception as e:
        return {"error": f"Ошибка при построении ARIMA модели: {str(e)}"}

def sarima_forecast(daily_balance, days_to_forecast=7,
                    p=1, d=1, q=1, P=1, D=1, Q=1, seasonal_period=7):
    try:
        model = SARIMAX(
            daily_balance,
            order=(p, d, q),
            seasonal_order=(P, D, Q, seasonal_period),
            enforce_stationarity=False,
            enforce_invertibility=False
        )
        model_fitted = model.fit()
        forecast_result = model_fitted.get_forecast(steps=days_to_forecast)
        forecast_values = forecast_result.predicted_mean
        confidence_int = forecast_result.conf_int()
        last_date = daily_balance.index[-1]
        forecast_dates = [last_date + pd.Timedelta(days=i) for i in range(1, days_to_forecast + 1)]
        confidence_intervals = [
            {'lower': round(confidence_int.iloc[i, 0], 2),
             'upper': round(confidence_int.iloc[i, 1], 2)}
            for i in range(days_to_forecast)
        ]
        return {
            'forecast_dates': forecast_dates,
            'forecast_values': [round(v, 2) for v in forecast_values],
            'confidence_intervals': confidence_intervals,
            'model_type': f'SARIMA({p},{d},{q})x({P},{D},{Q})[{seasonal_period}]',
            'aic': round(model_fitted.aic, 2),
            'model_summary': str(model_fitted.summary())
        }
    except Exception as e:
        return {"error": f"Ошибка при построении SARIMA модели: {str(e)}"}

def holt_winters_forecast(daily_balance, days_to_forecast=7, seasonal_period=7):
    try:
        model = ExponentialSmoothing(
            daily_balance,
            trend="add",
            seasonal="add",
            seasonal_periods=seasonal_period
        )
        model_fitted = model.fit(optimized=True)
        forecast_values = model_fitted.forecast(days_to_forecast)
        last_date = daily_balance.index[-1]
        forecast_dates = [last_date + pd.Timedelta(days=i) for i in range(1, days_to_forecast + 1)]
        return {
            'forecast_dates': forecast_dates,
            'forecast_values': [round(v, 2) for v in forecast_values],
            'confidence_intervals': None,
            'model_type': 'holt_winters'
        }
    except Exception as e:
        return {"error": f"Ошибка Holt-Winters: {str(e)}"}

def run_best_model(daily_balance, days_to_forecast=7):
    diagnostics = high_level_series_diagnostics(daily_balance)
    model_name = select_forecasting_model(diagnostics)
    d = diagnostics.get("recommended_d", 1)
    D = diagnostics.get("recommended_D", 0)
    has_seasonality = diagnostics.get("has_seasonality", False)
    if model_name == "seasonal_naive":
        return seasonal_naive_forecast(daily_balance, days_to_forecast)
    if model_name == "arma":
        p, q = find_best_arma_parameters(daily_balance)
        return arma_forecast(daily_balance, days_to_forecast, p=p, q=q)
    if model_name == "arima":
        return arima_forecast(daily_balance, days_to_forecast, p=1, d=d, q=1)
    if model_name == "sarima":
        return sarima_forecast(
            daily_balance, days_to_forecast,
            p=1, d=d, q=1,
            P=1, D=D, Q=1,
            seasonal_period=7
        )
    if model_name == "holt_winters":
        return holt_winters_forecast(
            daily_balance,
            days_to_forecast,
            seasonal_period=7
        )
    return {"error": "Не удалось выбрать модель"}

def compare_models(daily_balance, test_days=7):
    """
    Сравнивает точность всех реализованных моделей на одинаковом тестовом промежутке.
    Возвращает Pandas DataFrame с метриками.
    """

    if len(daily_balance) < 30:
        return {"error": "Недостаточно данных для сравнения моделей."}

    train = daily_balance.iloc[:-test_days]
    test = daily_balance.iloc[-test_days:]
    test_values = test.values

    results = []

    # Вспомогательная функция вычисления метрик
    def evaluate(pred, model_name, aic=None):
        pred = np.array(pred)
        mae = mean_absolute_error(test_values, pred)
        rmse = np.sqrt(mean_squared_error(test_values, pred))
        smape = np.mean(2 * np.abs(test_values - pred) / (np.abs(test_values) + np.abs(pred) + 1e-9)) * 100
        results.append({
            "model": model_name,
            "MAE": round(mae, 3),
            "RMSE": round(rmse, 3),
            "sMAPE": round(smape, 2),
            "AIC": aic
        })

    # ---------------- seasonal naive ----------------
    try:
        sn = seasonal_naive_forecast(train, test_days)
        evaluate(sn["forecast_values"], "Seasonal naive", None)
    except Exception as e:
        print("Seasonal naive error:", e)

    # ---------------- ARMA ----------------
    try:
        p, q = find_best_arma_parameters(train)
        arma_res = arma_forecast(train, test_days, p=p, q=q)
        if "error" not in arma_res:
            evaluate(arma_res["forecast_values"], f"ARMA({p},{q})", arma_res.get("aic"))
    except Exception as e:
        print("ARMA error:", e)

    # ---------------- ARIMA ----------------
    try:
        arima_res = arima_forecast(train, test_days, p=1, d=1, q=1)
        if "error" not in arima_res:
            evaluate(arima_res["forecast_values"], "ARIMA(1,1,1)", arima_res.get("aic"))
    except Exception as e:
        print("ARIMA error:", e)

    # ---------------- SARIMA ----------------
    try:
        sarima_res = sarima_forecast(train, test_days, p=1, d=1, q=1, P=1, D=1, Q=1, seasonal_period=7)
        if "error" not in sarima_res:
            evaluate(sarima_res["forecast_values"], "SARIMA(1,1,1)x(1,1,1)[7]", sarima_res.get("aic"))
    except Exception as e:
        print("SARIMA error:", e)

    # ---------------- Holt–Winters ----------------
    try:
        hw_res = holt_winters_forecast(train, test_days, seasonal_period=7)
        if "error" not in hw_res:
            evaluate(hw_res["forecast_values"], "Holt-Winters", None)
    except Exception as e:
        print("HW error:", e)

    return pd.DataFrame(results).sort_values("sMAPE")

def plot_forecasts_all_models(
        series,
        days_to_forecast=7,
        models=None
    ):
    """
    Строит единый график с прогнозами всех моделей + фактические данные.
    series — исходный временной ряд (pandas.Series)
    models — список функций: [arma_forecast, arima_forecast, ...]
    """

    if models is None:
        models = [
            ("Seasonal naive", seasonal_naive_forecast),
            ("ARMA (best)", lambda s, h: arma_forecast(s, h, *find_best_arma_parameters(s))),
            ("ARIMA(1,d,1)", lambda s, h: arima_forecast(s, h, p=1, d=1, q=1)),
            ("SARIMA", lambda s, h: sarima_forecast(s, h)),
            ("Holt-Winters", lambda s, h: holt_winters_forecast(s, h))
        ]

    # разбиваем на train и test
    train = series.iloc[:-days_to_forecast]
    test = series.iloc[-days_to_forecast:]

    # строим график
    import matplotlib.pyplot as plt

    plt.figure(figsize=(14, 7))
    plt.plot(series.index, series.values, label="Фактические значения", linewidth=2)

    # прогнозы всех моделей
    for name, func in models:
        try:
            fore = func(train, days_to_forecast)

            if "error" in fore:
                continue

            plt.plot(
                fore["forecast_dates"],
                fore["forecast_values"],
                label=name
            )
        except Exception:
            continue

    plt.axvspan(test.index[0], test.index[-1],
                alpha=0.1, label="Тестовый период")

    plt.title("Сравнение прогнозов разных моделей")
    plt.grid(True, linestyle="--", linewidth=0.6, alpha=0.7)
    plt.legend()
    plt.tight_layout()
    plt.show()

def build_forecast(df, days_to_forecast=7, seasonal_period=7):
    """
    Итоговая функция для API.
    Принимает DataFrame выписки.
    Возвращает все результаты анализа и прогнозирования в единой структуре.
    """

    # ---------- 1. Формируем временной ряд ----------
    daily_balance = get_daily_balance_series(df)
    if daily_balance is None or len(daily_balance) < 10:
        return {"error": "Недостаточно данных для прогнозирования."}

    # ---------- 2. Диагностика ----------
    diagnostics = high_level_series_diagnostics(
        daily_balance,
        seasonal_period=seasonal_period
    )

    # ---------- 3. Выбор и запуск модели ----------
    forecast_result = run_best_model(
        daily_balance,
        days_to_forecast=days_to_forecast
    )

    # ---------- 5. Описание причин выбора модели ----------
    reason = build_model_reason(diagnostics)

    # ---------- 6. Формируем историю для фронта ----------
    history = [
        {"date": d.strftime("%Y-%m-%d"), "value": round(v, 2)}
        for d, v in daily_balance.items()
    ]

    # ---------- 7. Формируем прогноз ----------
    forecast_table = []
    for i in range(len(forecast_result.get("forecast_dates", []))):
        forecast_table.append({
            "date": forecast_result["forecast_dates"][i].strftime("%Y-%m-%d"),
            "value": forecast_result["forecast_values"][i],
            "ci": (
                forecast_result["confidence_intervals"][i]
                if forecast_result.get("confidence_intervals") else None
            )
        })

    # ---------- 8. Итоговый JSON ----------
    return {
        "model_info": {
            "model_name": forecast_result.get("model_type"),
            "reason": reason,
            "aic": forecast_result.get("aic"),
        },
        "series_properties": diagnostics,
        "history": history,
        "forecast": forecast_table,
    }

def build_model_reason(diagnostics):
    if "error" in diagnostics:
        return "Ряд слишком короткий — выбрана сезонная наивная модель."

    parts = []

    if diagnostics.get("is_stationary"):
        parts.append("ряд стационарный")
    else:
        parts.append("ряд нестационарный")

    if diagnostics.get("has_trend"):
        parts.append("присутствует тренд")

    if diagnostics.get("has_seasonality"):
        parts.append("обнаружена сезонность")

    return "Выбор модели основан на следующих свойствах ряда: " + ", ".join(parts) + "."

