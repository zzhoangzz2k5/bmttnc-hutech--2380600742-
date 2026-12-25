# Tìm hiểu kỹ thuật giấu tin (Steganography) trong Văn bản, Âm thanh và Video

## 1. Tổng quan về Steganography

**Steganography (kỹ thuật giấu tin)** là phương pháp ẩn thông tin mật bên trong một phương tiện mang tin hợp lệ (hình ảnh, văn bản, âm thanh, video, ...) sao cho người ngoài khó nhận biết rằng dữ liệu bí mật đang tồn tại.

### Các thành phần cơ bản
- **Cover medium (Phương tiện mang tin gốc):** Tệp tin hoặc dữ liệu bình thường dùng để che giấu thông tin (ảnh PNG, file WAV, video MP4, tài liệu văn bản, ...).
- **Secret message (Thông điệp bí mật):** Dữ liệu cần bảo vệ (văn bản, khóa, tập tin nhị phân, ...).
- **Stego-key (Khóa giấu tin - tùy chọn):** Khóa bí mật quy định vị trí/thứ tự nhúng bit, giúp tăng cường bảo mật ngay cả khi đối phương biết phương pháp giấu tin.
- **Stego medium (Phương tiện đã giấu tin):** Đầu ra sau khi nhúng thông điệp bí mật vào cover medium, trông tương tự bản gốc về mặt cảm quan.

### Phân biệt Steganography và Cryptography

| Tiêu chí | Steganography (Giấu tin) | Cryptography (Mã hóa) |
| :--- | :--- | :--- |
| **Mục tiêu chính** | Che giấu *sự tồn tại* của thông điệp | Che giấu *nội dung* của thông điệp |
| **Biểu hiện bề ngoài** | Dữ liệu trông hoàn toàn bình thường | Dữ liệu rõ ràng là bản mã khó đọc |
| **Kết hợp thực tế** | Có thể mã hóa thông điệp trước rồi mới giấu để tăng độ an toàn | Có thể dùng độc lập hoặc kết hợp với steganography |

---

## 2. Giấu tin trong Văn bản (Text Steganography)

Văn bản có ít dư thừa dữ liệu (redundancy) hơn hình ảnh hay âm thanh, nên kỹ thuật giấu tin trong văn bản thường tinh tế và nhạy cảm hơn trước các thao tác chỉnh sửa.

### 2.1. Kỹ thuật khoảng trắng và ký tự vô hình (Whitespace / Zero-Width Characters)
- **Khoảng trắng cuối dòng (Trailing spaces) / Tab:** Thêm 1 dấu cách cho bit `0`, 2 dấu cách (hoặc tab) cho bit `1` vào cuối mỗi dòng.
- **Khoảng trắng giữa từ / câu:** Biến đổi số lượng khoảng trắng giữa các từ hoặc sau dấu chấm câu.
- **Ký tự Unicode vô hình (Zero-Width Characters):** Chèn các ký tự không hiển thị vào giữa văn bản bình thường:
  - `U+200B` (Zero-Width Space)
  - `U+200C` (Zero-Width Non-Joiner)
  - `U+200D` (Zero-Width Joiner)
  - `U+FEFF` (Zero-Width No-Break Space / BOM)

### 2.2. Kỹ thuật dựa trên định dạng (Format-based)
- **Line-shift coding:** Dịch chuyển nhẹ vị trí dòng văn bản lên hoặc xuống theo đơn vị pixel/point để biểu diễn bit.
- **Word-shift coding:** Thay đổi rất nhỏ khoảng cách ngang giữa các từ trên cùng một dòng.
- **Thay đổi thuộc tính hiển thị:** Tinh chỉnh nhẹ màu chữ (ví dụ đen `#000000` sang `#010101`), kích thước font hoặc font chữ tương đương trong tài liệu Word (`.docx`), PDF, HTML.
- **Metadata / cấu trúc tệp:** Chèn thông tin ẩn vào thuộc tính tài liệu (author, comments, custom XML, chú thích HTML `<!-- ... -->`).

### 2.3. Kỹ thuật ngôn ngữ (Linguistic Steganography)
- **Thay thế từ đồng nghĩa (Synonym substitution):** Chọn từ đồng nghĩa theo bảng quy ước (ví dụ *"bắt đầu"* = `0`, *"khởi đầu"* = `1`) mà vẫn giữ nguyên nghĩa câu.
- **Biến đổi cấu trúc cú pháp:** Chuyển đổi giữa câu chủ động – bị động, thứ tự vế câu hoặc cách viết tắt tương đương.
- **Sinh văn bản theo ngữ cảnh:** Dùng mô hình ngôn ngữ/ngữ pháp sinh câu hợp lý theo chuỗi bit đầu vào.

### 2.4. Ưu, nhược điểm và rủi ro mất dữ liệu
- **Ưu điểm:** Dễ truyền qua email, chat, tài liệu văn phòng; kích thước tệp nhỏ.
- **Nhược điểm / Rủi ro:**
  - Dung lượng giấu thấp.
  - Dễ mất dữ liệu khi sao chép sang trình soạn thảo **plain text**, khi hệ thống tự động trim khoảng trắng thừa, lọc ký tự Zero-Width hoặc format lại văn bản.
  - Các kỹ thuật format-based dễ bị phá vỡ khi in/scan hoặc chuyển đổi định dạng tệp.

---

## 3. Giấu tin trong Âm thanh (Audio Steganography)

Tận dụng hạn chế của hệ thống thính giác con người (**Human Auditory System – HAS**), vốn khó nhận biết các thay đổi rất nhỏ về biên độ, pha hoặc tiếng vang yếu.

### 3.1. LSB Coding (Least Significant Bit)
- Thay thế bit ít quan trọng nhất (LSB) của từng mẫu âm thanh (ví dụ mẫu **PCM 16-bit** trong tệp WAV không nén) bằng bit của thông điệp bí mật.
- **Ưu điểm:** Cài đặt đơn giản, dung lượng giấu lớn.
- **Nhược điểm:** Độ bền thấp; rất dễ bị phá hỏng khi nén mất dữ liệu hoặc thêm nhiễu.

### 3.2. Phase Coding (Mã hóa pha)
- Dựa trên đặc điểm tai người ít nhạy với độ lệch pha tuyệt đối hơn là biên độ.
- Chia tín hiệu âm thanh thành các phân đoạn, thay đổi pha của thành phần tần số đầu tiên để biểu diễn dữ liệu ẩn, và điều chỉnh pha các đoạn sau để duy trì sự liên tục.
- **Ưu điểm:** Chất lượng âm thanh gần như không bị méo, khó phát hiện bằng tai thường.
- **Nhược điểm:** Tốc độ nhúng/dung lượng dữ liệu thấp hơn LSB.

### 3.3. Echo Hiding (Giấu tiếng vang)
- Chèn một tiếng vang (echo) biên độ rất nhỏ vào tín hiệu gốc với hai độ trễ khác nhau để biểu diễn nhị phân:
  - Độ trễ $d_0$ tương ứng bit `0`.
  - Độ trễ $d_1$ tương ứng bit `1`.
- Nếu độ trễ đủ ngắn (vài phần nghìn giây), tai người hòa quyện echo với âm gốc như độ vang tự nhiên.
- **Ưu điểm:** Chống chịu nhiễu và một số phép biến đổi tốt hơn LSB.

### 3.4. Spread Spectrum (Trải phổ)
- Trải thông điệp bí mật lên toàn bộ dải tần số của tín hiệu âm thanh gốc bằng mã giả ngẫu nhiên (tương tự kỹ thuật vô tuyến).
- **Ưu điểm:** Chống nhiễu, chống cắt lọc tần số và rất khó phát hiện nếu không có khóa/mã trải phổ.
- **Nhược điểm:** Có thể làm tăng nhẹ nền nhiễu nếu nhúng quá nhiều dữ liệu; thuật toán phức tạp hơn.

### 3.5. Parity Coding (Mã hóa chẵn lẻ)
- Chia các mẫu âm thanh thành nhiều vùng (region). Nếu bit chẵn lẻ của tổng các mẫu trong vùng không khớp với bit mật cần giấu, chương trình đảo LSB của một mẫu trong vùng đó.
- **Ưu điểm:** Cho phép người giấu chủ động chọn mẫu ít gây biến dạng nhất để sửa.

### 3.6. Ảnh hưởng của nén mất dữ liệu
- Các định dạng **không nén / nén không mất dữ liệu** (`WAV`, `FLAC`) bảo toàn nguyên vẹn dữ liệu mẫu nên phù hợp với LSB và Parity Coding.
- Các định dạng **nén mất dữ liệu** (`MP3`, `AAC`, `OGG`) loại bỏ các thành phần âm thanh mà tai người khó nghe thấy (psychoacoustic model), dẫn đến xóa sạch dữ liệu LSB. Vì vậy với âm thanh nén cần dùng các kỹ thuật miền tần số/bền vững như Echo Hiding, Spread Spectrum hoặc nhúng vào khung dữ liệu nén.

---

## 4. Giấu tin trong Video (Video Steganography)

Video có thể xem như sự kết hợp của một chuỗi khung hình (frames) và luồng âm thanh (audio track), cung cấp dung lượng giấu lớn nhất và độ khó phát hiện cao.

### 4.1. Miền không gian (Spatial / LSB trên từng Frame)
- Tách video thành các khung hình (đặc biệt là **I-frame**, **P-frame**) và áp dụng kỹ thuật **LSB** tương tự ảnh tĩnh lên từng pixel.
- **Ưu điểm:** Triển khai nhanh, dung lượng rất lớn.
- **Nhược điểm:** Dễ mất tin nếu video bị nén lại (re-encoding) bằng codec mất dữ liệu.

### 4.2. Miền biến đổi (Transform Domain: DCT / DWT)
- Thay vì sửa trực tiếp giá trị pixel, dữ liệu được nhúng vào các hệ số sau phép biến đổi **DCT (Discrete Cosine Transform)** hoặc **DWT (Discrete Wavelet Transform)** trong quá trình nén video.
- **Ưu điểm:** Độ bền cao hơn trước nén và nhiễu nhẹ, ít gây biến dạng thị giác.
- **Nhược điểm:** Độ phức tạp tính toán cao hơn, dung lượng giấu thấp hơn LSB.

### 4.3. Giấu tin trong vector chuyển động (Motion Vector Steganography)
- Trong các chuẩn nén video như **H.264/AVC**, **HEVC/H.265**, **MPEG**, chuyển động giữa các khung hình liên tiếp được mô tả bằng các **vector chuyển động (motion vectors)**.
- Kỹ thuật này điều chỉnh nhẹ giá trị vector chuyển động (chẵn/lẻ hoặc sai lệch 1 pixel) để mang bit dữ liệu ẩn.
- **Ưu điểm:** Tác động rất nhỏ đến chất lượng hình ảnh, bền vững trong luồng video nén.

### 4.4. Kỹ thuật đa phương tiện (Kết hợp hình ảnh + âm thanh)
- Chia nhỏ thông điệp bí mật và phân tán đồng thời vào cả **luồng hình ảnh (video stream)** và **luồng âm thanh (audio stream)** theo khóa điều phối.
- **Ưu điểm:** Tăng dung lượng và gây khó khăn hơn cho việc phân tích phát hiện vì đối phương phải kiểm tra đồng bộ cả hai kênh.

---

## 5. Bảng so sánh tổng hợp

| Phương tiện | Dung lượng giấu | Độ khó phát hiện | Độ bền trước nén / chỉnh sửa | Độ phức tạp triển khai |
| :--- | :--- | :--- | :--- | :--- |
| **Văn bản (Text)** | Thấp | Trung bình – Cao (tùy kỹ thuật ngôn ngữ) | Thấp (dễ mất khi trim/plain text) | Thấp – Cao (ngôn ngữ học khó) |
| **Hình ảnh (Image)** | Trung bình – Cao | Trung bình (LSB dễ bị phân tích thống kê) | Thấp (LSB với JPEG); Cao (DCT/DWT với ảnh nén) | Thấp – Trung bình |
| **Âm thanh (Audio)** | Trung bình | Cao (tận dụng HAS) | Thấp (LSB với MP3); Trung bình – Cao (Echo, Spread Spectrum) | Trung bình – Cao |
| **Video (Video)** | Rất cao | Cao (khối lượng dữ liệu lớn) | Trung bình (LSB); Cao (DCT/DWT, Motion Vector) | Cao |

---

## 6. Phát hiện (Steganalysis) và Ứng dụng thực tế

### 6.1. Steganalysis (Phát hiện dữ liệu ẩn)
- **Phân tích thống kê:** Kiểm tra sự bất thường trong phân phối bit LSB (ví dụ kiểm định **Chi-square**), biểu đồ tần suất màu/mẫu âm (**histogram**), hoặc phân tích **RS analysis**.
- **So sánh tệp / kiểm tra cấu trúc:** So sánh kích thước tệp, metadata bất thường, ký tự Unicode ẩn (`U+200B`, `U+200C`, ...), hoặc sự thay đổi đột ngột trong chuỗi vector chuyển động của video.
- **Học máy / Học sâu:** Huấn luyện mô hình nhận diện đặc trưng nhiễu do quá trình nhúng tin để lại trên ảnh, âm thanh và video.

### 6.2. Ứng dụng thực tế
- **Thủy vân số (Digital Watermarking):** Nhúng thông tin bản quyền, mã định danh chủ sở hữu vào ảnh, nhạc, phim để chống sao chép trái phép và truy vết nguồn rò rỉ.
- **Bảo vệ quyền riêng tư và liên lạc nhạy cảm:** Kết hợp mã hóa với giấu tin để trao đổi dữ liệu an toàn trong môi trường giám sát chặt chẽ.
- **Xác thực tính toàn vẹn (Tamper Detection):** Dùng thủy vân mỏng (fragile watermark) — nếu tệp bị chỉnh sửa dù rất nhỏ, thông tin ẩn sẽ hỏng và cảnh báo người nhận.
- **Lưu trữ thông tin bổ trợ:** Gắn thông tin y tế (mã bệnh nhân) vào ảnh chụp y khoa hoặc metadata ẩn phục vụ quản lý tài sản số.
