# Hình Nền Nhiều Màn

App đặt hình nền cho máy Windows nhiều màn hình.

- Tự nhận các màn hình, cỡ inch và hướng xoay từ Windows; kéo sắp xếp cho giống bàn thật.
- Chọn màn nào ghép chung một hình (trải liền theo kích thước thật), màn nào hình riêng.
- Hình tĩnh và hình nền động (video), mỗi hình nhớ căn chỉnh riêng cho từng màn.
- Trình chiếu ảnh tĩnh và trình chiếu video, đổi nhanh bằng icon ◀ ▶ ở thanh tác vụ.
- Tự chuyển video Edge không phát được (HEVC...) sang MP4 H.264.
- Độ sáng và chế độ đêm cho từng màn; tự xếp lại khi đổi bố cục màn trong Windows.

## Tải về

[HinhNenNhieuMan.zip](https://github.com/vocvachmaytau/hinh-nen-nhieu-man/raw/main/HinhNenNhieuMan.zip): giải nén rồi chạy `CHAY.bat`.

## Chạy

Bấm đúp `CHAY.bat`. Lần đầu app tự tải Python 3.12 bản gọn (chỉ dùng thư viện chuẩn). Xem thêm `HUONG_DAN.txt`.

## Cấu trúc

- `app/main.py`: máy chủ nội bộ (127.0.0.1:47821), gọi Win32 để đặt hình nền, xoay màn, icon khay, gắn cửa sổ video sau icon desktop.
- `app/ui/`: giao diện (HTML/JS) mở bằng Edge `--app`, và `live.html` để phát hình nền động.
