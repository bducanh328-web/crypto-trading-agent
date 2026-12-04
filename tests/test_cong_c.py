import numpy as np
import pandas as pd

from crypto_agent.xuhuong import cong_c, giay

DEN = "2027-02-19"


def _so(drift=0.004, seed=3):
    rng = np.random.default_rng(seed)
    idx = pd.date_range(end=DEN, periods=520, freq="D")
    closes = pd.Series(30_000 * np.exp(np.cumsum(drift + 0.03 * rng.standard_normal(520))), index=idx)
    return giay.step(giay.load_ledger(cong_c.Path("/khong/co.csv")), closes), closes


def _kq(so, spot, den=DEN):
    return {m: (r, ok) for m, _, r, ok in cong_c.cham(so, spot, den)}


def test_so_do_bot_ghi_tai_lap_duoc_va_dat_c1_c5():
    so, closes = _so()
    assert len(so) == 90 and so["lenh"].isin(["mua", "bán"]).sum() >= 2
    kq = _kq(so, closes * 1.001)
    assert all(ok for _, ok in kq.values()), kq
    assert "C1–C5 ĐẠT" in cong_c.ket_luan(cong_c.cham(so, closes, DEN), DEN)


def test_thieu_ngay_sai_so_va_lech_gia():
    so, closes = _so()
    thieu = so.drop(index=range(10, 15)).reset_index(drop=True)  # 85/90
    assert not _kq(thieu, closes)["C1"][1]
    sua = so.copy()
    sua.loc[len(sua) - 1, "von"] += 0.01
    assert not _kq(sua, closes)["C2"][1]
    lech = closes.copy()
    lech.iloc[-30] *= 1.02
    assert not _kq(so, lech)["C3"][1]
    assert not _kq(so, closes.iloc[:-1])["C3"][1]  # thiếu giá giao ngay 1 ngày


def test_khong_co_lenh_thi_keo_dai_roi_dung():
    so, closes = _so(drift=-0.02)
    kq = cong_c.cham(so, closes, DEN)
    assert not dict((m, ok) for m, _, _, ok in kq)["C5"]
    assert "kéo dài" in cong_c.ket_luan(kq, DEN) and "DỪNG" in cong_c.ket_luan(kq, "2027-05-20")
    so2 = so.copy()
    so2.loc[5, "sut_giam"] = -0.2
    assert "KHÔNG ĐẠT" in cong_c.ket_luan(cong_c.cham(so2, closes, DEN), DEN)


def test_bao_cao_co_c6_va_nhan_thu():
    so, closes = _so()
    t = cong_c.bao_cao(cong_c.cham(so, closes, DEN), DEN, thu=True)
    assert t.startswith("# THỬ") and "| C6 |" in t and "| C2 |" in t


def test_spot_dung_duong_dan_giao_ngay_thang_va_ngay():
    import io
    import zipfile

    goi = []

    def fetch(url):
        goi.append(url)
        ngay = url.rsplit("-1d-", 1)[1][:-4]
        ts = int(pd.Timestamp(ngay if len(ngay) == 10 else ngay + "-01").timestamp() * 1000)
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("x.csv", f"{ts},1,2,0.5,100,10,{ts + 86_399_999},0,0,0,0,0\n")
        return buf.getvalue()

    s = cong_c.spot_binance("2026-12-03", fetch)
    assert all("/data/spot/" in u for u in goi)
    assert goi[0].endswith("monthly/klines/BTCUSDT/1d/BTCUSDT-1d-2026-11.zip") and len(goi) == 4
    assert s.loc["2026-12-03"] == 100.0


def test_spot_tep_thang_chua_co_thi_lay_tung_ngay():
    import io
    import zipfile

    def fetch(url):
        if "monthly" in url:
            return None
        ngay = url.rsplit("-1d-", 1)[1][:-4]
        ts = int(pd.Timestamp(ngay).timestamp() * 1_000_000)  # micro giây như tệp Binance từ 2025
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("x.csv", f"{ts},1,2,0.5,7,10,{ts + 1},0,0,0,0,0\n")
        return buf.getvalue()

    s = cong_c.spot_binance("2027-01-02", fetch)
    assert len(s) == 30 + 31 + 2 and s.index[0] == pd.Timestamp("2026-11-01")
