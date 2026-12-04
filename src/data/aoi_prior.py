import numpy as np
import pandas as pd

def haversine_m(lat1, lon1, lat2, lon2):
    R = 6371000.0
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2.0)**2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlambda / 2.0)**2
    return 2.0 * R * np.arctan2(np.sqrt(a), np.sqrt(1.0 - a))

def _parse_lade_time(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip()
    # Nếu chuỗi thiếu năm (MM-DD HH:MM:SS, dài 14 ký tự), ghép thêm năm giả định 2022-
    has_year = s.str.match(r"^\d{4}-")
    s_full = np.where(has_year, s, "2022-" + s)
    return pd.to_datetime(s_full, format="%Y-%m-%d %H:%M:%S", errors="coerce")

def compute_aoi_priors(
    df: pd.DataFrame,
    max_gps_lag_s: float = 60.0,
    max_end_dist_m: float = 1500.0,
    min_aoi_orders: int = 20,
    min_R_prior_m: float = 15.0,
    mad_multiplier: float = 3.5,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = df.copy()
    df["end_dist_m"] = haversine_m(
        df["lat"], df["lng"], df["delivery_gps_lat"], df["delivery_gps_lng"]
    )

    valid_mask = df["end_dist_m"] <= max_end_dist_m
    if "delivery_time" in df.columns and "delivery_gps_time" in df.columns:
        t_del = _parse_lade_time(df["delivery_time"])
        t_gps = _parse_lade_time(df["delivery_gps_time"])
        lag = (t_gps - t_del).dt.total_seconds()
        valid_mask &= lag.notna() & (lag.abs() <= max_gps_lag_s)

    clean_df = df[valid_mask]

    def _agg_aoi(group: pd.Series) -> pd.Series:
        med = np.median(group)
        mad = np.median(np.abs(group - med))
        p75 = np.percentile(group, 75)
        p90 = np.percentile(group, 90)
        r_prior = max(min_R_prior_m, p75 + mad_multiplier * 1.4826 * mad)
        return pd.Series({
            "order_count": len(group),
            "median_dist_m": med,
            "p75_dist_m": p75,
            "p90_dist_m": p90,
            "mad_m": mad,
            "R_prior_m": r_prior,
        })

    aoi_stats = clean_df.groupby("aoi_id")["end_dist_m"].apply(_agg_aoi).unstack()
    global_fallback = max(min_R_prior_m, np.percentile(clean_df["end_dist_m"], 90))

    aoi_stats["R_prior_effective_m"] = np.where(
        aoi_stats["order_count"] >= min_aoi_orders,
        aoi_stats["R_prior_m"],
        global_fallback,
    )

    df = df.merge(aoi_stats[["R_prior_effective_m"]], on="aoi_id", how="left")
    df["R_prior_effective_m"] = df["R_prior_effective_m"].fillna(global_fallback)
    df["is_gate_offset_outlier"] = df["end_dist_m"] > df["R_prior_effective_m"]

    return df, aoi_stats.reset_index()
