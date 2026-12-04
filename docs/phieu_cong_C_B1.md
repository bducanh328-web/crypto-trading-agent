# Phiếu cổng C · B1 (BTC giao ngay theo xu hướng): từ chạy giấy sang tiền thật

**Trạng thái:** chủ bot **Duyệt 04/12/2026** (soạn cùng ngày). Từ đây không sửa tiêu chí, ngưỡng hay cách đo.
**Đối tượng:** B1 đúng đặc tả 3 (chốt trước 23/11/2026), sổ `so_giay/b1.csv`. Phiếu không đổi quy tắc B1.

## Vì sao cần phiếu

README chỉ ghi "chạy giấy 3 tháng". Hết 90 ngày không có nghĩa là được dùng tiền thật: tiêu chí phải viết **trước**
khi xem phần còn lại của sổ, để không chọn tiêu chí theo kết quả.

**Đã nhìn trước:** ngày 1–12 (nến 22/11–03/12/2026). Cả 12 ngày đứng ngoài (4 phiếu xu hướng đều âm), vốn giấy
1,000, BTC từ 61.237 xuống 52.825. Chưa có lần thực hiện nào.

**Không chấm lợi nhuận.** 90 ngày quá ngắn để kết luận lãi / lỗ của một hệ thống theo xu hướng (kiểm định 2018–10/2026
mới là bằng chứng về lợi nhuận). Cổng C chỉ kiểm: bot chạy đúng, sổ giấy tái lập được bằng mã kiểm định, giá tham
chiếu đáng tin, rủi ro trong giới hạn, và đủ điều kiện pháp lý.

## Ngày chấm

Sáng **20/02/2027**, sau tin ngày 90 (nến 19/02/2027). Thiếu số liệu cho một tiêu chí = **không đạt** tiêu chí đó.

## Tiêu chí (phải đạt tất cả)

| # | Tiêu chí | Cách đo | Ngưỡng |
|---|---|---|---|
| C1 | Vận hành đều | Số ngày trong 22/11/2026–19/02/2027 có dòng sổ đúng nến ngày đó | ≥ 86/90 ngày; không có dòng trùng ngày hay sai thứ tự |
| C2 | Tái lập bằng mã kiểm định | Chạy lại `engine.simulate` (phí giao ngay, trượt 0,05%, ngưỡng 20%, trễ 1 ngày) trên đúng chuỗi giá trong sổ | Vốn cuối lệch ≤ 0,1 điểm %; tỷ trọng sau thực hiện từng ngày lệch ≤ 0,001 |
| C3 | Giá tham chiếu đáng tin | Giá đóng cửa nến ngày Bitunix trong sổ so với BTCUSDT giao ngay data.binance.vision cùng ngày | Lệch tuyệt đối TB ≤ 0,3%; không ngày nào > 1% |
| C4 | Rủi ro trong giới hạn | Cột `sut_giam` của sổ giấy | Sụt giảm lớn nhất ≤ 15% |
| C5 | Có bằng chứng thực hiện | Số ngày cột `lenh` là mua / bán / điều chỉnh (không tính "giữ", "chưa có") | ≥ 2 lần thực hiện |
| C6 | Điều kiện pháp lý và nghề nghiệp | Giấy tờ, không phải số liệu | Đủ cả (a), (b), (c) dưới đây |

**C6:**
- (a) Có nơi giao dịch BTC giao ngay **được cấp phép** theo Nghị quyết 05/2025/NQ-CP; ghi tên tổ chức và số giấy phép
  vào phiếu. Sàn đang lấy giá tham chiếu (Bitunix) không tự động đạt.
- (b) Có xác nhận bằng văn bản (email được) của bộ phận tuân thủ nơi chủ bot hành nghề: được phép giao dịch tài sản mã
  hoá cá nhân, và điều kiện kèm theo nếu có.
- (c) Đã chốt bằng văn bản trước khi vào lệnh thật: số vốn bắt đầu, mức sụt giảm thì dừng, ai đặt lệnh.

## Khi C5 không đạt (thị trường giảm suốt, không có lệnh)

Không coi là đạt, cũng không coi là trượt: **kéo dài chạy giấy** cho đến khi đủ 2 lần thực hiện, tối đa thêm 90 ngày
(đến nến 20/05/2027). Mỗi lần kéo dài, C1–C4 chấm trên toàn bộ sổ đến ngày chấm mới. Sau 180 ngày vẫn chưa đủ 2 lần
thì dừng, lập phiếu mới. Không sửa quy tắc B1 để "có lệnh".

## Khi trượt C1–C4

Không chuyển tiền thật. Tìm nguyên nhân (lỗi bot, nguồn giá), sửa, rồi **chạy giấy lại từ đầu 90 ngày**. Không chấm
lại trên sổ cũ sau khi sửa.

## Đề xuất cho giai đoạn tiền thật (chủ bot chốt ở C6c, chưa phải quy tắc)

- Bắt đầu nhỏ: 20% vốn kế hoạch (20 triệu đồng) trong 3 tháng đầu, rồi mới tăng.
- **Chủ bot tự đặt lệnh** trên ứng dụng của tổ chức được cấp phép theo tin Telegram mỗi sáng. Bot không giữ khoá API có
  quyền giao dịch, không tự đặt lệnh, không tự đăng nhập tài khoản (cùng nguyên tắc hệ thống cổ phiếu). Lộ trình "bot
  đặt lệnh qua API Bitunix" trong README không dùng.
- Dừng và quay về chạy giấy nếu vốn thật sụt quá 15% từ đỉnh, hoặc lệch so với sổ giấy chạy song song quá 2 điểm %.

## Cách chạy (sau khi duyệt)

`cta cong-c` (`src/crypto_agent/xuhuong/cong_c.py`, chỉ đọc sổ và giá, không đổi B1): in bảng C1–C5, ghi
`so_giay/cong_c_<ngày>.md`. Chạy **một lần** sáng 20/02/2027 bằng workflow chạy tay "B1 chấm cổng C" (để mặc định
nến 2027-02-19). C6 chủ bot tự điền. Lệnh từ chối chạy chính thức khi sổ chưa tới ngày chấm; `--thu` chỉ để xem thử,
không ghi tệp.

Chi tiết cách đo đã chốt trong mã: C2 chạy `engine.simulate` với giá và tỷ trọng mục tiêu ghi trong sổ (phí giao ngay
0,10% + trượt 0,05%, không funding), so vốn cuối và tỷ trọng sau thực hiện từng ngày. C3 lấy BTCUSDT giao ngay từ
`data.binance.vision/data/spot` (tệp tháng, thiếu thì tệp ngày); ngày nào trong sổ không có giá giao ngay tính là
thiếu số liệu. C5 đếm ngày cột `lenh` là "mua" hoặc "bán".

## Kết quả (điền sau ngày chấm)

_(trống)_
