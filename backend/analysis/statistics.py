import pandas as pd
import numpy as np

def calculate_basic_metrics(df):
    if df.empty:
        return None
    
    expenses = df[df['is_expense'] == 1]
    income = df[df['is_expense'] == 0]

    metrics = {
        'total_transactions': len(df),
        'expense_count': len(expenses),
        'min_expense': round(expenses['amount_abs'].min(), 2),
        'max_expense': round(expenses['amount_abs'].max(), 2),
        'income_count': len(income),
        'total_expenses': round(expenses['amount_abs'].sum(), 2),
        'total_income': round(income['amount_abs'].sum(), 2),
    }

    metrics.update({
        'net_cash_flow': round(metrics['total_income'] - metrics['total_expenses'], 2),
        'average_expense': round(expenses['amount_abs'].mean(), 2) if metrics['expense_count'] > 0 else 0,
        'median_expense': round(expenses['amount_abs'].median(), 2) if metrics['expense_count'] > 0 else 0,
        'final_balance': df.iloc[-1]['balance_after'],
    })

    first_transaction = df.iloc[0]
    if first_transaction['is_expense'] == 1:
        metrics['initial_balance'] = round(first_transaction['balance_after'] + first_transaction['amount_abs'], 2)
    else:
        metrics['initial_balance'] = round(first_transaction['balance_after'] - first_transaction['amount_abs'], 2)

    metrics['balance_change'] = round(metrics['final_balance'] - metrics['initial_balance'], 2)

    metrics['currency'] = df['currency'].iloc[0] if 'currency' in df.columns else None

    return metrics

def analyze_categories(df):
    if df.empty:
        return None
    expenses = df[df['is_expense'] == 1]
    #df.groupby('column').agg({'column_to_aggregate': 'function'})
    category_stats = expenses.groupby('category').agg({
        'amount_abs': ['sum', 'count', 'mean', 'median', 'min', 'max'],
    }).round(2)
    total_expenses = expenses['amount_abs'].sum()
    category_stats['percentage'] = (category_stats[('amount_abs', 'sum')] / total_expenses * 100).round(1)
    categories = []
    for category, row in category_stats.iterrows():
        categories.append({
            'category': category,
            'total': float(row[('amount_abs', 'sum')]),
            'count': int(row[('amount_abs', 'count')]),
            'average': float(row[('amount_abs', 'mean')]),
            'median': float(row[('amount_abs', 'median')]),
            'min': float(row[('amount_abs', 'min')]),
            'max': float(row[('amount_abs', 'max')]),
            'percentage': float(row['percentage'])
        })
    return categories

def analyze_temporal_patterns(df):
    if df.empty:
        return None
    expenses = df[df['is_expense'] == 1]
    weekday_stats = expenses.groupby('weekday').agg({
        'amount_abs': ['sum', 'count', 'mean'],
        'date_operation': 'count',
    }).round(2)
    hourly_stats = expenses.groupby('hour').agg({
        'amount_abs': ['sum', 'count', 'mean']
    }).round(2)
    daily_stats = expenses.groupby('day_of_month').agg({
        'amount_abs': ['sum', 'count', 'mean']
    }).round(2)
    return {
        'by_weekday': weekday_stats,
        'by_hour': hourly_stats,
        'by_day_of_month': daily_stats
    }

def summarize_temporal_behaviour(temporal_stats):
    weekday_stats = temporal_stats['by_weekday']
    hourly_stats = temporal_stats['by_hour']
    daily_stats = temporal_stats['by_day_of_month']
    most_expensive_day = int(weekday_stats[('amount_abs', 'sum')].idxmax())
    most_expensive_amount = float(weekday_stats[('amount_abs', 'sum')].max())
    day_with_most_transactions = int(weekday_stats[('amount_abs', 'count')].idxmax())
    biggest_amount_of_transactions = int(weekday_stats[('amount_abs', 'count')].max())
    weekday_insights = {
        'most_expensive_day': {
            'weekday': int(most_expensive_day),
            'total': float(most_expensive_amount)
        },
        'day_with_most_transactions': {
            'weekday': int(day_with_most_transactions),
            'count': int(biggest_amount_of_transactions)
        }
    }
    peak_hours_df = hourly_stats.nlargest(3, ('amount_abs', 'sum'))
    peak_hours = []
    for hour, row in peak_hours_df.iterrows():
        peak_hours.append({
            "hour": int(hour),
            "total": float(row[('amount_abs', 'sum')]),
            "count": int(row[('amount_abs', 'count')]),
            "average": float(row[('amount_abs', 'mean')])
        })
    peak_days_df = daily_stats.nlargest(3, ('amount_abs', 'sum'))  
    peak_days = []
    for day, row in peak_days_df.iterrows():
        peak_days.append({
            "day": int(day),
            "total": float(row[('amount_abs', 'sum')]),
            "count": int(row[('amount_abs', 'count')]),
            "average": float(row[('amount_abs', 'mean')])
        })
    return {
        'weekday_insights': weekday_insights,
        'peak_hours': peak_hours,
        'peak_days': peak_days,
    }

def analyze_expense_stability(df):
    if df.empty:
        return None
    expenses = df[df['is_expense'] == 1]
    if len(expenses) == 0:
        return None
    Q1 = expenses['amount_abs'].quantile(0.25)
    Q3 = expenses['amount_abs'].quantile(0.75)
    median = expenses['amount_abs'].median()
    return {
        'median_expense': round(median, 2),
        'min_expense': round(expenses['amount_abs'].min(), 2),
        'max_expense': round(expenses['amount_abs'].max(), 2),
        'Q1': round(Q1, 2),
        'Q3': round(Q3, 2)
    }

def analyze_balance_stability(df):
    if df.empty:
        return None
    balances = df['balance_after']
    balance_changes = balances.diff()
    max_drop_between_balances = balance_changes.min()
    return {
        'avg_balance': round(balances.mean(), 2),
        'min_balance': round(balances.min(), 2),
        'max_daily_drop': round(abs(max_drop_between_balances), 2) if max_drop_between_balances < 0 else 0
    }

def analyze_temporal_predictability(df):
    if df.empty:
        return None
    expenses = df[df['is_expense'] == 1]
    if len(expenses) == 0:
        return None
    weekday_stats = []
    for day in range(7):
        day_expenses = expenses[expenses['weekday'] == day]['amount_abs']
        if len(day_expenses) > 1:
            std = day_expenses.std()
            mean = day_expenses.mean()
            weekday_stats.append({
                'day': day,
                'std': std,
                'mean': mean,
            })
    if len(weekday_stats) < 2:
        return None
    weekday_stats = [day for day in weekday_stats if not np.isnan(day['std']) and day['std'] > 0]
    if len(weekday_stats) < 2:
        return None
    most_stable = min(weekday_stats, key=lambda x: x['std'])
    most_unstable = max(weekday_stats, key=lambda x: x['std'])
    if most_stable['day'] == most_unstable['day']:
        temp_stats = [day for day in weekday_stats if day['day'] != most_stable['day']]
        if temp_stats:
            most_unstable = max(temp_stats, key=lambda x: x['std'])
        else:
            return None
    return {
        'most_stable_day': most_stable,
        'most_unstable_day': most_unstable,
    }
        
def get_complete_analysis(df):
    basic_metrics = calculate_basic_metrics(df)
    categories = analyze_categories(df)
    temporal_stats = analyze_temporal_patterns(df)
    temporal_insights = summarize_temporal_behaviour(temporal_stats)
    return {
        'basic_metrics': basic_metrics,
        'categories': categories,
        'temporal_insights': temporal_insights,
        'stability_analysis': {
            'expense_stability': analyze_expense_stability(df),
            'balance_stability': analyze_balance_stability(df),
            'temporal_predictability': analyze_temporal_predictability(df)
        }
    }
