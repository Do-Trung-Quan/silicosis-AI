# Tổng quan phát triển mô hình AI — sàng lọc bụi phổi silic (SilicoCare)

Cập nhật: 01/12/2026, có kết quả **vòng 2 (bỏ tỉnh khỏi mọi mô hình)** · Nhánh git: `Development`

Tài liệu này dành cho **người mới**: đọc xong phải hiểu được mô hình AI của đồ án làm gì, được xây dựng qua những bước nào, dùng công nghệ gì và vì sao, so với các mô hình khác thì ra sao, và mô hình nào đang chạy trên web. Nội dung bám theo cấu trúc phần AI của quyển đồ án:

- **Công nghệ sử dụng**: mục 3.
- **Quy trình phát triển**: mục 4 và 5.
- **Đánh giá và lựa chọn mô hình**: mục 6, 7 và 8.

Quy ước trình bày:
- Mỗi thuật ngữ được giải thích ngay lần đầu xuất hiện. Tra cứu đầy đủ ở [chu_thich.md](chu_thich.md).
- Mọi con số đều lấy từ báo cáo kết quả trong `PAG/results_v3/`; nguồn ghi ngay dưới bảng.
- Chỗ nào là giả định hay chưa kiểm chứng thì ghi rõ "**chưa xác nhận**".

---

## Mục lục

1. [Tóm tắt một trang](#1-tóm-tắt-một-trang)
2. [Bài toán và dữ liệu](#2-bài-toán-và-dữ-liệu)
3. [Công nghệ sử dụng](#3-công-nghệ-sử-dụng)
4. [Nguyên tắc đánh giá trung thực](#4-nguyên-tắc-đánh-giá-trung-thực-chống-đường-tắt)
5. [Quy trình phát triển từng bước](#5-quy-trình-phát-triển-từng-bước)
6. [Bảng so sánh các mô hình](#6-bảng-so-sánh-các-mô-hình)
7. [Mô hình chốt cho web](#7-mô-hình-chốt-cho-web-pg-không-dùng-tỉnh)
8. [Kết luận và đánh giá](#8-kết-luận-và-đánh-giá)
9. [Gợi ý dàn ý cho quyển đồ án](#9-gợi-ý-dàn-ý-cho-quyển-đồ-án)
10. [Phụ lục: vị trí file](#10-phụ-lục-vị-trí-file)

---

## 1. Tóm tắt một trang

**Bài toán.** Từ hồ sơ khám sức khỏe nghề nghiệp của công nhân, và phim X-quang ngực nếu có, mô hình ước lượng **xác suất phim được đọc là nghi bụi phổi silic**. Web dùng xác suất này để gắn nhãn sàng lọc "có nguy cơ / nguy cơ thấp". Đây là công cụ **sàng lọc**, không phải chẩn đoán.

**Dữ liệu.**
- 8.030 lượt khám của khoảng 6.200 người, ở 5 tỉnh.
- Chỉ 1.835 lượt (23%) có phim X-quang.
- 12% số lượt mang nhãn dương tính: 25% ở nhóm có phim, 8% ở nhóm không phim.

**Mô hình đề xuất: PG (Patient Graph).**
- Mỗi lượt khám được biểu diễn thành **một đồ thị nhỏ**:
  - 6 nút cho 6 vùng phổi trên phim;
  - 6 nút cho 6 nhóm thông tin lâm sàng;
  - 1 nút tổng hợp.
- Một **Graph Transformer** (mạng nơ-ron cho các nút "trao đổi thông tin" theo cạnh) đọc đồ thị và cho ra xác suất.
- Không có phim thì 6 nút ảnh tắt, nên một mô hình phục vụ được cả hai nhóm người.

**Quy trình chính.**
1. Làm sạch dữ liệu và xác định "ai là ai".
2. Chia dữ liệu theo người.
3. Xử lý ảnh: tách phổi, che chữ, xóa phần ngoài phổi.
4. Trích đặc trưng ảnh bằng mô hình nền BioViL-T.
5. Mã hóa lâm sàng.
6. Dựng đồ thị.
7. Huấn luyện PG và 8 mô hình so sánh trên cùng giao thức.
8. Kiểm định giả thuyết đã khai báo trước.
9. Chấm tập test một lần (**vòng 1**, còn dùng tỉnh).
10. Theo yêu cầu thầy, **bỏ tỉnh khỏi mọi mô hình**, huấn luyện lại và chấm test **vòng 2**.
11. Chọn ngưỡng trên dev, xuất mô hình cho web.

**Kết quả chính (test vòng 2, không dùng tỉnh).** Các chỉ số được giải thích ở mục 4.4.

| Nhóm | Các mô hình tốt nhất | PG (bản web) |
|---|---|---|
| Có phim (AUC trong lô) | PG 0,710 ≈ C (hồi quy logistic chỉ trên ảnh) 0,709 ≈ L2 0,703 | 0,710 [0,607–0,800] |
| Không phim (ROC-AUC) | X2 (XGBoost) 0,699 | 0,673 [0,614–0,730] |

Mọi chênh lệch giữa PG và mô hình tốt nhất đều nằm trong khoảng tin cậy.

**Kết luận trung thực.**
1. Khi đã kiểm soát rò rỉ theo người và nhiễu theo lô chụp, **ghép ảnh với lâm sàng gần như không hơn chỉ dùng ảnh**. Ở nhóm có phim, ảnh mang gần như toàn bộ tín hiệu.
2. **Kiến trúc fusion không phải yếu tố quyết định**, và **cấu trúc giải phẫu của đồ thị không đóng góp**: nối cạnh ngẫu nhiên cho kết quả như nhau, cả ở vòng 1 lẫn vòng 2.
3. **Tỉnh từng "đỡ" điểm cho mọi mô hình lâm sàng.** Bỏ tỉnh làm ROC-AUC nhóm không phim của **mọi** mô hình giảm 0,03–0,04 trên test. Nhóm có phim gần như không đổi, vì ảnh mới là nguồn tín hiệu chính ở đó.
4. Mô hình chạy trên web là **PG không dùng tỉnh** (PG-noctx). Ngưỡng Youden: 0,163 cho có phim, 0,063 cho không phim.

---

## 2. Bài toán và dữ liệu

### 2.1. Bụi phổi silic và vì sao cần sàng lọc

**Bụi phổi silic** (silicosis) là bệnh phổi nghề nghiệp do hít bụi chứa silic tinh thể khi khai thác, nghiền đá, làm gốm sứ, vật liệu xây dựng…
- Bệnh tiến triển chậm, thường cần nhiều năm phơi nhiễm.
- Tổn thương hay xuất hiện hai bên phổi, ưu thế vùng trên.
- Chẩn đoán dựa vào phim X-quang ngực đọc theo bảng phân loại **ILO** (Tổ chức Lao động Quốc tế), vốn chia phổi thành 6 vùng.

Ý tưởng của hệ thống: giúp người lao động hoặc cơ sở y tế biết ai **nên được chụp hoặc đọc phim sớm**.

### 2.2. Đơn vị dữ liệu và nhãn

| Khái niệm | Nghĩa trong đồ án |
|---|---|
| **Lượt khám** | Một lần một người đến khám, ứng với một dòng dữ liệu. Có 8.030 lượt. |
| **Người** | Một người có thể khám 2–4 lần. Sau khi ghép các hồ sơ bị tách mã (mục 5.2) còn khoảng 6.210 người. |
| **Phương thức (modality)** | Một loại nguồn dữ liệu. Có hai: **ảnh** (phim X-quang) và **lâm sàng** (hỏi bệnh, khám, đo hô hấp). Dùng cả hai gọi là **đa phương thức**. |
| **Nhãn `ketqua`** | Đáp án mô hình phải đoán: 1 = phim được đọc là có dấu hiệu bụi phổi (theo ILO), 2 = không. Có cho mọi lượt. Chưa có từ điển mã (codebook) chính thức. |
| **`bnn`** | "Đã được công nhận bệnh nghề nghiệp" **trước** đợt khám, tức là tiền sử, không phải kết quả đợt này. Giai đoạn đầu dự án từng dùng `bnn` làm nhãn; đã đổi sang `ketqua` ngày 27/09/2026 (xem mục 5.1). |
| **Lô chụp (batch)** | Một đợt chụp: cùng cơ sở, cùng ngày, cùng máy. Có 18 lô. |
| **Tỉnh** | Nơi thu thập (5 tỉnh). **Đã bỏ khỏi mọi mô hình ở vòng 2** (mục 5.10). |

Lưu ý: nhóm không phim cũng có nhãn `ketqua`. Cách hiểu hợp lý là phim có được chụp và đọc, nhưng file ảnh không có trong bộ dữ liệu. Điều này **chưa xác nhận** với đơn vị cung cấp dữ liệu.

### 2.3. Con số dữ liệu dùng cho mô hình cuối

| Tập | Lượt | Có phim (ca dương) | Không phim (ca dương) |
|---|---|---|---|
| **Dev** (để phát triển) | 6.683 | 1.500 (367 → 24,5%) | 5.183 (427 → 8,2%) |
| **Test** (khóa) | 1.148 | 264 (69 → 26,1%) | 884 (69 → 7,8%) |
| Bỏ ra (dev của người đã có trong test) | 199 | 71 | 128 |

Nguồn: `PAG/results_v3/tuan1_phase0/P0_5_ghep_nguoi/`, `PAG/results_v3/tuan6_test_mot_lan/`.

**Tỉ lệ dương rất khác giữa hai nhóm** (25% so với 8%). Vì vậy mọi kết quả đều **báo riêng** cho nhóm có phim và nhóm không phim. Nếu gộp chung, mô hình chỉ cần "biết người này có phim" là đã xếp đúng nhiều cặp, làm AUC đẹp giả.

### 2.4. Thông tin lâm sàng

Bảng lâm sàng thô có 121 cột. Các biến được phép dùng chia thành 6 nhóm:

| Nhóm | Ví dụ biến |
|---|---|
| Nhân khẩu & thể trạng | giới, năm sinh, chiều cao, cân nặng, BMI, huyết áp, mạch, phân loại thể lực |
| Phơi nhiễm/nghề | tuổi nghề, số năm ở phân xưởng, ngành sản xuất, mức dùng bảo hộ (mũ, khẩu trang, găng…), **10 cấp nghề** (mục 5.3) |
| Hút thuốc | có hút, số điếu |
| Triệu chứng & tiền sử | ho, khạc đờm, khó thở, đau ngực, sụt cân, mệt mỏi, tiền sử hô hấp, `bnn` |
| Hô hấp ký | FVC, FEV1 đo được, tỉ số FEV1/FVC |
| Khám thực thể | lồng ngực, rung thanh, gõ, rì rào phế nang, ran theo 6 vùng |

**Biến bị cấm**, vì làm mô hình "nhìn trộm" đáp án hoặc lộ danh tính:
- Mọi trường đọc phim: mật độ, kích thước tổn thương, vùng tổn thương, chất lượng phim. Các trường này chỉ có giá trị khi `ketqua`=1, nên riêng việc ô có hay trống đã tiết lộ nhãn.
- Năm công nhận bệnh nghề nghiệp.
- Giá trị hô hấp ký "lý thuyết".
- Mã lô, ngày chụp, tên file.
- Họ tên, số điện thoại, số bảo hiểm.
- Từ vòng 2: **tỉnh**.

---

## 3. Công nghệ sử dụng

Mỗi dòng gồm: công nghệ là gì, hoạt động thế nào (ngắn gọn) và vì sao dự án dùng nó.

### 3.1. Môi trường và thư viện nền

| Công nghệ | Là gì / cơ chế | Dùng để làm gì trong dự án | Vì sao chọn |
|---|---|---|---|
| **Python 3.13** | Ngôn ngữ lập trình phổ biến nhất cho khoa học dữ liệu | Toàn bộ xử lý, huấn luyện, đánh giá, suy luận | Hệ sinh thái thư viện AI đầy đủ |
| **NumPy, pandas** | Thư viện xử lý mảng số và bảng dữ liệu | Đọc Excel/Stata, làm sạch, ghép bảng, tính chỉ số | Chuẩn mực, nhanh |
| **scikit-learn 1.7** | Thư viện học máy cổ điển | Hồi quy logistic, PCA, chia fold theo người, hiệu chuẩn Platt, tính AUC | Ổn định, dễ tái lập |
| **XGBoost 3.4** | Thư viện "rừng cây tăng cường" (xem 3.4) | Mô hình so sánh X0, X2 | Rất mạnh với dữ liệu dạng bảng |
| **PyTorch 2.6 (CUDA 12.4)** | Thư viện học sâu: tự tính đạo hàm và chạy trên GPU | PG, GAT, FT-Transformer, chạy BioViL-T và PSPNet | Linh hoạt, hầu hết mô hình y tế công bố bằng PyTorch |
| **GPU** (RTX 3060 Laptop; Google Colab T4) | Bộ xử lý song song, tính ma trận rất nhanh | Huấn luyện mạng nơ-ron, trích đặc trưng ảnh | Huấn luyện PG trên CPU quá chậm |
| **Git / GitHub** | Quản lý phiên bản mã | Lưu mã, báo cáo; mỗi kết quả gắn với một commit | Tái lập và kiểm chứng được. Dữ liệu bệnh nhân **không** đưa lên git |

### 3.2. Xử lý ảnh X-quang

| Công nghệ | Cơ chế hoạt động | Dùng ở đâu | Vì sao |
|---|---|---|---|
| **OpenCV** | Thư viện xử lý ảnh: đổi kích thước, cắt, tô | Pad vuông, resize 512, tô chữ | Nhanh, chuẩn |
| **torchxrayvision — PSPNet** | Mạng **phân đoạn** (segmentation): với mỗi pixel, đoán pixel đó thuộc phổi hay không. PSPNet nhìn ảnh ở nhiều tỉ lệ (Pyramid Scene Parsing) để vừa thấy chi tiết vừa thấy bố cục. Đã học sẵn trên X-quang ngực | Tách hai lá phổi → cắt khung quanh phổi, chia 6 vùng, xóa vùng ngoài phổi | Có sẵn, không cần tự vẽ mask. Mask của bộ Set B bị cấm dùng |
| **RapidOCR (mô hình DBNet)** | **OCR** (nhận dạng ký tự quang học). Chỉ dùng phần **phát hiện**: tìm hộp chứa chữ, **không đọc nội dung** | Tìm chữ in trên phim (tên cơ sở, ngày chụp…) | Chữ in là "dấu vân tay" của lô chụp. Mô hình có thể học thuộc chữ thay vì học tổn thương (mục 4.5). Không đọc nội dung nên không xử lý tên bệnh nhân |
| **Inpaint Telea (OpenCV)** | Tô lấp một vùng bằng cách lan dần màu từ các pixel xung quanh vào trong | Xóa chữ ngoài vùng phổi | Che chữ mà không để lại ô đen hình chữ nhật (bản thân ô đen cũng là dấu vết) |

### 3.3. Mô hình nền cho ảnh (trích đặc trưng)

| Khái niệm / công nghệ | Giải thích |
|---|---|
| **Đặc trưng (feature) / vector đặc trưng** | Dãy số tóm tắt nội dung một ảnh. Ở đây mỗi vùng phổi được tóm thành 512 số. |
| **Mô hình nền (foundation model)** | Mô hình lớn đã học sẵn trên rất nhiều dữ liệu, dùng lại cho bài toán khác. |
| **Đóng băng (frozen)** | Dùng mô hình nền nguyên trạng, không học thêm trên dữ liệu đồ án. |
| **BioViL-T** (Microsoft, gói `hi-ml-multimodal`) | Mạng CNN (họ ResNet-50) học **đồng thời** ảnh X-quang ngực và báo cáo của bác sĩ X-quang trên hàng trăm nghìn ca. Phương pháp là học đối sánh (contrastive): kéo ảnh và câu mô tả đúng của nó lại gần nhau. Đầu ra là một **bản đồ đặc trưng** 16×16 ô, mỗi ô 512 số, cho biết "ở chỗ này trên phim có gì". |
| **CheXFound** | Một mô hình nền X-quang khác (kiến trúc ViT-L/16). Đã thử để so sánh ở P0.1, **không chọn**: mang nhiều dấu vết lô hơn (mục 5.4). |

**Vì sao đóng băng mà không tinh chỉnh (fine-tune)?**
- Chỉ có 1.835 phim và 462 ca dương. Tinh chỉnh một mạng hàng chục triệu tham số trên lượng này dễ **quá khớp** (học thuộc dữ liệu học) và dễ học dấu vết lô.
- Một lần thử tinh chỉnh chéo theo fold ("crossfit") cho ra vector của 5 fold nằm ở 5 không gian khác nhau: chỉ nhìn vector là đoán đúng fold 100%. Bộ này đã bị loại (mục 5.1).
- Đóng băng thì mọi ảnh được mã hóa trong **cùng một không gian**, không rò rỉ nhãn.

**Lịch sử chọn mô hình ảnh.**
- Giai đoạn đầu đã tự huấn luyện BYOL-ResNet18, tinh chỉnh CheXNet-DenseNet121 và tinh chỉnh BioViL-T trên một bộ dữ liệu ảnh khác (Set A) với nhãn `bnn`. ROC-AUC lần lượt 0,832 / 0,847 / 0,90–0,91 trên 339 ảnh của Set A.
- Các con số đó **thuộc dữ liệu khác và nhãn khác**, không so được với kết quả cuối. Chúng chỉ là căn cứ để chọn BioViL-T làm encoder.

### 3.4. Các mô hình học máy

| Mô hình | Cơ chế hoạt động (đơn giản) | Vai trò |
|---|---|---|
| **Hồi quy logistic (LR)** | Cộng có trọng số các đặc trưng rồi đổi thành xác suất bằng hàm sigmoid (đường cong chữ S từ 0 đến 1). Tham số **C** điều chỉnh mức "kìm" trọng số để chống quá khớp: C nhỏ thì kìm mạnh. | Mô hình đơn giản, khó quá khớp, dễ giải thích. Dùng cho L0, C, L2. |
| **XGBoost** | Ghép nhiều **cây quyết định** nhỏ ("nếu tuổi > 50 và tuổi nghề > 10 thì…"). Mỗi cây mới học sửa lỗi của các cây trước (boosting). Cấu hình: 400 cây, độ sâu 4, tốc độ học 0,05. | Mô hình mạnh nhất thường gặp với dữ liệu bảng. Dùng cho X0, X2. |
| **Mạng nơ-ron / MLP** | Nhiều lớp phép nhân ma trận xen hàm phi tuyến; học bằng cách giảm dần sai số (gradient descent). | Thành phần của các mô hình dưới. |
| **Transformer / attention** | Mỗi phần tử ("token") nhìn mọi phần tử khác. **Attention** là trọng số tự học, cho biết nên "chú ý" phần tử nào nhiều. | Nền của FT-Transformer và PG. |
| **FT-Transformer (T0, T2)** | Mỗi cột lâm sàng thành một token; T2 thêm 6 token vùng ảnh. Mọi token nhìn nhau (attention đầy đủ). | Mô hình so sánh "phức tạp ngang PG nhưng không có cấu trúc đồ thị". |
| **Đồ thị, GNN** | **Đồ thị** gồm các **nút** nối bằng **cạnh**. **GNN** (Graph Neural Network) cho mỗi nút gom thông tin từ nút kề, gọi là truyền tin (message passing). | Nền của GAT, B3b, PG. |
| **GAT / GATv2** (Graph Attention Network) | GNN trong đó mỗi nút tự học mức chú ý tới từng hàng xóm. | Mô hình so sánh **patient-as-node**: mỗi người là một nút trong một đồ thị lớn nối người giống nhau (kNN). |
| **kNN** (k láng giềng gần nhất) | Với mỗi người, tìm k người giống nhất (theo độ tương tự cosin của đặc trưng lâm sàng). | Dựng đồ thị cho GAT và B3b (k ∈ {5, 10, 20}). |
| **Graph Transformer** (dùng trong PG) | Attention **chỉ được đi theo cạnh** của đồ thị, cộng thêm một **độ lệch học được theo loại cạnh**. Mỗi loại cạnh có thể mạnh yếu khác nhau. | Lõi của PG (mục 5.5). |
| **PCA** (phân tích thành phần chính) | Nén nhiều số (512) thành ít số (128) mà giữ phần lớn thông tin. "Whiten" là đưa các thành phần về cùng thang. | Nén vector vùng phổi trước khi đưa vào PG, T2. |

### 3.5. Huấn luyện và đánh giá

| Kỹ thuật | Giải thích | Dùng ở đâu |
|---|---|---|
| **Hàm mất mát BCE có trọng số lớp** | Đo mức sai của mô hình trên bài toán có/không. Ca dương hiếm nên được nhân trọng số (số âm / số dương) để mô hình không bỏ qua. | PG, T, GAT |
| **AdamW** | Thuật toán cập nhật trọng số phổ biến, có phạt trọng số lớn (weight decay). | Mọi mạng nơ-ron |
| **Dropout** | Khi học, tắt ngẫu nhiên một phần nơ-ron để chống học thuộc. | Mọi mạng nơ-ron |
| **Modality dropout** | Khi học, tắt ngẫu nhiên **toàn bộ** nút ảnh của một số người có phim (xác suất 0,2–0,5). Mô hình buộc phải biết đoán cả khi không có phim. | PG |
| **Early stopping** | Dừng học khi điểm trên phần kiểm tra không còn tăng sau 10 vòng (epoch). | Mọi mạng nơ-ron |
| **Dò siêu tham số** | **Siêu tham số** là các "nút vặn" người chọn trước: số chiều, số lớp, dropout, tốc độ học… Thử 30 bộ ngẫu nhiên, chọn bộ tốt nhất trên phần **validation nội bộ**. | PG, T0/T2 |
| **Nhiều seed** | **Seed** là "hạt giống ngẫu nhiên". Học lại 3 lần với 3 khởi tạo khác nhau rồi lấy trung bình để giảm may rủi. | PG, T, XGBoost |
| **Hiệu chuẩn Platt (calibration)** | Mô hình học có trọng số lớp nên xác suất thô bị đẩy cao. Platt khớp một hồi quy logistic nhỏ từ "điểm thô" sang "xác suất thật", để mô hình nói 30% thì đúng khoảng 30%. Làm **riêng** nhóm có phim và không phim, chỉ trên dữ liệu trong fold. | Mọi mô hình |
| **Bootstrap theo người** | Bốc ngẫu nhiên lại người (có hoàn lại) 1.000 lần, tính lại chỉ số mỗi lần để ra **KTC 95%** (khoảng tin cậy: khoảng mà giá trị thật nhiều khả năng nằm trong). | Mọi báo cáo |

### 3.6. Triển khai lên web

| Công nghệ | Vai trò |
|---|---|
| **Gói suy luận `PAG/xuat_app_pg/`** | Mã Python tự chứa. Nhận dữ liệu lâm sàng (và ảnh nếu có), chạy đúng các bước tiền xử lý như lúc học, trả xác suất, nhóm, ngưỡng và nhãn nguy cơ. Tự kiểm tra **SHA-256** (dấu vân tay file) của trọng số để chắc file không bị tráo. |
| **FastAPI** (dịch vụ `predict/` trong repo backend) | Web server Python, mở API `POST /predict/pg` gọi gói suy luận. |
| **Spring Boot** (backend chính) và **Next.js** (giao diện web) | Nhận form, gửi sang dịch vụ dự đoán, lưu kết quả, hiển thị và xuất báo cáo. Phần này do nhóm web phụ trách, không mô tả chi tiết ở đây. |

---

## 4. Nguyên tắc đánh giá trung thực (chống "đường tắt")

Mục này là **xương sống phương pháp** của đồ án. Nhiều kết quả "đẹp" ở giai đoạn đầu hóa ra là giả vì vi phạm các nguyên tắc dưới đây. Người mới nên hiểu mục này trước khi đọc các con số.

### 4.1. Dev và test

- **Test** (1.148 lượt) bị **khóa** từ đầu. Không ai được xem nhãn hay chấm điểm cho đến khi mọi lựa chọn đã chốt. Sau đó chấm **một lần**. Đây là con số khách quan nhất.
- Thực tế test đã được chấm **hai vòng**: vòng 1 có tỉnh, vòng 2 bỏ tỉnh. Vòng 2 được quyết định **sau khi đã xem kết quả vòng 1**, nên không hoàn toàn độc lập. Điều này đã được ghi công khai trong file khai báo vòng 2 (mục 5.10).
- **Dev** (6.683 lượt) dùng cho mọi việc phát triển: chọn đặc trưng, chọn mô hình, chọn tham số, chọn ngưỡng.

### 4.2. Chia theo người, k-fold, out-of-fold

- **Rò rỉ chủ thể (subject leakage):** nếu cùng một người có một lượt khám ở phần học và một lượt ở phần chấm, mô hình chỉ cần "nhận ra người quen" là đoán đúng. Kết quả đẹp giả.
- Vì vậy mọi phép chia đều làm **theo người**, bằng `StratifiedGroupKFold`: giữ trọn mỗi người trong một phần, và giữ tỉ lệ dương gần nhau giữa các phần.
- Dev chia thành **5 fold** (5 phần). Mỗi lần học trên 4 phần, chấm phần còn lại, lặp 5 lần. Điểm thu được gọi là **out-of-fold (OOF)**: mỗi người được chấm bởi mô hình **chưa từng học người đó**. Mọi con số dev trong tài liệu này là OOF.
- **Validation nội bộ:** khi cần chọn siêu tham số, cắt tiếp một phần trong 4 fold học. Không bao giờ chọn trên fold dùng để báo cáo.

### 4.3. Mọi bước "học từ dữ liệu" đều làm trong fold

Điền giá trị thiếu, chuẩn hóa, mã hóa danh mục, PCA, hiệu chuẩn, chọn ngưỡng: tất cả **chỉ học trên phần huấn luyện** của từng fold. Nếu học trên cả bảng, thông tin của người sẽ bị chấm đã lọt vào mô hình.

Dự án có một phép kiểm tra tự động: **xóa trắng** mọi hàng ngoài phần học rồi mã hóa lại. Kết quả của phần học phải giống hệt.

### 4.4. Chỉ số đánh giá

| Chỉ số | Nghĩa | Mốc "đoán bừa" |
|---|---|---|
| **ROC-AUC** | Lấy ngẫu nhiên một ca bệnh và một ca không bệnh: xác suất mô hình chấm ca bệnh cao hơn. | 0,5 (1 = hoàn hảo) |
| **AUC trong lô** | Tính AUC riêng trong từng lô chụp rồi lấy trung bình theo cỡ lô. Loại phần điểm mô hình có được nhờ "nhận ra lô nào nhiều bệnh". **Chỉ số chính cho nhóm có phim.** | 0,5 |
| **PR-AUC** | Độ chính xác trung bình khi đi tìm ca bệnh. Hợp với dữ liệu ít ca dương. | bằng tỉ lệ dương (0,25 / 0,08) |
| **Brier** | Trung bình bình phương sai giữa xác suất và nhãn thật. Càng thấp càng tốt; đo xác suất có "thật thà" không. | Brier của "luôn đoán tỉ lệ nền" |
| **Độ nhạy (sensitivity)** | Tỉ lệ ca bệnh được báo "có nguy cơ". | — |
| **Độ đặc hiệu (specificity)** | Tỉ lệ người không bệnh được báo "nguy cơ thấp". | — |
| **Δ (delta) ghép cặp** | Hiệu chỉ số giữa hai mô hình trên **cùng** những người, cùng các lần bootstrap. KTC chứa 0 thì **chưa phân biệt được**; KTC nằm trọn trên 0 thì mới được nói "hơn". | — |

### 4.5. Nhiễu theo lô chụp, chữ trên phim và tỉnh

Mỗi lô chụp có "dấu vân tay" riêng: máy, độ sáng, chữ in tên cơ sở hay ngày chụp. Nếu một lô tình cờ có nhiều ca bệnh, mô hình có thể học "**lô này = bệnh**" thay vì học tổn thương. Đây gọi là **đường tắt (shortcut)**.

Dự án đo và giảm đường tắt này bằng bốn cách:
- **Probe đoán lô:** cho một hồi quy logistic đoán ảnh thuộc lô nào từ vector đặc trưng. Đoán càng trúng thì vector càng mang dấu vết lô.
- **AUC trong lô**, như mục 4.4.
- **Δ lô + ảnh so với chỉ lô:** ảnh có thêm thông tin ngoài lô không.
- **LOBO (leave-one-batch-out):** bỏ hẳn một lô khỏi phần học rồi chấm trên lô đó.

Thêm vào đó là bước tiền xử lý ảnh **che chữ và xóa vùng ngoài phổi** (mục 5.4).

**Tỉnh** là đường tắt cùng loại, nằm bên phía lâm sàng. Mỗi tỉnh ứng với một đợt thu thập có tỉ lệ bệnh riêng, nên biết tỉnh là đoán được phần nào tỉ lệ bệnh mà không cần nhìn người bệnh. Vì vậy tỉnh bị bỏ ở vòng 2 (mục 5.10).

### 4.6. Khai báo trước và chấm test

- **Khai báo trước (pre-registration):** các giả thuyết, phép so sánh, biên chấp nhận được ghi vào file `khai_bao_truoc_v3.json` và commit **trước khi** có kết quả, để không thể "chỉnh tiêu chí theo kết quả".
- **Khóa cấu hình:** trước khi mở test, ghi lại mô hình nào, file dự đoán nào (kèm mã băm) sẽ được chấm, trong file `khoa_cau_hinh.json`. Sau khi xem số test thì **không** sửa mô hình nữa.

---

## 5. Quy trình phát triển từng bước

### Sơ đồ tổng thể (phiên bản cuối)

```
 Dữ liệu thô: 8.030 lượt khám (Excel/Stata)  +  1.835 phim X-quang
        │
        ▼
 [5.2] Định danh người, ghép hồ sơ bị tách mã → chia dev/test và 5 fold THEO NGƯỜI
        │
        ├──────────────────────────────┐
        ▼                              ▼
 [5.3] NHÁNH LÂM SÀNG               [5.4] NHÁNH ẢNH
  chọn biến hợp lệ → 6 nhóm         ảnh xám → tách phổi (PSPNet)
  10 cấp nghề theo mức bụi          → phát hiện & tô chữ (RapidOCR+Telea)
  điền thiếu + cờ thiếu + z-score   → cắt quanh phổi → xóa ngoài phổi (V2)
  one-hot danh mục (trong fold)     → BioViL-T đóng băng → 6 vector vùng
        │                              │  (QA tự động + QA bằng mắt)
        └──────────────┬───────────────┘
                       ▼
 [5.5] GHÉP (FUSION): dựng đồ thị mỗi lượt khám → PG (Graph Transformer)
        + 8 mô hình so sánh: L0, C, L2, X0, X2, GAT, B3b, T2 (cùng fold)
                       ▼
 [5.6] Huấn luyện 5 fold × 30 cấu hình × 3 seed → hiệu chuẩn Platt → OOF
                       ▼
 [5.7] Kiểm định H1–H3 đã khai báo trước (dev)
                       ▼
 [5.8] Khóa 9 mô hình → chấm TEST vòng 1 (còn tỉnh)
                       ▼
 [5.9] Xuất PG cho web
                       ▼
 [5.10] VÒNG 2: bỏ tỉnh khỏi MỌI mô hình → học lại → khai báo vòng 2 → chấm TEST vòng 2
                       ▼
 [7]   Chọn ngưỡng trên dev → tích hợp web (PG-noctx)
```

### 5.1. Giai đoạn đầu và bài học (07–10/2026)

Dự án không đi thẳng tới thiết kế cuối. Các hướng đã thử và lý do thay đổi như sau. Phần này nên đưa vào quyển đồ án vì nó giải thích **tại sao** quy trình cuối chặt chẽ như vậy.

| Hướng đã thử | Kết quả lúc đó | Vì sao bỏ hoặc sửa |
|---|---|---|
| **Nhánh ảnh:** tinh chỉnh CNN (BYOL-ResNet18, CheXNet, BioViL-T) trên bộ Set A, nhãn `bnn` | AUC 0,83–0,91 trên Set A | Dữ liệu và nhãn khác bài toán cuối. Tinh chỉnh chéo trên chính dữ liệu đồ án (crossfit) cho vector 5 fold ở 5 không gian khác nhau → **loại**. Giữ lại: chọn BioViL-T, dùng **đóng băng**. |
| **Nhánh lâm sàng:** mạng Keras đa đầu vào (Embedding nghề + LSTM 6 vùng + Dense), nhãn `bnn` | ROC-AUC 0,956 trên test cũ | `bnn` là **tiền sử** (97/99 ca được công nhận trước đợt khám), không phải kết quả khám. Cách chia ngẫu nhiên đầu tiên để 241 người nằm ở cả dev lẫn test. Đổi nhãn sang `ketqua` thì nhánh này chỉ còn ROC-AUC khoảng 0,64. Giữ lại: luật xác định người, **10 cấp nghề**. |
| **Fusion kiểu patient-as-node:** mỗi người là một nút, nối người giống nhau (kNN), dùng GAT | Ban đầu có vẻ hữu ích cho người không phim | Đợt kiểm chứng 30/09 phát hiện đồ thị kNN hỏng: **93% cạnh nối người cùng fold**. Mức "giống nhau thì nối nhau" của lớp dương chỉ 1,25 lần so với ngẫu nhiên. Giữ lại GAT và B3b làm **mô hình so sánh**. |
| **PAG bản 2** (04/10): mỗi lượt khám là một đồ thị | — | Phase 0 phát hiện: còn **rò rỉ chủ thể** do một người bị tách thành nhiều mã; vector ảnh mang **dấu vết lô** rất rõ. Vì vậy phải làm lại xử lý ảnh và chia fold → **bản 3 (PG)**. |

### 5.2. Bước 1 — Định danh người và chia dữ liệu

**Vấn đề.** Cùng một người có thể bị ghi tên sai một chữ ở hai lần khám. Ví dụ thật: hai hồ sơ khác nhau đúng một chữ cái trong tên, nhưng trùng năm sinh, tỉnh và số điện thoại. Nếu coi là hai người, hai lượt của họ có thể rơi vào hai fold khác nhau, và đó là rò rỉ.

**Cách làm.**
1. Mã người gốc `patient_uid`: ưu tiên số điện thoại và các trường định danh, lưu dưới dạng **mã băm** để không lộ tên.
2. **P0.5 (ghép nới lỏng):** coi là cùng người nếu trùng họ tên đã chuẩn hóa + năm sinh + giới + tỉnh. Gộp bằng thuật toán **union-find**: hai lượt chung mã hoặc chung khóa thì cùng người.
   - Trước khi ghép, **17,1%** số lượt thuộc nhóm "một người nằm ở nhiều fold".
   - Sau khi ghép và chia lại: **0%**.
   - Tỉnh chỉ dùng ở bước ghép hồ sơ này, không phải đặc trưng của mô hình.
3. **Giữ nguyên tập test**, bỏ khỏi dev 199 lượt của những người đã có trong test.
4. Chia lại dev thành 5 fold theo người đã ghép, phân tầng theo nhãn × có/không phim, seed 42.

**Kết quả.** Dev 6.683 lượt và 5.214 người. Các fold cân bằng: 1.330–1.345 lượt mỗi fold, tỉ lệ dương 10,7–12,6%. File fold chuẩn duy nhất: `PAG/cache_v3/p05_folds.npz`, **dùng chung cho cả hai vòng**.

### 5.3. Bước 2 — Nhánh lâm sàng

1. **Chọn biến:** chỉ dùng biến trong danh sách được phép (mục 2.4). Bỏ cột năm (năm công nhận bệnh nghề nghiệp), vì cột này chỉ có ở người `bnn`=Có nên tiết lộ `bnn`.
2. **Gom 6 nhóm** theo ý nghĩa y khoa (mục 2.4). Mỗi nhóm sẽ là một nút trong đồ thị.
3. **10 cấp nghề theo mức bụi.** Tên công việc có khoảng 1.000 cách ghi khác nhau ("nghiền đá", "nghien da", "CN nghiền"…). Bộ quy tắc từ khóa `classify_job_10_levels` (file `scripts/patient_identity.py`) gom chúng thành:
   - lv1 bụi nặng (khai thác, đá, nghiền, luyện);
   - lv2 gia công, khoan, mài, xây;
   - lv3 sửa chữa, cơ khí, hàn, điện;
   - lv4 cân, đóng gói;
   - lv5 công nhân sản xuất chung;
   - lv6 vận hành máy, lái xe;
   - lv7 kiểm nghiệm;
   - lv8 văn phòng;
   - lv9 ghi "không / ở nhà / tự do";
   - lv10 không xác định.

   Ô trống giữ nguyên là "thiếu". Áp dụng cho 4 cột nghề. Đây là quy tắc **nhóm tự định nghĩa**, cần ghi vào hạn chế. Bộ JEM (ma trận công việc – phơi nhiễm) 33 nhóm đã được thử, không thêm giá trị, nên không dùng.
4. **Mã hóa, học trong fold:**
   - Biến số: điền ô trống bằng **trung vị**, thêm **cột cờ thiếu** (0/1, "ô này vốn trống"), rồi đổi sang **z-score** = (giá trị − trung bình) / độ lệch chuẩn để mọi biến cùng thang đo.
   - Biến danh mục: **one-hot**, tức mỗi giá trị một cột 0/1. Chỉ giữ giá trị xuất hiện ít nhất 20 lần, tối đa 15 giá trị; trống là một giá trị riêng.
   - Một nhóm trống hoàn toàn thì nút của nhóm đó **vắng mặt** trong đồ thị.

**Phát hiện quan trọng (P0.6):** nhóm "khám thực thể" (ran, gõ đục, rung thanh theo 6 vùng) **gần như trống**: thiếu 88% và hầu như chỉ có giá trị "bình thường". Vì vậy cả nhóm gộp thành 1 nút, bỏ ý tưởng nối khám theo vùng với ảnh theo vùng (cạnh E6).

### 5.4. Bước 3 — Nhánh ảnh

**Tiền xử lý từ ảnh gốc (P0.2)**, các bước theo thứ tự:

1. Chuyển ảnh xám và **pad vuông** (thêm viền đen thành hình vuông để resize không méo).
2. **Kiểm tra đảo âm.** Một số phim lưu ngược màu. Cho PSPNet tách phổi trên cả ảnh và ảnh đảo (255 − x); nếu ảnh đảo cho mask phổi "chắc" hơn rõ rệt thì đảo lại.
3. **Tách phổi** bằng PSPNet, giữ mảng lớn nhất mỗi bên (2 lá phổi).
4. **Phát hiện chữ** bằng RapidOCR trên ảnh gốc độ phân giải 1024. Loại các hộp chạm phổi, nghiêng hơn 15° hoặc cao hơn 6% ảnh. **Tô (inpaint)** phần chữ nằm ngoài hộp bao hai phổi.
5. **Cắt theo hộp bao hai phổi** + lề 5%, pad vuông, resize 512 → gọi là **V1**. Không dùng CenterCrop (cắt giữa cố định) như cách cũ, vì cách đó có thể mất đỉnh phổi.
6. **V2** = V1 và xóa mọi pixel ngoài mask phổi (nới 1%). Đây là **bản dùng cuối cùng**.

**Kiểm tra chất lượng (QA).**
- QA tự động gắn cờ: đảo âm, không đủ 2 phổi, tỉ lệ trái/phải lạ, mask chạm mép, còn chữ, diện tích bất thường. Có 272/1.835 ảnh (14,8%) bị ít nhất một cờ.
- QA bằng mắt: chấm 315 ảnh, gồm 50 ảnh ngẫu nhiên phân tầng theo lô × nhãn và toàn bộ ảnh bị cờ.
- **Kết quả:** 48/50 ảnh ngẫu nhiên đạt (96%, cổng yêu cầu ≥ 90%). **Không ảnh nào còn chữ đọc được.**

**Trích đặc trưng.**
- Ảnh V2 → BioViL-T đóng băng → bản đồ 16×16 ô × 512 số.
- Chia mỗi lá phổi theo chiều cao thành 3 tầng (1/3, 2/3) → **6 vùng ILO**: phải trên, giữa, dưới (RU, RM, RL) và trái trên, giữa, dưới (LU, LM, LL).
- **Vector vùng** = trung bình có trọng số của các ô nằm trong mask vùng đó (masked average pooling) → 6 vector × 512 số. Kèm **diện tích** mỗi vùng.
- **C** = trung bình 6 vector vùng → một vector 512 số cho cả phim.

**Đo nhiễu lô (P0.1)** trên 1.571 lượt có phim của dev cũ, chưa ghép người:

| Đặc trưng | Probe đoán lô (đoán bừa 0,108) | AUC trong lô | Δ lô + ảnh so với chỉ lô [KTC 95%] |
|---|---|---|---|
| Cũ — toàn ảnh, chưa che chữ, CenterCrop | 0,450 | 0,716 | +0,078 [+0,052; +0,106] |
| V1 — BioViL-T, toàn ảnh | 0,424 | 0,707 | +0,069 [+0,043; +0,095] |
| **V2 — BioViL-T, toàn ảnh** | **0,375** | **0,748** | **+0,097 [+0,073; +0,124]** |
| V2 — CheXFound, toàn ảnh | 0,513 | 0,725 | +0,087 [+0,057; +0,119] |

Nguồn: `PAG/results_v3/tuan1_phase0/P0_1_nhieu_lo_V1_V2/`.

Cách đọc:
- V2 làm vector **ít dấu vết lô hơn** (probe 0,450 → 0,375) và **AUC trong lô cao hơn**.
- Ảnh có thông tin thật ngoài lô, vì KTC của Δ nằm trọn trên 0.
- BioViL-T tốt hơn CheXFound ở cả hai mặt.

Thận trọng:
- Bảng **không có KTC ghép cặp** cho chênh lệch V1 → V2.
- Một pipeline độc lập trên nhánh PAG chỉ thấy V1 0,711 → V2 0,715.
- Vì vậy kết luận "tiền xử lý quan trọng" nên viết là **gợi ý**, không phải khẳng định chắc chắn.

**Chọn cách biểu diễn ảnh (việc 1)** trên dev mới, 1.500 lượt có phim, chỉ số AUC trong lô:

| Cách | Số chiều | AUC trong lô [KTC 95%] |
|---|---|---|
| A — toàn ảnh | 512 | 0,730 [0,696; 0,762] |
| **C — trung bình 6 vùng** | 512 | **0,740 [0,704; 0,771]** |
| D — 6 vùng nối lại | 3.072 | 0,717 [0,678; 0,750] |
| S — stacking 6 mô hình vùng | 6 điểm | 0,740 [0,702; 0,774] |

Nguồn: `PAG/results_v3/tuan1_phase0/viec1b_vung_tinh_chinh_C_stacking_V2/`.

Chia vùng **không giúp** khi dùng hồi quy logistic: S − C = 0,000 [−0,024; +0,024]. C được chọn làm biểu diễn ảnh cho các mô hình so sánh. PG vẫn dùng 6 vùng riêng, vì đó là ý tưởng cốt lõi của đề tài.

### 5.5. Bước 4 — Ghép hai nguồn (fusion): PG và các mô hình so sánh

**Fusion** là cách ghép thông tin ảnh với lâm sàng. Đồ án so sánh 4 kiểu ghép, với **cùng dữ liệu, cùng fold, cùng hiệu chuẩn**:

| Mã | Mô hình | Đầu vào | Kiểu ghép |
|---|---|---|---|
| **L0** | Hồi quy logistic | chỉ lâm sàng | — (mốc lâm sàng) |
| **C** | Hồi quy logistic | chỉ ảnh (vector C), chỉ người có phim | — (mốc ảnh) |
| **L2** | Hồi quy logistic | lâm sàng + C (0 nếu không phim) + cờ có phim | **Nối đặc trưng** (early fusion) |
| **X0 / X2** | XGBoost | lâm sàng / lâm sàng + C | Nối đặc trưng |
| **GAT** | GATv2 2 lớp trên đồ thị kNN người–người | lâm sàng + C | **Patient-as-node** |
| **B3b** | MLP trên đặc trưng L2 + điểm nguy cơ trung bình của hàng xóm có phim | lâm sàng + C | Patient-as-node, không học trên đồ thị |
| **T0 / T2** | FT-Transformer | lâm sàng / lâm sàng + 6 token vùng | **Token Transformer** |
| **PG** | Graph Transformer trên đồ thị của từng lượt khám | lâm sàng + 6 vùng ảnh | **Patient-as-graph** (đề xuất) |

#### Cấu trúc đồ thị PG

Mỗi lượt khám là một đồ thị gồm **14 nút**:

```
 Nút 0–5  : 6 vùng phổi   RU  RM  RL | LU  LM  LL     (chỉ có khi có phim)
 Nút 6–11 : 6 nhóm lâm sàng  Nhân khẩu · Phơi nhiễm/nghề · Hút thuốc ·
            Triệu chứng & tiền sử · Hô hấp ký · Khám thực thể
 Nút 12   : bối cảnh (tỉnh)  — có ở vòng 1; TẮT ở vòng 2 và bản web (PG-noctx)
 Nút 13   : nút tổng hợp ("bệnh nhân ảo", CLS) — nối với mọi nút
```

Các loại cạnh nói lên "ai được trao đổi thông tin với ai":

| Cạnh | Nối | Ý nghĩa |
|---|---|---|
| E1 | trên–giữa–dưới **cùng một phổi** | quan hệ giải phẫu dọc |
| E2 | phải–trái **cùng tầng** | silic thường đối xứng hai bên |
| E3 | giữa các nhóm lâm sàng | các yếu tố lâm sàng ảnh hưởng nhau |
| E4 | nhóm lâm sàng ↔ từng vùng phổi | lâm sàng "gợi ý" vùng nào cần nhìn |
| E5 | nút tổng hợp ↔ mọi nút | gom thông tin để ra quyết định |

Có phim: 14 nút, 71 cạnh. Không phim: 8 nút, 22 cạnh (bản có tỉnh). Nút vắng mặt thì cạnh của nó cũng vắng.

#### Cách PG xử lý một lượt khám

1. **Đưa mỗi nút về cùng kích thước** (64 hoặc 128 số):
   - Nút vùng: vector vùng đã PCA 128 + diện tích → lớp tuyến tính + "nhãn vị trí" vùng.
   - Nút lâm sàng: các cột đã mã hóa của nhóm → MLP 2 lớp riêng cho từng nhóm.
2. **2–3 lớp Graph Transformer.** Mỗi nút tính attention **chỉ với hàng xóm có cạnh nối và đang có mặt**. Điểm attention được cộng thêm một **độ lệch theo loại cạnh** (E1…E5) do mô hình tự học, có 4 "đầu" attention song song. Sau đó qua một mạng truyền thẳng (feed-forward), có nối tắt (residual) và chuẩn hóa (LayerNorm).
3. **Đọc ra (readout):** lấy vector của nút tổng hợp ở lớp cuối → MLP → một con số → sigmoid → xác suất.
4. **Hiệu chuẩn Platt** riêng cho nhóm có phim và không phim.

**Vì sao thiết kế như vậy (giả thuyết của đề tài):**
1. Cạnh giải phẫu E1/E2 giúp mô hình hiểu tổn thương lan theo vùng (kiểm định H2).
2. Một mô hình duy nhất xử lý được cả người có và không có phim, nhờ nút vắng mặt và modality dropout (kiểm định H1).
3. Cấu trúc đồ thị tốt hơn "cho mọi thứ nhìn nhau" như Transformer thường (kiểm định H3).

Ba biến thể dùng để kiểm chứng:
- **PG-global**: 1 nút ảnh (C) thay cho 6 nút vùng.
- **PG-shuffle**: 7 cạnh E1/E2 bị nối ngẫu nhiên giữa các vùng, giữ nguyên số cạnh.
- **PG-drop**: khi đánh giá thì giấu hết ảnh, để xem PG phục vụ người chưa có phim ra sao.

### 5.6. Bước 5 — Huấn luyện

Với **mỗi fold k** (k = 0…4):

1. **Chọn cấu hình.** Thử 30 bộ siêu tham số, lấy ngẫu nhiên (seed 42) từ lưới:
   - số chiều {64, 128};
   - số lớp {2, 3};
   - dropout {0,1; 0,3};
   - tốc độ học {3·10⁻⁴; 10⁻³};
   - weight decay {10⁻⁴; 10⁻²};
   - modality dropout {0,2; 0,3; 0,5}.

   Học trên 3 fold, chấm trên fold validation nội bộ (k+1) mod 5. Tiêu chí là trung bình ROC-AUC của nhóm có phim và không phim. Tối đa 80 epoch, early stopping sau 10 epoch không cải thiện. Phần mã hóa cũng được học lại chỉ trên 3 fold đó (bản mã hóa "nội").
2. **Học lại** cấu hình tốt nhất trên cả 4 fold (bản mã hóa "ngoài"), với số epoch tốt nhất ở bước 1, **3 seed**, lấy trung bình.
3. **Dự đoán** fold k (OOF) và tập test. Dự đoán test lưu lại nhưng **không chấm**; dự đoán test cuối là trung bình 5 fold.
4. **Hiệu chuẩn Platt**, học trên fold validation nội bộ, riêng hai nhóm.

Các mô hình so sánh dùng cùng giao thức:
- LR chỉnh C bằng CV nội bộ 5 fold theo người (lưới 10⁻⁶…10).
- XGBoost tham số cố định, 3 seed.
- GAT và B3b chọn k ∈ {5, 10, 20} trên validation nội bộ.
- T0/T2 dò 30 cấu hình như PG.

Huấn luyện chạy trên GPU. Thời gian huấn luyện chưa được đo một cách hệ thống. Riêng bước xuất trọng số (học lại 5 fold × 3 seed, không dò cấu hình) mất khoảng 2 phút trên GPU.

### 5.7. Bước 6 — Kiểm định giả thuyết đã khai báo trước (dev vòng 1, 07/11/2026)

**Không kém (non-inferiority)** nghĩa là "dù xấu nhất, PG chỉ kém tối đa 0,02 AUC": đạt khi cận dưới KTC của Δ lớn hơn −0,02. **Holm** là cách siết ngưỡng khi làm nhiều phép so sánh cùng lúc, để tránh "ăn may".

| Giả thuyết | Câu hỏi | Δ (PG − đối chứng) [KTC 95%] | Kết luận |
|---|---|---|---|
| **H1a** | Có phim: PG không kém C? (AUC trong lô) | −0,012 [−0,047; +0,022] | **Không đạt**: chưa chứng minh được không kém, nhưng cũng **không chứng minh PG kém** |
| **H1b** | Không phim: PG không kém L0? (ROC-AUC) | −0,024 [−0,043; −0,005] | **Không đạt**: PG **kém thật** |
| **H2** | Cạnh giải phẫu có giúp? (PG so với PG-shuffle) | −0,001 [−0,005; +0,002] | **Không đạt**: xáo cạnh mà điểm không đổi |
| **H3a** | Có phim: PG không kém T2? | +0,072 [+0,035; +0,106] | **Đạt** |
| **H3b** | Không phim: PG không kém T2? | +0,028 [+0,007; +0,050] | **Đạt** |

Nguồn: `PAG/results_v3/tuan4_so_sanh_chinh_nghe10/`.

Theo kế hoạch đã khai báo, H1 và H2 cùng không đạt thì phải **dừng phát triển mô hình**. Ngày 11/11, thầy chỉ đạo:
- dừng thực nghiệm;
- khóa 9 mô hình (C, L0, L2, X0, X2, GAT, B3b, T2, PG);
- chấm test một lần;
- viết bài theo hướng "benchmark có kiểm soát đường tắt".

So sánh khám phá (không khai báo trước, chỉ tham khảo): **PG 6 vùng hơn PG-global** ở nhóm có phim: +0,060 [+0,027; +0,090]. Tức là *bên trong PG*, tách 6 vùng tốt hơn 1 nút ảnh. Nhưng chỉ cần trung bình 6 vùng rồi dùng hồi quy logistic (C) là đã đạt mức đó.

### 5.8. Bước 7 — Chấm test vòng 1 (15/11/2026, còn dùng tỉnh)

Khóa ngày 11/11 trong `khoa_cau_hinh.json` (kèm mã băm từng file dự đoán), rồi chấm cả 9 mô hình cùng lúc. Kết quả tóm tắt ở mục 6.3.

Đã kiểm tra script chấm trước bằng cách chạy trên dự đoán dev; số khớp báo cáo dev.

Có thêm **phân tích độ nhạy**: bỏ 57 lượt "`bnn`=Có nhưng `ketqua`=2" (tiền sử và đọc phim mâu thuẫn). Kết luận không đổi.

### 5.9. Bước 8 — Xuất mô hình cho web

1. **Xuất trọng số** (`v3_xuat_pg.py`): học lại 5 fold × 3 seed đúng cấu hình đã chọn và lưu 15 mạng cùng bộ mã hóa và tham số Platt. Kiểm tra: điểm tái tạo lệch điểm gốc tối đa 4·10⁻⁷.
2. Bản đầu (22/11) là PG có tỉnh. Sau vòng 2, bản web được thay bằng **PG-noctx** (`results_v3/tuan8_xuat_web_noctx/`, tái tạo khớp hoàn toàn).
3. **Kiểm tra gói suy luận** (`kiem_tra.py --ten PG-noctx`):
   - tái tạo điểm OOF và điểm test (chỉ so điểm, không dùng nhãn) lệch tối đa 4·10⁻⁷ → **ĐẠT**;
   - gửi kèm tỉnh bất kỳ không làm đổi xác suất.
4. **Tích hợp web:** thư mục trọng số xuất bằng `v3_xuat_pg.py` (`mo_hinh_PG_noctx_web/`, ~28 MB, chỉ gồm tham số mô hình và thống kê chuẩn hoá, không chứa dữ liệu bệnh nhân) được chép cùng gói `PAG/xuat_app_pg/` vào `predict/ml/pg/` của [repo backend](https://github.com/Hnim2910/silicosis-backend). Dịch vụ FastAPI gọi gói `du_doan_pg.py`.

### 5.10. Bước 9 — Vòng 2: bỏ tỉnh khỏi mọi mô hình (26/11–01/12/2026)

**Vì sao.** Thầy chỉ đạo: "bỏ thông tin tỉnh đi, công nhân ở bên Thái Nguyên nên tỉnh toàn bên đó, dễ bị học tắt". Các bằng chứng tỉnh là đường tắt:
- chỉ biết tỉnh đã đạt ROC-AUC khoảng 0,60 ở nhóm không phim;
- Bình Định không phim gần như không có ca bệnh (~3/538);
- mô hình có tỉnh chỉ nhận được đúng 5 tỉnh, phi thực tế khi đưa lên web.

**Cách làm** (khai báo trong `results_v3/tuan9_vong2_botinh/khai_bao_vong2.json`):

| Mô hình | Cách bỏ tỉnh |
|---|---|
| L0, L2, X0, X2, GAT, B3b, T2 | Bật `PG_BOTINH=1` để xóa cột tỉnh khỏi nhóm bối cảnh. **Dò lại tham số từ đầu.** Kết quả mang đuôi `_botinh`, không ghi đè vòng 1. |
| PG → **PG-noctx** | Tắt hẳn nút tỉnh (`use_ctx=False`), dò lại 30 cấu hình. |
| PG-shuffle → **PG-shuffle-noctx** | Xáo cạnh như PG-shuffle, dùng lại cấu hình PG-noctx đã chọn ở từng fold. |
| C | Chỉ dùng ảnh nên giữ nguyên vòng 1. Đã kiểm: dự đoán trùng hoàn toàn. |

**Giữ nguyên so với vòng 1:** fold, dev/test, đặc trưng ảnh, 10 cấp nghề, không gian dò cấu hình, số seed, hiệu chuẩn, chỉ số, các phép so sánh.

**Thứ tự thực hiện:**
1. Học lại mọi mô hình trên dev.
2. Viết khai báo vòng 2.
3. Chạy thử script chấm trên dev OOF.
4. Chấm test **một lần**. Script `v3_test_vong2.py` kiểm mã băm của các file dự đoán và từ chối chạy lại nếu đã có kết quả.

**Minh bạch (phải ghi trong quyển và bài báo):**
- Test vòng 1 **đã được xem** trước khi quyết định làm vòng 2. Vòng 2 vì vậy **không phải đánh giá độc lập hoàn toàn**; phải báo cả số vòng 1.
- File khai báo vòng 2 **không được commit trước khi chấm**; điều này được ghi trong mục `lich_su_sua` của chính file. Thay vào đó, báo cáo ghi mã băm SHA-256 của file khai báo và của script chấm. Mã băm chứng minh hai file không bị sửa **sau** khi chấm, nhưng không chứng minh được thời điểm viết.

---

## 6. Bảng so sánh các mô hình

### 6.1. Tập test vòng 2 — không dùng tỉnh (bảng chính)

| Mô hình | Có phim: ROC-AUC | Có phim: **AUC trong lô** [KTC 95%] | Có phim: PR-AUC | Không phim: **ROC-AUC** [KTC 95%] | Không phim: PR-AUC |
|---|---|---|---|---|---|
| L0 (LR, lâm sàng) | 0,594 | 0,541 [0,433–0,654] | 0,379 | 0,660 [0,599–0,714] | 0,145 |
| **C** (LR, chỉ ảnh) | **0,767** | 0,709 [0,628–0,788] | **0,578** | — | — |
| L2 (LR, lâm sàng + ảnh) | 0,745 | 0,703 [0,610–0,784] | 0,565 | 0,663 [0,603–0,714] | 0,151 |
| X0 (XGBoost, lâm sàng) | 0,633 | 0,585 [0,485–0,676] | 0,398 | 0,684 [0,632–0,739] | 0,138 |
| **X2** (XGBoost, lâm sàng + ảnh) | 0,720 | 0,650 [0,555–0,746] | 0,554 | **0,699** [0,652–0,751] | 0,150 |
| GAT (patient-as-node) | 0,749 | 0,683 [0,589–0,773] | 0,553 | 0,678 [0,621–0,731] | 0,148 |
| B3b (MLP + hàng xóm) | 0,742 | 0,672 [0,574–0,765] | 0,530 | 0,674 [0,615–0,728] | 0,141 |
| T2 (FT-Transformer) | 0,710 | 0,658 [0,571–0,748] | 0,514 | 0,650 [0,592–0,704] | 0,132 |
| **PG = PG-noctx (bản web)** | 0,742 | **0,710** [0,607–0,800] | 0,565 | 0,673 [0,614–0,730] | 0,137 |
| PG-shuffle-noctx | 0,742 | 0,714 [0,611–0,804] | 0,567 | 0,674 [0,615–0,731] | 0,137 |

Mốc so sánh: tỉ lệ bệnh test là 0,261 (có phim) và 0,078 (không phim). Nguồn: `PAG/results_v3/tuan9_vong2_botinh/BAO_CAO.md`.

**So sánh ghép cặp trên test vòng 2:**

| Mã | So sánh | Nhóm, chỉ số | Δ [KTC 95%] | Đọc |
|---|---|---|---|---|
| H1a | PG − C | có phim, AUC trong lô | +0,001 [−0,080; +0,064] | ngang nhau |
| H1b | PG − L0 | không phim, ROC-AUC | +0,014 [−0,022; +0,050] | ngang nhau |
| H2 | PG − PG-shuffle | có phim, AUC trong lô | −0,004 [−0,015; +0,002] | cạnh giải phẫu **không giúp** |
| H3a | PG − T2 | có phim, AUC trong lô | +0,052 [−0,004; +0,105] | PG nhỉnh hơn, chưa chắc chắn |
| H3b | PG − T2 | không phim, ROC-AUC | +0,023 [−0,014; +0,059] | PG nhỉnh hơn, chưa chắc chắn |
| — | L2 − L0 | có phim, AUC trong lô | +0,162 [+0,062; +0,252] | thêm ảnh vào lâm sàng **giúp rõ** |
| — | C − L0 | có phim, AUC trong lô | +0,168 [+0,052; +0,291] | ảnh một mình **hơn rõ** lâm sàng |

Phân tích độ nhạy (bỏ 57 lượt `bnn`=Có nhưng `ketqua`=2): thứ tự các mô hình không đổi. PG 0,717 và C 0,716 AUC trong lô.

### 6.2. Dev out-of-fold vòng 2 — không dùng tỉnh

| Mô hình | Có phim: ROC-AUC | Có phim: AUC trong lô | Không phim: ROC-AUC | Brier có phim (nền 0,185) | Brier không phim (nền 0,076) |
|---|---|---|---|---|---|
| L0 | 0,639 | 0,592 | 0,650 | 0,176 | 0,074 |
| C | 0,752 | **0,729** | — | 0,159 | — |
| L2 | 0,759 | 0,724 | 0,652 | 0,156 | 0,074 |
| X0 | 0,640 | 0,583 | **0,664** | 0,176 | 0,074 |
| X2 | 0,724 | 0,687 | **0,664** | 0,164 | 0,074 |
| GAT | 0,732 | 0,701 | 0,641 | 0,163 | 0,074 |
| B3b | 0,730 | 0,704 | 0,638 | 0,163 | 0,074 |
| T2 | 0,733 | 0,684 | 0,639 | 0,161 | 0,074 |
| **PG = PG-noctx (bản web)** | **0,760** | 0,713 | 0,630 | 0,157 | 0,074 |
| PG-shuffle-noctx | 0,760 | 0,714 | 0,631 | 0,157 | 0,074 |

Nguồn: `PAG/results_v3/tuan9_vong2_botinh/thu_tren_dev_OOF/chi_so.csv`.

Giả thuyết trên dev vòng 2 (cùng luật biên −0,02 như vòng 1):

| Mã | Δ [KTC 95%] | Đọc |
|---|---|---|
| H1a | −0,015 [−0,047; +0,018] | không đạt "không kém" |
| H1b | −0,020 [−0,039; −0,002] | PG **kém** L0 |
| H2 | −0,001 [−0,006; +0,004] | không đạt |
| H3a | +0,030 [+0,003; +0,061] | PG hơn T2 |
| H3b | −0,008 [−0,031; +0,012] | ngang nhau; cận dưới −0,031 < −0,02 nên **không còn đạt "không kém"** như vòng 1 |

### 6.3. Vòng 1 (có tỉnh) so với vòng 2 (bỏ tỉnh) trên test

| Mô hình | Có phim: AUC trong lô v1 → v2 | Không phim: ROC-AUC v1 → v2 | Thay đổi ở nhóm không phim |
|---|---|---|---|
| C | 0,709 → 0,709 | — | — |
| L0 | 0,544 → 0,541 | 0,704 → 0,660 | **−0,044** |
| L2 | 0,698 → 0,703 | 0,707 → 0,663 | **−0,044** |
| X0 | 0,596 → 0,585 | 0,714 → 0,684 | −0,030 |
| X2 | 0,649 → 0,650 | 0,732 → 0,699 | −0,033 |
| GAT | 0,687 → 0,683 | 0,710 → 0,678 | −0,032 |
| B3b | 0,695 → 0,672 | 0,707 → 0,674 | −0,034 |
| T2 | 0,649 → 0,658 | 0,686 → 0,650 | −0,036 |
| PG | 0,704 → 0,710 | 0,704 → 0,673 | −0,030 |

Nguồn: `PAG/results_v3/tuan9_vong2_botinh/vong1_vs_vong2.csv`. Bảng chỉ mô tả, không kiểm định.

### 6.4. Đọc bảng thế nào

1. **Nhóm có phim:**
   - Ảnh là nguồn tín hiệu chính. C (chỉ ảnh), L2 và PG ngang nhau ở AUC trong lô (khoảng 0,70–0,71 trên test).
   - Thêm lâm sàng hay dùng mô hình phức tạp **không vượt được C**.
   - Bỏ tỉnh gần như không ảnh hưởng nhóm này.
   - Khoảng tin cậy test rất rộng (±0,08–0,10) vì chỉ có 264 người.
2. **Nhóm không phim:**
   - Bỏ tỉnh làm **mọi** mô hình giảm 0,03–0,04 ROC-AUC trên test. Một phần điểm trước đây đến từ "nơi thu thập".
   - Không tách được bao nhiêu trong đó là đường tắt thật, bao nhiêu là khác biệt phơi nhiễm thật giữa các vùng.
   - Sau khi bỏ tỉnh, mọi mô hình chỉ đạt ROC-AUC 0,65–0,70. XGBoost (X2, X0) nhỉnh nhất. PG ngang L0 trên test, kém L0 một chút trên dev.
   - Lâm sàng chỉ mang tín hiệu yếu.
3. **Cấu trúc đồ thị:** PG ≈ PG-shuffle ở cả hai vòng: cạnh giải phẫu không giúp. Ở nhóm có phim PG hơn T2 (dev) hoặc nhỉnh hơn (test); ở nhóm không phim thì ngang.
4. **Xác suất:** mọi mô hình đều có Brier thấp hơn mức nền sau hiệu chuẩn. Xác suất của PG dùng được để hiển thị.

---

## 7. Mô hình chốt cho web: PG không dùng tỉnh

### 7.1. Vì sao chọn PG (và điều cần nói thẳng)

PG được đưa lên web vì những lý do sau:
- Đây là **mô hình đề xuất của đề tài** (học đa phương thức trên đồ thị), theo hướng thầy giao.
- **Một mô hình duy nhất** phục vụ được cả người có phim lẫn chưa có phim.
- Cho **xác suất đã hiệu chuẩn**.
- Trên test vòng 2, PG **không kém có ý nghĩa** so với mô hình tốt nhất của từng nhóm. Ở nhóm có phim, PG có AUC trong lô cao nhất (0,710), ngang C.

PG **không** được chọn vì vượt trội. Nếu chỉ tối ưu điểm số, một tổ hợp đơn giản (C cho người có phim, XGBoost cho người không phim) cho kết quả tương đương: không phim X2 0,699 so với PG 0,673, chênh lệch nằm trong khoảng tin cậy. Quyển đồ án cần nêu rõ điều này.

### 7.2. Cấu hình bản web

| Hạng mục | Giá trị |
|---|---|
| Mô hình | PG-noctx: Graph Transformer 14 nút, nút tỉnh tắt. Cùng file dự đoán đã chấm ở test vòng 2 (mã băm `a9379284e305afc0`). |
| Thành phần | 5 mô hình fold × 3 seed = 15 mạng; xác suất là trung bình 15 mạng |
| Đầu vào | Lâm sàng (bắt buộc), phim X-quang ngực thẳng (tùy chọn). **Không dùng tỉnh.** |
| Đầu ra | `xac_suat` (đã hiệu chuẩn), `nhom` (có/không phim), `nguong`, `bao_nguy_co`, `chu_y_vung` (tỉ lệ chú ý 6 vùng, chỉ tham khảo), `qa_anh` |
| Ngưỡng (quy tắc Youden, chọn trên dev) | **Có phim 0,1627 · Không phim 0,0631** |
| Hiệu năng test vòng 2 | Có phim: AUC trong lô 0,710, ROC-AUC 0,742. Không phim: ROC-AUC 0,673 |

**Quy tắc Youden** chọn ngưỡng làm **tổng độ nhạy + độ đặc hiệu lớn nhất**. Thầy đồng ý hướng "cân bằng" và chọn trên dev.

Hiệu năng ngưỡng (dev):

| Nhóm | Độ nhạy / đặc hiệu trên dev | Độ nhạy / đặc hiệu **lồng nhau** (ước lượng trung thực) | Tỉ lệ bị báo "có nguy cơ" |
|---|---|---|---|
| Có phim | 0,80 / 0,59 | 0,68 / 0,68 | 50% |
| Không phim | 0,76 / 0,44 | 0,60 / 0,52 | 58% |

**Lồng nhau** nghĩa là chọn ngưỡng trên 4 fold rồi đo trên fold còn lại. Số này thấp hơn số dev vì không được "chọn trên chính dữ liệu đo". Nguồn: `PAG/results_v3/tuan8_nguong_noctx/`. Ngưỡng được chọn chỉ trên dev, không dùng tập test.

Vì sao ngưỡng thấp (16% và 6%):
- Tỉ lệ bệnh nền chỉ 25% và 8%.
- Mô hình phân tách chưa mạnh, nên muốn bắt khoảng 3/4 số ca bệnh thì phải hạ ngưỡng.
- Hệ quả: khoảng một nửa số người bị báo "có nguy cơ".

Vì vậy web cần trình bày đây là **sàng lọc để quyết định có nên chụp hoặc đọc phim**, không phải chẩn đoán.

### 7.3. Hành vi đã kiểm chứng trên ca thử

Ca thử: người 22 tuổi, tiếp xúc bụi 1 năm, khai rất nhiều triệu chứng. Mô hình cho khoảng 4% (nguy cơ thấp). Điều này **phù hợp với dữ liệu học**:
- người sinh từ 1995 trở đi chỉ có 5/225 ca bệnh (2,2%);
- một hồi quy logistic đơn giản cũng cho ca này khoảng 1,6%.

Ca này đồng thời lộ ra 3 điểm yếu:
1. Mô hình **gần như bỏ qua triệu chứng**: bỏ hết triệu chứng mà điểm không đổi.
2. Các giá trị khám thực thể "bất thường" (ran nổ, gõ đục…) **chưa từng xuất hiện** khi học nên bị bỏ qua mà không báo.
3. Đầu vào ngoài phạm vi dữ liệu học (sinh sau 2002, thể lực loại V) không có cảnh báo.

---

## 8. Kết luận và đánh giá

### 8.1. Kết luận khoa học

1. **Đa phương thức:** khi đã kiểm soát rò rỉ theo người và nhiễu theo lô, ghép lâm sàng vào ảnh **không thêm được gì đáng kể** ở người có phim. Mức lợi "ảnh + lâm sàng" hay thấy trong báo cáo sớm phần lớn đến từ đường tắt. Ngược lại, thêm ảnh vào lâm sàng thì **tăng rõ**: test vòng 2 +0,16 AUC trong lô.
2. **Kiến trúc fusion không phải yếu tố quyết định.** LR, XGBoost, GAT, B3b và PG cho kết quả trong cùng một khoảng tin cậy. Chất lượng đặc trưng ảnh và cách chống đường tắt (chia theo người, xử lý ảnh, bỏ tỉnh) **ảnh hưởng nhiều hơn**. Riêng mức lợi của tiền xử lý V2 cần thêm kiểm chứng ghép cặp.
3. **Cấu trúc giải phẫu trong đồ thị không đóng góp** (H2 không đạt ở cả hai vòng). Tách 6 vùng có ích bên trong PG, nhưng không hơn trung bình 6 vùng + hồi quy logistic.
4. **Tỉnh là thông tin "nơi thu thập" mà mọi mô hình lâm sàng đã dựa vào.** Bỏ tỉnh làm nhóm không phim giảm 0,03–0,04 ROC-AUC ở mọi mô hình. Con số trung thực cho người không phim là ROC-AUC khoảng 0,65–0,70.
5. **PG có ưu điểm thực tế:** một mô hình cho hai nhóm người, hơn Transformer thường ở nhóm có phim, xác suất được hiệu chuẩn tốt.

### 8.2. Điểm mạnh của quy trình

- Chia theo người, ghép hồ sơ bị tách mã, kiểm tra rò rỉ mã hóa tự động.
- Đo và giảm nhiễu theo lô, che chữ trên phim, QA ảnh có cổng chất lượng; bỏ tỉnh để loại đường tắt theo nơi thu thập.
- Mọi mô hình so sánh dùng cùng fold, cùng hiệu chuẩn, cùng chỉ số; báo khoảng tin cậy và so sánh ghép cặp.
- Giả thuyết khai báo trước, test khóa, file dự đoán niêm phong bằng mã băm; báo cáo công khai cả hai vòng.
- Gói suy luận tái tạo được đúng điểm nghiên cứu (lệch ≤ 4·10⁻⁷).

### 8.3. Hạn chế (cần ghi trong quyển)

1. **Dữ liệu một quốc gia, 5 tỉnh, không có kiểm định ngoài** (chưa thử trên dữ liệu nơi khác).
2. **Test đã được chấm hai vòng.** Vòng 2 (bản web) được quyết định sau khi xem vòng 1, và file khai báo vòng 2 không được commit trước khi chấm. Số test vòng 2 vì vậy hơi kém khách quan hơn một lần chấm duy nhất.
3. **Nhãn `ketqua` chưa có codebook chính thức.** Có 57 lượt mâu thuẫn giữa tiền sử và đọc phim; đã xử lý bằng phân tích độ nhạy, kết luận không đổi.
4. **10 cấp nghề do nhóm tự định nghĩa** bằng từ khóa; một số nghề có bụi rơi vào "không xác định".
5. **Nhóm không phim yếu**: ROC-AUC test của bản web 0,673. Ngưỡng sàng lọc làm khoảng 58% số người bị báo "có nguy cơ".
6. Ngưỡng chọn từ điểm OOF của một mô hình fold, trong khi app trả trung bình 15 mạng (phân bố hẹp hơn). Ngưỡng vì vậy chỉ gần đúng.
7. Triệu chứng và khám thực thể gần như không ảnh hưởng điểm. Các giá trị chưa gặp khi học bị bỏ qua mà không cảnh báo.

### 8.4. Việc còn mở (không phải phát triển mô hình)

- [ ] Báo thầy kết quả vòng 2 và xác nhận "cân bằng" nghĩa là Youden (hay độ nhạy = độ đặc hiệu: ngưỡng 0,215 / 0,080).
- [ ] Web: thêm cảnh báo khi đầu vào ngoài phạm vi dữ liệu học, hoặc khi chọn giá trị mô hình chưa từng gặp.

---

## 9. Gợi ý dàn ý cho quyển đồ án

| Mục trong quyển | Lấy nội dung từ |
|---|---|
| **Công nghệ sử dụng khi phát triển mô hình AI** | Mục 3. Mỗi công nghệ một đoạn: là gì → cơ chế → dùng ở bước nào → vì sao chọn. |
| **Dữ liệu và tiền xử lý** | Mục 2, 5.2, 5.3, 5.4, kèm bảng QA và bảng nhiễu lô P0.1. |
| **Phương pháp đề xuất (PG)** | Mục 5.5. Nên vẽ hình 14 nút và 5 loại cạnh. |
| **Quy trình huấn luyện** | Mục 4 (nguyên tắc), 5.6 (huấn luyện). |
| **Đánh giá và lựa chọn mô hình** | Mục 5.7, 5.8, 5.10, 6 (bảng chính là 6.1; bảng 6.3 cho thấy ảnh hưởng của tỉnh), 7.1. |
| **Triển khai** | Mục 5.9, 7.2. |
| **Kết luận, hạn chế, hướng phát triển** | Mục 8. Hướng phát triển: kiểm định ngoài; thêm ca có phim, nhất là ca bệnh; chuẩn hóa codebook nhãn; cảnh báo ngoài phạm vi; thử tinh chỉnh encoder ảnh khi có thêm dữ liệu. |
| **Bài học về phương pháp** (tùy chọn, rất đáng viết) | Mục 5.1 và 6.3. Các kết quả "đẹp" ban đầu (AUC 0,95) sụp xuống khi sửa nhãn và rò rỉ; bỏ tỉnh tiếp tục lấy đi 0,03–0,04 AUC. Đây là minh chứng cho tầm quan trọng của đánh giá trung thực. |

---

## 10. Phụ lục: vị trí file

| Nội dung | Đường dẫn |
|---|---|
| Thuật ngữ đầy đủ | [doc/chu_thich.md](chu_thich.md) |
| Mã xử lý ảnh, dựng đồ thị, huấn luyện | `PAG/scripts_v3/` (`v3_image.py`, `v3_build_graphs.py`, `v3_run_pg.py`, `v3_baselines.py`, `v3_ftt.py`, `v3_test_mot_lan.py`, `v3_test_vong2.py`, `v3_chon_nguong.py`), kiến trúc trong `PAG/scripts_v2/pag_lib.py` |
| Báo cáo từng bước | `PAG/results_v3/tuan1_phase0/` (P0.1, P0.2, P0.5, việc 1, việc 2, baseline bỏ tỉnh `viec2_baseline_fold_moi_nghe10_botinh/`), `tuan2_do_thi_PG/`, `tuan3_PG_nghe10/`, `tuan4_so_sanh_chinh_nghe10/`, `tuan6_test_mot_lan/` (test vòng 1), `tuan7_xuat_web/`, `tuan8_xuat_web_noctx/`, `tuan8_nguong_noctx/`, `tuan9_vong2_botinh/` (test vòng 2) |
| Gói suy luận cho web | `PAG/xuat_app_pg/` (`du_doan_pg.py`, `mo_hinh_pg.py`, `xu_ly_anh.py`, `MO_TA_API.md`) |
| Bàn giao huấn luyện lại PG-noctx trên máy GPU | `PAG/HANDOFF_pg_khong_tinh.md` |
| Trọng số mô hình web | Không nằm trong repo này; bản đang chạy ở [silicosis-backend](https://github.com/Hnim2910/silicosis-backend), thư mục `predict/ml/pg/mo_hinh_PG_noctx_web/` |
| Dữ liệu gốc và bộ nhớ đệm huấn luyện (**riêng tư, không có trên git**) | `data/`, `cache_pg/`, `PAG/cache_v2/`, `PAG/cache_v3/` |
