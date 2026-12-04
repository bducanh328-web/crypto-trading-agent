"""Chấm cổng C của B1 đúng phiếu `docs/phieu_cong_C_B1.md` (chủ bot duyệt 04/12/2026). Chỉ đọc sổ giấy và giá, không
đổi B1. Chạy MỘT lần sáng 20/02/2027 (nến cuối 19/02/2027); nếu C5 không đạt thì chấm lại ở ngày kéo dài.

C1 vận hành đều · C2 tái lập bằng engine.simulate · C3 giá Bitunix so BTCUSDT giao ngay data.binance.vision ·
C4 sụt giảm ≤ 15% · C5 ≥ 2 lần thực hiện · C6 pháp lý (chủ bot tự điền). Thiếu số liệu = không đạt.
"""

from __future__ import annotations

import logging
import math
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from .engine import SLIP, simulate
from .giay import FEE_SPOT, START, load_ledger

log = logging.getLogger(__name__)

NGAY_CHAM = "2027-02-19"  # nến ngày 90
KEO_DAI_TOI_DA = "2027-05-20"  # nến cuối nếu kéo dài vì C5
DU_NGAY = 86 / 90
LECH_VON = 0.001  # 0,1 điểm % trên vốn khởi điểm 1,0
LECH_TY_TRONG = 0.001
LECH_GIA_TB, LECH_GIA_MAX = 0.003, 0.01
SUT_MAX = 0.15
SO_LAN_TOI_THIEU = 2


def _pct(x: float, nd: int = 2) -> str:
    return "–" if not math.isfinite(x) else f"{x * 100:.{nd}f}%".replace(".", ",")


def cham(ledger: pd.DataFrame, spot: pd.Series, den: str) -> list[tuple[str, str, str, bool]]:
    """Trả về (mã, tiêu chí, kết quả, đạt) cho C1–C5. `spot`: giá đóng cửa giao ngay theo ngày (không múi giờ)."""
    so = ledger[(ledger["ngay"] >= START) & (ledger["ngay"] <= den)].copy()
    out = []

    # C1
    can = (pd.Timestamp(den) - pd.Timestamp(START)).days + 1
    toi_thieu = math.ceil(can * DU_NGAY)
    trung = int(so["ngay"].duplicated().sum())
    dung_thu_tu = bool(so["ngay"].is_monotonic_increasing)
    co = int(so["ngay"].nunique())
    r1 = f"{co}/{can} ngày có sổ (cần ≥ {toi_thieu}); trùng {trung}; thứ tự {'đúng' if dung_thu_tu else 'SAI'}"
    out.append(("C1", "Vận hành đều", r1, co >= toi_thieu and trung == 0 and dung_thu_tu))
    if so.empty:
        return out + [(m, t, "không có sổ", False) for m, t in
                      (("C2", "Tái lập"), ("C3", "Giá tham chiếu"), ("C4", "Rủi ro"), ("C5", "Thực hiện"))]  # fmt: skip

    # C2
    idx = pd.DatetimeIndex(pd.to_datetime(so["ngay"]))
    gia = pd.Series(so["gia"].astype(float).to_numpy(), index=idx)
    muc_tieu = pd.Series(so["muc_tieu_moi"].astype(float).to_numpy(), index=idx)
    res = simulate({"BTC": gia}, {"BTC": muc_tieu}, {"BTC": pd.Series(0.0, index=idx)}, idx, fee=FEE_SPOT, slip=SLIP)
    lech_von = abs(float(res.equity.iloc[-1]) - float(so["von"].iloc[-1]))
    lech_tt = float(np.max(np.abs(res.weights["BTC"].to_numpy() - so["ty_trong_sau"].astype(float).to_numpy())))
    r2 = f"vốn cuối lệch {lech_von * 100:.3f} điểm % (≤ 0,1); tỷ trọng lệch tối đa {lech_tt:.4f} (≤ 0,001)"
    ok2 = lech_von <= LECH_VON and lech_tt <= LECH_TY_TRONG
    out.append(("C2", "Tái lập bằng mã kiểm định", r2.replace(".", ","), ok2))

    # C3
    sp = spot.reindex(idx)
    thieu = int(sp.isna().sum())
    rel = (gia / sp - 1).abs()
    tb, mx = float(rel.mean()), float(rel.max())
    ok3 = thieu == 0 and tb <= LECH_GIA_TB and mx <= LECH_GIA_MAX
    out.append(("C3", "Giá tham chiếu", f"lệch TB {_pct(tb, 3)} (≤ 0,3%), lớn nhất {_pct(mx, 3)} (≤ 1%); "
                f"thiếu giá giao ngay {thieu} ngày", ok3))  # fmt: skip

    # C4
    sut = float(so["sut_giam"].astype(float).min())
    out.append(("C4", "Rủi ro", f"sụt giảm lớn nhất {_pct(sut, 1)} (giới hạn −15%)", sut >= -SUT_MAX))

    # C5
    lan = int(so["lenh"].isin(["mua", "bán"]).sum())
    r5 = f"{lan} lần mua / bán (cần ≥ {SO_LAN_TOI_THIEU})"
    out.append(("C5", "Có bằng chứng thực hiện", r5, lan >= SO_LAN_TOI_THIEU))
    return out


def ket_luan(kq: list[tuple[str, str, str, bool]], den: str) -> str:
    d = {m: ok for m, _, _, ok in kq}
    if not all(d.get(m, False) for m in ("C1", "C2", "C3", "C4")):
        return ("**KHÔNG ĐẠT** (trượt C1–C4): không chuyển tiền thật. Tìm nguyên nhân, sửa, rồi chạy giấy lại từ đầu "
                "90 ngày; không chấm lại trên sổ cũ.")  # fmt: skip
    if not d.get("C5", False):
        if den < KEO_DAI_TOI_DA:
            return ("**CHƯA ĐỦ BẰNG CHỨNG** (C5): kéo dài chạy giấy đến khi đủ 2 lần thực hiện, chấm lại toàn bộ sổ; "
                    "tối đa nến 20/05/2027. Không sửa quy tắc B1.")  # fmt: skip
        return "**DỪNG** (sau 180 ngày vẫn chưa đủ 2 lần thực hiện): lập phiếu mới."
    return ("**C1–C5 ĐẠT.** Chỉ chuyển tiền thật khi chủ bot điền đủ C6 (a) tổ chức được cấp phép, (b) xác nhận tuân "
            "thủ, (c) vốn bắt đầu / mức dừng / ai đặt lệnh.")  # fmt: skip


def bao_cao(kq: list[tuple[str, str, str, bool]], den: str, thu: bool) -> str:
    dau = "# THỬ (không phải lần chấm chính thức)" if thu else "# Kết quả cổng C · B1"
    lines = [dau, "", f"Sổ giấy {START} → {den} · phiếu `docs/phieu_cong_C_B1.md`", "",
             "| # | Tiêu chí | Kết quả | Đạt |", "|---|---|---|---|"]  # fmt: skip
    lines += [f"| {m} | {t} | {r} | {'✅' if ok else '❌'} |" for m, t, r, ok in kq]
    lines += ["| C6 | Pháp lý và nghề nghiệp | chủ bot tự điền (a), (b), (c) | ⏳ |", "", ket_luan(kq, den)]
    return "\n".join(lines) + "\n"


SPOT = "https://data.binance.vision/data/spot"


def spot_binance(den: str, fetch=None) -> pd.Series:
    """Giá đóng cửa BTCUSDT GIAO NGAY theo ngày, data.binance.vision (tháng đã qua: tệp tháng; tháng này: tệp ngày)."""
    from ..data.binance_vision import _http_bytes, _read_zip_csv, parse_klines

    fetch = fetch or _http_bytes
    d0, d1 = date.fromisoformat(START), date.fromisoformat(den)
    frames, y, m = [], d0.year, d0.month
    while (y, m) <= (d1.year, d1.month):
        cuoi_thang = (y, m) == (d1.year, d1.month)
        b = None if cuoi_thang else fetch(f"{SPOT}/monthly/klines/BTCUSDT/1d/BTCUSDT-1d-{y}-{m:02d}.zip")
        if b is not None:
            frames.append(parse_klines(_read_zip_csv(b)))
        else:  # tháng đang chạy, hoặc tệp tháng chưa phát hành: lấy từng ngày
            het = d1.day if cuoi_thang else (date(y + m // 12, m % 12 + 1, 1) - date(y, m, 1)).days
            for k in range(1, het + 1):
                if (b := fetch(f"{SPOT}/daily/klines/BTCUSDT/1d/BTCUSDT-1d-{date(y, m, k):%Y-%m-%d}.zip")) is not None:
                    frames.append(parse_klines(_read_zip_csv(b)))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    if not frames:
        return pd.Series(dtype=float)
    s = pd.concat(frames)["close"].astype(float)
    s.index = pd.DatetimeIndex(pd.to_datetime(s.index, utc=True).tz_convert(None).normalize())
    return s[~s.index.duplicated(keep="last")].sort_index()


def main_args(args) -> int:
    den = args.den
    ledger = load_ledger(Path(args.so))
    cuoi = str(ledger["ngay"].iloc[-1]) if len(ledger) else ""
    if cuoi < den and not args.thu:
        raise SystemExit(f"Chưa đến ngày chấm: sổ mới tới {cuoi or '(trống)'}, cần nến {den}. Dùng --thu để xem thử.")
    text = bao_cao(cham(ledger, spot_binance(min(den, cuoi) if cuoi else den), den), den, args.thu)
    print(text)
    if args.summary:
        Path(args.summary).write_text(text, encoding="utf-8")
    if not args.thu:
        ra = Path(args.so).parent / f"cong_c_{den}.md"
        ra.write_text(text, encoding="utf-8")
        log.info("Đã ghi %s", ra)
    return 0
