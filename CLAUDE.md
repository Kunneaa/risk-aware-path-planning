# risk-aware-path-planning — hướng dẫn cho AI

Bài mô phỏng: nối hai mô hình dự đoán hành vi xe với bản đồ chi phí, rồi tìm đường bằng A* trên lưới. Không có kiểm chứng an toàn cho xe thật.

- Chuẩn: **DevVault 2.0** (`.devvault.toml` `standard = "2.0"`: profile, gate + `coverage_floor`; `AGENTS.md` là symlink tới file này, track trong git) · Profile: **Data Science & AI** · Chuẩn chung: vault `~/Documents/DevVault/10-Standards/` (Coding Rules, Project Structure, Profiles/Profile - Data Science & AI)
- Ghi chú dự án: vault `~/Documents/DevVault/20-Projects/risk-aware-path-planning/` — đọc `risk-aware-path-planning — MOC.md` trước khi làm

## Cấu trúc
```
planner_utils.py        # mã dùng chung: rủi ro, luật cứng, bản đồ chi phí, A*, FSM (thư viện chuẩn + numpy)
tests/                  # test_planner.py (A* so với cài đặt độc lập), test_scenarios.py (lưới, kiểm đầu vào)
00_*.ipynb … 07_*.ipynb # chuỗi notebook, chạy theo thứ tự; xem NOTEBOOK_GUIDE.md
*.csv                   # dữ liệu mô phỏng, công khai
```

## Lệnh
```bash
uv run --no-project -p3.12 --with pytest-cov --with numpy python -m pytest -q --cov=planner_utils --cov-fail-under=100
```
**Gate** = danh sách `gate` trong `.devvault.toml` (đúng lệnh trên), phải xanh trước khi commit; CI `quality.yml` chạy cùng lệnh. Gate chỉ phủ `planner_utils.py`, không chạy notebook.

## Quy tắc riêng
- Repo CÔNG KHAI: không đưa đường dẫn máy, tên thật, email hay secret vào file nào.
- `private_paths` (`*.pkl`, `*.joblib`): không gửi ra ngoài Claude, không chép nội dung vào log, commit hay vault. Bốn csv ở gốc repo là dữ liệu công khai; csv mới có dữ liệu riêng thì khai thêm vào `private_paths`.
- Test phải chạy được khi không có csv, pkl hay mạng.
- Planner nhận hành vi DỰ ĐOÁN từ `behavior_model.pkl` (gán vào `row_plan['behavior_label']`). Nhãn thật `behavior_label` dùng để chia tập, sinh `cutin_label`, huấn luyện, đánh giá, ghi báo cáo, tiêu đề và tên ảnh; không nằm trong đặc trưng và không đưa vào planner.
- Đổi `planner_utils.py` → chạy lại notebook 02 đến 06 (đều import file này). Notebook 06 xoá rồi dựng lại `demo_grids_full_test/`.
- Chỉ sửa đúng phạm vi yêu cầu; việc khác thấy được → ghi vào mục Tồn đọng của MOC.
- Vòng đời, đường S/M/L/H, định tuyến skill: `~/Documents/DevVault/10-Standards/Project Lifecycle.md`.
