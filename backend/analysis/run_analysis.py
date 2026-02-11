import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from pdf_parser.parser import parse_pdf

from data_loader import load_transaction_data
from statistics import get_complete_analysis
from time_series import get_daily_balance_series, analyze_linear_trend, analyze_balance_seasonality, seasonal_naive_forecast, evaluate_forecast_accuracy, arma_forecast, find_best_arma_parameters, extended_stationarity_check

def run():
    pdf_path = r"Q:\Projects\bank-statement-analyzer\backend\pdf_parser\data\Выписка №2.pdf"
    csv_path = parse_pdf(pdf_path) 
    df = load_transaction_data(csv_path)
    analysis_data = get_complete_analysis(df)
    weekday_names = ['понедельник', 'вторник', 'среда', 'четверг', 'пятница', 'суббота', 'воскресенье']
    account_currency = df['account_currency'].iloc[0] if 'account_currency' in df.columns else '{account_currency}'
    print("ОСНОВНЫЕ ПОКАЗАТЕЛИ")
    metrics = analysis_data['basic_metrics']
    print(f"   • Всего операций: {metrics['total_transactions']}")
    print(f"   • Расходы: {metrics['expense_count']} операций")
    print(f"   • Доходы: {metrics['income_count']} операций")
    print("РАСХОДЫ:")
    print(f"   • Общая сумма: {metrics['total_expenses']} {account_currency}")
    print(f"   • Средний чек: {metrics['average_expense']} {account_currency}")
    print(f"   • Медианный чек: {metrics['median_expense']} {account_currency}")
    print(f"   • Минимальный: {metrics['min_expense']} {account_currency}")
    print(f"   • Максимальный: {metrics['max_expense']} {account_currency}")
    print("ДОХОДЫ И БАЛАНС:")
    print(f"   • Общие доходы: {metrics['total_income']} {account_currency}")
    print(f"   • Чистый поток: {metrics['net_cash_flow']} {account_currency}")
    print("БАЛАНСЫ:")
    print(f"   • Начальный баланс: {metrics['initial_balance']} {account_currency}")
    print(f"   • Конечный баланс: {metrics['final_balance']} {account_currency}")
    print(f"   • Изменение баланса: {metrics['balance_change']} {account_currency}")
    print("АНАЛИЗ ПО КАТЕГОРИЯМ")
    categories = analysis_data['categories']
    for category_name, data in categories.items():
        print(f"{category_name}:")
        print(f"   • Общая сумма: {data['total']} {account_currency}")
        print(f"   • Количество транзакций: {data['count']}")
        print(f"   • Средний чек: {data['average']} {account_currency}")
        print(f"   • Медианный чек: {data['median']} {account_currency}")
        print(f"   • Минимальный расход: {data['min']} {account_currency}")
        print(f"   • Максимальный расход: {data['max']} {account_currency}")
        print(f"   • Доля в расходах: {data['percentage']}%")
        print()
    print("КЛЮЧЕВЫЕ ВРЕМЕННЫЕ ПАТТЕРНЫ")
    temporal_insights = analysis_data['temporal_insights']
    if 'weekday_insights' in temporal_insights:
        weekday_insights = temporal_insights['weekday_insights']
        print(f"Самый затратный день недели: {weekday_names[weekday_insights['most_expensive_day']]} (потрачено {weekday_insights['most_expensive_amount']} {account_currency}).") 
        print(f"Наибольшее количество операций: {weekday_names[weekday_insights['day_with_most_transactions']]} ({weekday_insights['biggest_amount_of_transactions']}).")
        if 'peak_hours' in temporal_insights:
            print("Пиковые часы трат:")
            for hour_data in temporal_insights['peak_hours'].itertuples():
                print(f"   • {hour_data.Index}:00 - {hour_data[1]} {account_currency} ({hour_data[2]} транзакций)")
        if 'peak_days' in temporal_insights:
            print("Самые дорогие дни месяца:")
            for day_data in temporal_insights['peak_days'].itertuples():
                print(f"   • {day_data.Index} число - {day_data[1]} {account_currency} ({day_data[2]} транзакций)")
        print("АНАЛИЗ СТАБИЛЬНОСТИ:")
    stability = analysis_data['stability_analysis']
    expense_stability = stability['expense_stability']
    if expense_stability:
        print("СТАБИЛЬНОСТЬ РАСХОДОВ:")
        print(f"• Обычно вы тратите около {expense_stability['median_expense']} {account_currency} за раз")
        print(f"• Но бывают траты от {expense_stability['min_expense']} до {expense_stability['max_expense']} {account_currency}")
        print(f"• Большинство трат (50%) находятся в диапазоне от {expense_stability['Q1']} до {expense_stability['Q3']} {account_currency}")
        print()
    balance_stability = stability['balance_stability']
    if balance_stability:
        print("СТАБИЛЬНОСТЬ БАЛАНСА:")
        print(f"• Ваш баланс обычно держится вокруг {balance_stability['avg_balance']} {account_currency}")
        print(f"• Минимальный баланс за период: {balance_stability['min_balance']} {account_currency}")
        print(f"• Максимальное падение за день: {balance_stability['max_daily_drop']} {account_currency}")
        print()
    temporal_predictability = stability['temporal_predictability']
    if temporal_predictability:
        print("ВРЕМЕННАЯ ПРЕДСКАЗУЕМОСТЬ:")
        stable_day = temporal_predictability['most_stable_day']
        unstable_day = temporal_predictability['most_unstable_day']
        print(f"• Самый стабильный по тратам день: {weekday_names[stable_day['day']]} (траты обычно около {stable_day['mean']:.2f} {account_currency})")
        print(f"• Самый нестабильный день: {weekday_names[unstable_day['day']]} (траты сильно скачут)")
    else:
        print("• Недостаточно данных для анализа предсказуемости по дням недели")
    print("ВРЕМЕННЫЕ РЯДЫ")
    time_series = get_daily_balance_series(df)
    result = extended_stationarity_check(time_series, seasonal_period=30)
    print("РЕЗУЛЬТАТЫ ПРОВЕРКИ СТАЦИОНАРНОСТИ")
    print("\n--- ADF ТЕСТЫ ---")
    print(f"ADF с константой:")
    print(f"  Статистика: {result['adf_c']['stat']:.6f}")
    print(f"  P-value: {result['adf_c']['pvalue']:.6f}")
    print(f"  Лаги: {result['adf_c']['usedlag']}")
    print(f"\nADF с константой и трендом:")
    print(f"  Статистика: {result['adf_ct']['stat']:.6f}")
    print(f"  P-value: {result['adf_ct']['pvalue']:.6f}")
    print("\n--- KPSS ТЕСТ ---")
    print(f"Статистика: {result['kpss']['stat']:.6f}")
    print(f"P-value: {result['kpss']['pvalue']:.6f}")
    print("\n--- АНАЛИЗ ПЕРВЫХ РАЗНОСТЕЙ ---")
    print(f"ADF для первой разности:")
    print(f"  P-value: {result['adf_diff1']['pvalue']:.6f}")
    print(f"KPSS для первой разности:")
    print(f"  P-value: {result['kpss_diff1']['pvalue']:.6f}")
    if 'adf_seasonal_diff' in result and 'pvalue' in result['adf_seasonal_diff']:
        print(f"\nADF для сезонной разности:")
        print(f"  P-value: {result['adf_seasonal_diff']['pvalue']:.6f}")
    print("\n--- STL ДЕКОМПОЗИЦИЯ ---")
    if 'seasonal_mean' in result['stl']:
        print(f"Среднее сезонной компоненты: {result['stl']['seasonal_mean']:.6f}")
        print(f"Среднее трендовой компоненты: {result['stl']['trend_mean']:.6f}")
    print("\n--- ИНТЕРПРЕТАЦИЯ ---")
    for interpretation in result['interpretation']:
        print(f"• {interpretation}")
    print("=== ТЕСТИРОВАНИЕ МОДУЛЯ ВРЕМЕННЫХ РЯДОВ ===")
    from time_series import (
        run_best_model,
        evaluate_forecast_accuracy
    )
    print("\nВыбор лучшей модели и прогнозирование на 7 дней...")
    best_model_result = run_best_model(time_series, days_to_forecast=7)
    if 'error' in best_model_result:
        print("Ошибка при выборе или применении модели:", best_model_result['error'])
    else:
        print(f"Выбранная модель: {best_model_result['model_type']}")
        print("ПРОГНОЗ НА СЛЕДУЮЩИЕ 7 ДНЕЙ:")
        for date, value in zip(
            best_model_result['forecast_dates'],
            best_model_result['forecast_values']
        ):
            day_name = weekday_names[date.weekday()]
            print(f"   {date.strftime('%d.%m')} ({day_name}): {value} {account_currency}")
        if best_model_result['confidence_intervals']:
            print("Доверительные интервалы:")
            for date, ci in zip(best_model_result['forecast_dates'], best_model_result['confidence_intervals']):
                print(f"   {date.strftime('%d.%m')}: {ci['lower']} - {ci['upper']} {account_currency}")
    print("\n=== ОЦЕНКА ТОЧНОСТИ ВЫБРАННОЙ МОДЕЛИ ===")
    accuracy_result = evaluate_forecast_accuracy(time_series, test_days=7, model_func=run_best_model)
    if 'error' in accuracy_result:
        print("Ошибка оценки точности:", accuracy_result['error'])
    else:
        print(f"Средняя ошибка (MAE): {accuracy_result['mae']}")
        print(f"SMAPE: {accuracy_result['smape']}%")
        print(f"Точность: {accuracy_result['accuracy']}%")
        print(f"Тестовый период: {accuracy_result['test_period']}")
        print("ДЕТАЛИ ПО ДНЯМ:")
        for date, predicted, actual, error in accuracy_result['details']:
            print(f"   {date}: прогноз {predicted}, факт {actual}, ошибка {error}")
    print("ДОПОЛНИТЕЛЬНЫЙ АНАЛИЗ: СРАВНЕНИЕ МОДЕЛЕЙ ПРОГНОЗИРОВАНИЯ")
    try:
        ts = time_series
        from time_series import compare_models
        print("\n--- Выполняется сравнение моделей... ---")
        comparison = compare_models(ts, test_days=7)
        print("\n=== РЕЗУЛЬТАТЫ СРАВНЕНИЯ МОДЕЛЕЙ ===\n")
        print(comparison.to_string(index=False))
        best_row = comparison.iloc[comparison["sMAPE"].idxmin()]
        best_model_name = best_row["model"]
        print("\nЛучшая модель по sMAPE:")
        print(best_row)
        from time_series import run_best_model
        print("\n--- Строится прогноз лучшей моделью... ---")
        best_forecast = run_best_model(ts, days_to_forecast=7)
        if "error" in best_forecast:
            print("Ошибка модели:", best_forecast["error"])
        else:
            print(f"\nВыбранная модель: {best_forecast['model_type']}")
            print("\nПрогноз на 7 дней:")
            for d, v in zip(best_forecast["forecast_dates"], best_forecast["forecast_values"]):
                print(f"   {d.strftime('%d.%m.%Y')}: {v}")
            if best_forecast.get("confidence_intervals"):
                print("\nДоверительные интервалы:")
                for d, ci in zip(best_forecast["forecast_dates"], best_forecast["confidence_intervals"]):
                    print(f"   {d.strftime('%d.%m.%Y')}: {ci['lower']} — {ci['upper']}")
        from time_series import plot_forecasts_all_models
        print("\n--- Строится общий график прогнозов всех моделей ---")
        plot_forecasts_all_models(ts, days_to_forecast=7)
        print("\nАнализ завершён.")
        print("="*90)
    except Exception as e:
        print("\n!!! Ошибка при выполнении сравнения моделей:", e)
        print("Проверь, что все функции импортированы корректно.")

run()