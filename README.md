# 🧠 SilicoCare — Mô hình AI sàng lọc bụi phổi silic (PG)

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white" alt="Python 3.13" />
  <img src="https://img.shields.io/badge/PyTorch-2.6-EE4C2C?logo=pytorch&logoColor=white" alt="PyTorch" />
  <img src="https://img.shields.io/badge/Graph%20Transformer-PG-6A1B9A" alt="Graph Transformer" />
  <img src="https://img.shields.io/badge/BioViL--T-image%20encoder-0078D4" alt="BioViL-T" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License" />
</p>

> Đồ án tốt nghiệp **SilicoCare** — **Phần nghiên cứu và huấn luyện mô hình AI**. Repo này chứa mã thí nghiệm, báo cáo
> kết quả và **gói mô hình PG-noctx đã huấn luyện** (kèm trọng số) đang chạy trên hệ thống web. Mô hình ước lượng xác
> suất một lượt khám bị đọc là **nghi bụi phổi silic** từ thông tin lâm sàng, và từ phim X-quang ngực thẳng nếu có.

> ⚠️ **Công cụ sàng lọc thử nghiệm, không thay thế chẩn đoán của bác sĩ.**

---

## 📖 1. Giới thiệu (Overview)

Hệ thống SilicoCare gồm ba repo:

| Repo | Nội dung |
| --- | --- |
| [**silicosis-AI**](https://github.com/Do-Trung-Quan/silicosis-AI) (repo này) | Nghiên cứu, huấn luyện, đánh giá và xuất mô hình AI |
| [silicosis-backend](https://github.com/Hnim2910/silicosis-backend) | Backend Spring Boot + service AI FastAPI + cấu hình Docker chạy toàn hệ thống |
| [sillicosis-web](https://github.com/Hnim2910/sillicosis-web) | Giao diện web (Next.js) |

**Bài toán.** Từ hồ sơ khám sức khoẻ nghề nghiệp của công nhân (nghề nghiệp, phơi nhiễm, hút thuốc, triệu chứng, chức
năng hô hấp, khám phổi…) và phim X-quang ngực nếu có, mô hình trả **xác suất đã hiệu chỉnh**; so với **ngưỡng** của nhóm
(có phim / không phim) để cho nhãn **"Có nguy cơ" / "Nguy cơ thấp"**.

**Mô hình PG (Patient Graph).** Mỗi lượt khám là một đồ thị nhỏ gồm 6 nút vùng phổi trên phim, 6 nút nhóm thông tin lâm
sàng và 1 nút tổng hợp; một **Graph Transformer** đọc đồ thị và cho ra xác suất. Không có phim thì 6 nút ảnh tắt, nên
một mô hình phục vụ được cả hai nhóm. Đặc trưng ảnh lấy từ bộ mã hoá **BioViL-T** (đóng băng) sau khi tách phổi bằng
PSPNet. Bản đang dùng là **PG-noctx**: nút "tỉnh" bị che hoàn toàn, để mô hình không học "đường tắt" theo nơi thu thập
dữ liệu.

> Tài liệu nên đọc đầu tiên: [doc/overview.md](doc/overview.md) (quy trình, công nghệ, so sánh các mô hình, kết luận).
> Thuật ngữ tra ở [doc/chu_thich.md](doc/chu_thich.md).

---

## 📊 2. Kết quả chính (Key Results)

Chấm trên tập test giữ riêng, **chỉ mở một lần**, sau khi khoá cấu hình và bỏ tỉnh khỏi mọi mô hình (vòng 2). Khoảng
trong ngoặc là khoảng tin cậy 95%.

| Nhóm | Mô hình tốt nhất | PG-noctx (bản web) | Ngưỡng Youden (chọn trên dev) |
| --- | --- | --- | --- |
| **Có phim** (AUC trong lô) | PG 0,710 ≈ C (hồi quy logistic chỉ trên ảnh) 0,709 | **0,710** [0,607–0,800] | 0,1627 |
| **Không phim** (ROC-AUC) | X2 (XGBoost) 0,699 | **0,673** [0,614–0,730] | 0,0631 |

Kết luận trung thực của đồ án:
1. Khi đã kiểm soát rò rỉ theo người và nhiễu theo lô chụp, **ghép ảnh với lâm sàng gần như không hơn chỉ dùng ảnh**.
2. Kiến trúc fusion và cấu trúc giải phẫu của đồ thị **không phải yếu tố quyết định**: nối cạnh ngẫu nhiên cho kết quả
   như nhau.
3. Mọi chênh lệch giữa PG và mô hình tốt nhất đều nằm trong khoảng tin cậy; bỏ tỉnh làm ROC-AUC nhóm không phim của
   mọi mô hình giảm 0,03–0,04.

Bảng đầy đủ và cách đọc các chỉ số: [doc/overview.md](doc/overview.md), mục 6–8. Báo cáo gốc từng bước nằm trong
[PAG/results_v3/](PAG/results_v3/).

---

## 📂 3. Cấu trúc thư mục (Project Structure)

```text
silicosis-AI/
├── PAG/
│   ├── scripts_v3/                 # Mã thí nghiệm chính: xử lý ảnh, dựng đồ thị, huấn luyện, baseline, chấm test, xuất mô hình
│   ├── scripts_v2/                 # Thư viện dùng chung (pag_lib, v2_lib) mà scripts_v3 import
│   ├── results_v3/                 # Báo cáo kết quả theo tuần (số liệu gộp, không có dữ liệu từng người)
│   ├── results_v2/                 # Báo cáo vòng trước (tong_hop được v3_report2 đọc)
│   ├── xuat_app_pg/                # Mã gói suy luận PG-noctx (không kèm trọng số), được chép sang repo backend
│   │   ├── du_doan_pg.py           #    Lớp MoHinhPG: nạp mô hình, tự kiểm sha256, dự đoán
│   │   ├── mo_hinh_pg.py           #    Kiến trúc Graph Transformer (PGNet)
│   │   ├── xu_ly_anh.py, nghe.py   #    Tiền xử lý ảnh (PSPNet, OCR, BioViL-T) và phân loại nghề
│   │   ├── MO_TA_API.md            #    Danh sách trường đầu vào và giá trị hợp lệ
│   │   └── requirements.txt
│   ├── HANDOFF_pg_khong_tinh.md    # Quy trình huấn luyện lại PG-noctx trên máy GPU
│   └── PG_update.pdf               # Đề cương cập nhật phương pháp
├── scripts/patient_identity.py     # Phân loại nghề thành 10 cấp (scripts_v3 import)
├── doc/
│   ├── overview.md                 # Tổng quan phát triển mô hình: đọc đầu tiên
│   └── chu_thich.md                # Chú thích thuật ngữ
└── LICENSE
```

Dữ liệu gốc, bộ nhớ đệm huấn luyện (`data/`, `cache_*`) và trọng số **không nằm trong repo** (xem mục 6).

---

## 🛠️ 4. Công nghệ sử dụng (Tech Stack)

| Hạng mục | Công nghệ |
| --- | --- |
| **Ngôn ngữ / khung** | Python 3.13, PyTorch 2.6, NumPy, pandas, SciPy, scikit-learn, XGBoost |
| **Mô hình đề xuất** | Graph Transformer trên đồ thị 6 vùng ảnh + 6 nhóm lâm sàng + nút tổng hợp; hiệu chuẩn Platt; trung bình 5 fold × 3 seed |
| **Mô hình so sánh** | Hồi quy logistic, XGBoost, FT-Transformer, nhóm chỉ dùng ảnh |
| **Xử lý ảnh** | torchxrayvision (PSPNet tách phổi), OpenCV, RapidOCR (che chữ trên phim) |
| **Mã hoá ảnh** | BioViL-T (hi-ml-multimodal), đóng băng, 512 chiều mỗi vùng |
| **Đánh giá** | Chia theo người, kiểm định giả thuyết khai báo trước, khoảng tin cậy, chấm test một lần |

---

## 🚀 5. Cách chạy hệ thống (Getting Started)

**Repo này là phần nghiên cứu, không cần chạy để dùng hệ thống.** Mô hình đã huấn luyện (gói suy luận cùng trọng số) được
tích hợp sẵn trong repo [silicosis-backend](https://github.com/Hnim2010/silicosis-backend), thư mục `predict/ml/pg/`. Để
chạy toàn bộ hệ thống (web + backend + mô hình) bằng Docker Compose, làm theo README của hai repo:

1. [silicosis-backend](https://github.com/Hnim2910/silicosis-backend): backend, service AI, cấu hình Docker.
2. [sillicosis-web](https://github.com/Hnim2910/sillicosis-web): giao diện web.

Chỉ dùng **hồ sơ giả** và **ảnh X-quang công khai** khi chạy thử, không dùng dữ liệu bệnh nhân thật.

### 🔁 Tái lập thí nghiệm (cần dữ liệu gốc, chỉ để đọc và đối chiếu)

Toàn bộ thí nghiệm trong quyển đồ án chạy lại được bằng `PAG/scripts_v3/`, nhưng cần **dữ liệu gốc của đề tài** (hồ sơ
khám và ảnh X-quang của khoảng 8.000 lượt khám) mà **không được đưa lên repo** vì chứa thông tin cá nhân. Các script đọc
dữ liệu từ bộ nhớ đệm `cache_pg/`, `PAG/cache_v2/`, `PAG/cache_v3/` và thư mục `data/` theo cấu trúc máy của nhóm; một số
script còn ghi sẵn đường dẫn thư mục dữ liệu trên máy học. Người ngoài nhóm cần liên hệ nhóm để có dữ liệu và chỉnh đường
dẫn. Vì vậy mục này mô tả quy trình để **đọc và đối chiếu**, hội đồng không cần chạy.

Thứ tự các bước chính, chạy trong `PAG/scripts_v3` (tham số chi tiết ở docstring đầu mỗi file; ý nghĩa từng bước ở
[doc/overview.md](doc/overview.md), mục 5):

| # | Script | Việc làm |
|---|---|---|
| 1 | `v3_image.py`, `v3_qa.py` | Xử lý ảnh: tách phổi, che chữ, đặc trưng 6 vùng, kiểm tra chất lượng |
| 2 | `v3_p01.py`, `v3_p05.py`, `v3_p045.py` | Kiểm tra nhiễu theo lô chụp (P0.1), ghép người và chia fold (P0.5) |
| 3 | `v3_build_graphs.py` | Dựng đồ thị bệnh nhân |
| 4 | `v3_baselines.py`, `v3_ftt.py T0`, `v3_ftt.py T2` | Huấn luyện các mô hình so sánh |
| 5 | `v3_run_pg.py PG-noctx --search` | Huấn luyện PG-noctx: 5 fold × 30 cấu hình, rồi 3 seed (bước lâu nhất) |
| 6 | `v3_report_pg.py --buoc 4`, rồi `--buoc 5` | Báo cáo mô tả và kiểm định giả thuyết khai báo trước |
| 7 | `v3_test_vong2.py thu`, rồi `test` | Chấm tập test **một lần** (từ chối chạy lại nếu đã có kết quả) |
| 8 | `v3_chon_nguong.py` | Chọn ngưỡng Youden trên tập dev cho hai nhóm |
| 9 | `v3_xuat_pg.py --ten PG-noctx` | Học lại, lưu trọng số 5 fold × 3 seed và kiểm tra tái tạo điểm |

Quy trình huấn luyện lại riêng PG-noctx trên máy GPU, kèm dấu hiệu chạy đúng và lỗi thường gặp:
[PAG/HANDOFF_pg_khong_tinh.md](PAG/HANDOFF_pg_khong_tinh.md).

---

## 🔒 6. Dữ liệu và quyền riêng tư

* Repo **không chứa dữ liệu bệnh nhân**: không có họ tên, số điện thoại, ảnh X-quang hay bảng khám. Các bảng mức từng
  lượt khám / từng người (`patient_identity`, `fusion_node_meta`, `image_index`, `*_meta.csv`…) đã được gỡ và chặn trong
  `.gitignore`.
* Báo cáo trong `PAG/results_v2/` và `PAG/results_v3/` chỉ chứa **số liệu gộp** (chỉ số, bảng so sánh, cấu hình).
* Trọng số mô hình (tham số mạng và thống kê chuẩn hoá: trung bình, độ lệch, PCA) không chứa bản ghi của từng người; bản
  đang chạy nằm ở repo [silicosis-backend](https://github.com/Hnim2910/silicosis-backend), không có trong repo này.
* Khi chạy thử, chỉ dùng **hồ sơ giả** và **ảnh công khai**.

---

## ⚠️ 7. Hạn chế (Limitations)

* Dữ liệu ít ca dương và ít ca có phim (1.835 trên 8.030 lượt có phim), nên khoảng tin cậy rộng.
* Chưa kiểm định ngoài trên cơ sở y tế khác; dữ liệu thu ở 5 tỉnh.
* Nhãn `ketqua` là kết quả **đọc phim theo chuẩn ILO**, không phải chẩn đoán lâm sàng xác định.
* `chu_y_vung` (mức chú ý 6 vùng phổi) chỉ để tham khảo, không phải bản đồ tổn thương.
* Điểm "chỉ ảnh" (`xac_suat_anh`) là thử nghiệm: mô hình chưa học kiểu đầu vào này và không có ngưỡng.

Phân tích đầy đủ: [doc/overview.md](doc/overview.md), mục 8.

---

## 📜 8. Giấy phép (License)

Mã nguồn theo giấy phép **MIT** (xem [LICENSE](LICENSE)). File BioViL-T là của Microsoft, tải từ Hugging Face theo giấy
phép của tác giả. Dữ liệu huấn luyện thuộc nhóm đồ án và **không** được phân phối.

---

## 👩‍💻 9. Thành viên dự án & Người hướng dẫn (Team & Mentors)

* **Nhóm đồ án:** `E22_Nhóm 2`
* **Thành viên:** `Đỗ Trung Quân · Trần Nhật Minh · Ngô Vũ Minh Quý`
* **Giảng viên hướng dẫn:** `Nguyễn Trọng Khánh`

---

<p align="center"><i>🧠 SilicoCare — Hỗ trợ sàng lọc sớm bệnh bụi phổi silic cho người lao động.</i></p>
