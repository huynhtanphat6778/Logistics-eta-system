"""Huấn luyện model cảnh báo trễ (hồi quy phân vị) và lưu vào backend/logistics_ext/data/risk_model.joblib.

    python scripts/train_risk_model.py --offline        # OSRM tắt: dùng ETA dự phòng
Bật khi chạy server:  EXT_RISK_MODEL=1 uvicorn logistics_ext.main:app
Cảnh báo: dữ liệu mặc định là GPS mô phỏng; hãy huấn luyện lại bằng dữ liệu đo thật (xem docs/danh_gia_ml_dl.md).

12/2026: dùng thêm 3 đặc trưng lịch sử GPS (thời gian đứng yên, tốc độ 5 phút, độ lệch tuyến) — tập dữ
liệu dựng bằng scripts/eval_risk_features.py, cùng mẫu với eval_risk_model.py. Đo trước khi đổi:
python scripts/eval_risk_features.py --offline.
"""
import argparse, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--every", type=int, default=60)
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--q", type=float, default=0.85)
    ap.add_argument("--out", default=str(ROOT / "backend" / "logistics_ext" / "data" / "risk_model.joblib"))
    args = ap.parse_args()
    import eval_risk_features
    import joblib
    sys.path[:0] = [str(ROOT / "backend")]
    from logistics_ext.ml import risk_model
    df = eval_risk_features.build_dataset(args.every, args.offline, roads=None)
    bundle = risk_model.train(df, args.q)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, args.out)
    print(f"Đã lưu {args.out} ({bundle['rows']} mẫu, phân vị {args.q}, đặc trưng: {', '.join(bundle['features'])})")


if __name__ == "__main__":
    main()
