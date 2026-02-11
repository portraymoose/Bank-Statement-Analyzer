import pandas as pd
import numpy as np
from collections.abc import Mapping, Sequence
import math

def clean_floats(obj):
    if isinstance(obj, dict):
        return {k: clean_floats(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_floats(v) for v in obj]
    elif isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return round(obj, 4)
    elif isinstance(obj, (np.float32, np.float64)):
        return float(obj)
    else:
        return obj

def make_json_safe(obj):
    if obj is None:
        return None
    # pandas DataFrame
    if isinstance(obj, pd.DataFrame):
        # reset_index чтобы индекс не был ключом
        records = obj.reset_index().to_dict(orient="records")
        return [make_json_safe(r) for r in records]
    # pandas Series
    if isinstance(obj, pd.Series):
        return [make_json_safe(v) for v in obj.to_list()]
    # numpy scalar types
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return clean_floats(float(obj))
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, (np.ndarray,)):
        return [make_json_safe(v) for v in obj.tolist()]
    # Mapping (dict-like) — приводим ключи к строкам
    if isinstance(obj, Mapping):
        out = {}
        for k, v in obj.items():
            # если ключ не хешируемый (напр. list), str(k) даст строковое представление
            try:
                hash(k)
                key = k if isinstance(k, str) else str(k)
            except TypeError:
                key = str(k)
            out[key] = make_json_safe(v)
        return out
    # Sequence (list/tuple) but NOT string/bytes
    if isinstance(obj, Sequence) and not isinstance(obj, (str, bytes, bytearray)):
        return [make_json_safe(i) for i in obj]
    # basic python types
    if isinstance(obj, (str, int, float, bool)):
        return clean_floats(obj)
    # fallback: try to convert via __dict__ if exists
    if hasattr(obj, "__dict__"):
        try:
            return make_json_safe(vars(obj))
        except Exception:
            pass
    return clean_floats(obj)


