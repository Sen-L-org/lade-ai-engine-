import os
import sys
import pandas as pd
import yaml

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.data.aoi_prior import compute_aoi_priors

def main(data_dir: str = "/kaggle/working/LaDe"):
    with open("configs/default.yaml", "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)["data"]

    cq_delivery = os.path.join(data_dir, "delivery", "delivery_cq.csv")
    if not os.path.exists(cq_delivery):
        raise FileNotFoundError(f"Không tìm thấy file: {cq_delivery}")

    df = pd.read_csv(cq_delivery)
    df_checked, aoi_stats = compute_aoi_priors(df, **cfg)

    print("=== 1. TỔNG QUAN DỮ LIỆU DELIVERY TRÙNG KHÁNH (LaDe-D) ===")
    print(f"Tổng số đơn hàng: {len(df_checked):,}")
    print(f"Số shipper (courier_id): {df_checked['courier_id'].nunique():,}")
    print(f"Số cụm khu vực (aoi_id): {df_checked['aoi_id'].nunique():,}")
    print(f"Tỷ lệ đơn lệch ngoài ngưỡng R_prior theo AOI: {df_checked['is_gate_offset_outlier'].mean()*100:.2f}%")

    print("\n=== 2. TOP 10 AOI CÓ BÁN KÍNH LỆCH CỔNG - NHÀ LỚN NHẤT ===")
    top_aoi = aoi_stats[aoi_stats["order_count"] >= cfg["min_aoi_orders"]]
    top_aoi = top_aoi.sort_values("R_prior_effective_m", ascending=False).head(10)
    print(top_aoi.to_string(index=False))

if __name__ == "__main__":
    main()
