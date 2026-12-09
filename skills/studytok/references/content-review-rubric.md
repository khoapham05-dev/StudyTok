# Content Review Rubric — StudyTok Batch Script Gate (v2)

Tài liệu chấm điểm bắt buộc cho **Bước 3.5 (Independent Content Review Gate)** trên `scripts_batch.md` trước khi trình user duyệt ở Checkpoint 2.

Người review chạy với **context độc lập** (chỉ đọc `extracted/text.md`, ảnh slide liên quan, `configs/pronunciation.json`, và `scripts_batch.md`) để phát hiện điểm khô khan, lệch nguồn, nhồi chữ lên Card, hoặc khó đọc TTS mà tác giả dễ bỏ sót.

---

## 1. Bảng 7 tiêu chí chấm từng topic (Pass = 0 lỗi Blocker)

| # | Tiêu chí | Đạt (PASS) | Không đạt (BLOCKER — bắt buộc sửa) |
|---|---|---|---|
| **1** | **Đúng nguồn thông minh (Grounding)** | Mọi *cơ chế, công thức, điều kiện, trade-off* đều đối chiếu đúng với `extracted/text.md` hoặc ảnh slide gốc. **Cho phép & khuyến khích** thêm ví dụ đời thường, *functional analogy* và tên hệ thống production chuẩn ngành (*Kafka, Redis, etcd, Shopee Flash Sale...*) làm ngữ cảnh minh họa miễn không bóp méo cơ chế gốc. | Tự bịa *cơ chế/công thức/điều kiện* trái slide gốc, đảo ngược nguyên nhân–kết quả (vd: nói 2PC ưu tiên Availability), hoặc dùng ví dụ/ẩn dụ sai bản chất kỹ thuật. |
| **2** | **1 Video = 1 Ý cốt lõi & Chống Ngộ Độc Thuật Ngữ** | Tập trung đúng 1 cơ chế/vấn đề, đi theo mạch *Concrete → Fading → Abstract* và **Concept-before-Term** (mô tả hành vi/ẩn dụ đời thường trước rồi mới gắn tên kỹ thuật). Giọng nói tự nhiên như anh khóa trên chỉ bài; **mỗi câu tối đa 1–2 thuật ngữ chuyên ngành**; từ phụ không bắt buộc (`Control Plane`, `degraded mode`, `last-known-good`...) được nói bằng tiếng Việt bình dân. | Nhồi 2–3 cơ chế rời rạc vào 1 clip; mở đầu bằng định nghĩa hàn lâm; **hoặc gây ngộ độc thuật ngữ (Jargon Overload)**: thả `>= 3` thuật ngữ kỹ thuật liên tiếp trong 1 câu thoại, lạm dụng buzzword tiếng Anh không giải thích, hoặc ném thuật ngữ trước khi giải thích công dụng đời thường. |
| **3** | **Hook 3 giây đủ "ngứa" & Không sáo** | Mở thẳng bằng tình huống lỗi cụ thể, sự cố production hoặc bẫy thi (*"Đơn #42 trừ tiền nhưng..."*, *"80% mất điểm vì..."*). `HookCard.call_to_action` là *advance framing* ngắn hoặc `null`. | Mở bài kiểu *"Hôm nay chúng ta tìm hiểu về..."*, định nghĩa khô khan, hoặc nhồi câu marketing vào `call_to_action` (*"Hiểu trọn trong 60 giây"*). |
| **4** | **Đọc ra tiếng mượt (Write for the Ear / TTS-ready)** | Mỗi câu gọn 12–22 từ (`<= 180` ký tự, 1 ý / 1 câu); viết cho **tai nghe** (tên hàm dài nhiều gạch dưới như `add_watch_prefix_callback` hay flag YAML để trên Card/Code, lời đọc diễn đạt bằng hành vi dễ nghe); không dùng ký hiệu `->`, `/`, bảng trong lời thoại; từ viết tắt ngoài `pronunciation.json` có ghi chú `spoken_text`; có `pause_after_ms` hợp lý. | Câu dài `> 180` ký tự, dồn nhiều mệnh đề khó ngắt hơi, **đọc thô nguyên tên hàm/flag dài ngoằng vào tai**, chứa ký hiệu đọc bị vấp, hoặc viết tắt lạ không có `spoken_text`. |
| **5** | **Visual-First, Tải nhận thức & Signaling** | Chọn đúng template theo bản chất tư duy (`FlowDiagram`, `TradeOffSplit`, `ConceptCard`, `ExamTrapCard`); `FlowDiagram` ưu tiên `<= 4` nodes & `<= 4` steps (nhiều hơn tách 2 scene), giữ `node_states` tích lũy; có ghi chú `focus_target` đồng bộ từng câu thoại với phần tử trên Card. | Chỉ đọc chữ thuần dù bản chất là giao thức/so sánh; nhồi `FlowDiagram` quá tải (> 4 steps phức tạp trong 1 scene) hoặc không đồng bộ `focus_target` / `highlight_step`. |
| **6** | **Đủ 4 nhịp & Active Recall (Pause-and-Predict)** | Đủ `Hook → Core → Trade-off/Gotcha → Takeaway` (hoặc cấu trúc riêng của Tập 0 / `ExamTrapCard`); clip cơ chế / `ExamTrapCard` có 1 câu hỏi dự đoán 2 lựa chọn kèm `pause_after_ms: 1500–2000` và **trả lời ngay ở câu kế tiếp**; `core_rule` cuối sắc nét. | Thiếu nhịp `Trade-off/Gotcha`, câu chốt chung chung, hoặc đặt câu hỏi mở ở cuối clip mà không có đáp án. |
| **7** | **Ngữ cảnh thực tế, Độ "đời" & Chống Redundancy** | Dùng vai trò thật (*Order Service*, *Payment DB*, *Leader*...) và **neo ít nhất 1 hệ thống production thật**; chữ trên Card là cụm từ khóa ngắn (`summary <= 65` chars, `bullets`/`points` `<= 40` chars) bổ trợ cho audio; mọi thuật ngữ chuyên ngành lạ đều được giải thích ngắn gọn hoặc đã giới thiệu ở Tập 0. | Clip chỉ đọc cơ chế khô khốc (`P0 gửi P1`) không có ngữ cảnh áp dụng thực tế; **hoặc** viết câu dài lặp nguyên văn lời thoại lên Card (vi phạm *Mayer Redundancy*); **hoặc** dùng thuật ngữ lạ chưa được giải thích / chưa giới thiệu ở Tập 0. |

---

## 2. Kiểm tra mức toàn Batch (Cross-Topic Check)
- **Bắt buộc có Tập 0 (`00-intro`) cho chương `>= 3` topics:** Nếu bài giảng/batch có `>= 3` Atomic Topics mà thiếu Tập 0 (`<ch>-00-intro` gồm *Why + Jargon Buster + Chapter Map*), đánh **Blocker** (trừ khi user chủ động yêu cầu bỏ ở Checkpoint 1).
- **Không trùng lặp:** Hai topic khác nhau trong cùng batch không giải thích lặp lại cùng 1 cơ chế quá 30%.
- **Thứ tự mạch lạc:** Tập 0 đứng đầu → topic nền tảng → topic nâng cao → Tập chốt `exam_trap` (nếu có); `next_topic_hint` nối mượt sang tập kế tiếp.
- **Thời lượng cân đối:** Ước lượng tổng số từ mỗi topic nằm trong vùng chuẩn **105–185 từ** (~45–75 giây ở tốc độ đọc 1.0–1.05x; không vượt quá 90s).

---

## 3. Định dạng báo cáo Review (trả về cho Agent chính)

```markdown
## Content Review Report — <lecture_slug>
- Trạng thái: APPROVED | NEEDS_REVISION (số Blocker: N)

| Topic ID | Tiêu chí lỗi | Mức | Vấn đề cụ thể | Đề xuất sửa ngắn |
|---|---|---|---|---|
| ch05-01-2pc | #7 Độ "đời" & Redundancy | Blocker | Dùng P0/P1 vô hồn và copy nguyên câu thoại vào `ConceptCard.bullets` | Đổi thành Order DB / Payment DB (Shopee Flash Sale) và rút bullet còn <= 40 chars |
| (batch) | Cross-Topic | Blocker | Chương có 4 topics nhưng thiếu Tập 0 (`00-intro`) | Bổ sung Tập 0 (Why + Jargon Buster + Chapter Map) |
```

**Quy tắc Steer Loop:**
- Nếu có bất kỳ **Blocker** nào → Agent chính sửa trực tiếp `scripts_batch.md` rồi review lại (tối đa **2 vòng**).
- Chỉ trình `scripts_batch.md` cho user ở **Checkpoint 2** khi trạng thái là `APPROVED` (kèm dòng tóm tắt 1–2 câu những điểm review vừa gọt).

---

## 4. Final Video Watch & Audio QA Checklist (Bước 4.5 — trước khi Publish)

Chạy ngay sau khi render `topics/<topic_slug>/video.mp4`. Agent (hoặc subagent `reviewer`) mở trực tiếp file `video.mp4` xem và nghe từ đầu tới cuối theo 4 tiêu chí:

| # | Tiêu chí kiểm tra Video/Audio | Đạt (PASS) | Lỗi Blocker (bắt buộc Steer Loop) |
|---|---|---|---|
| **A1** | **Cắt câu & Sạch tiếng** | Mọi câu đọc trọn vẹn, không mất đầu/đuôi chữ, không dính số thứ tự (`"1, 2, 3"`), không có khoảng lặng chết `> 2.5s`. | Câu bị cắt ngang chữ do split PCM lệch, TTS đọc luôn số thứ tự, hoặc bị mất tiếng 1 cue. |
| **A2** | **Phát âm thuật ngữ Việt–Anh** | Tiếng Việt tự nhiên, từ tiếng Anh & viết tắt (`2PC`, `WAL`, `CAP`, `etcd`, `Raft`...) đọc đúng và dễ hiểu. | Đọc sai/ngọng làm đổi nghĩa thuật ngữ kỹ thuật hoặc đọc ký hiệu thô (`->`, `/`). |
| **A3** | **Đồng bộ Tiếng ↔ Hình (Sync)** | `SubtitleBar`, bước `FlowDiagram` (`highlight_step`) và highlight trên Card (`focus_target`) chuyển đúng lúc giọng đọc tới ý đó. | Tiếng đọc sang ý/cảnh sau nhưng phụ đề hoặc sơ đồ vẫn đứng ở cảnh cũ rõ rệt (`> 1s`). |
| **A4** | **Nhịp chuyển cảnh & Active Recall** | Chuyển scene mượt không chồng tiếng; `ExamTrapCard` dừng đủ 1.5–2s ở pha `myth` (không spoil đáp án) rồi mở `truth` đúng lúc. | Chồng giọng giữa 2 scene liên tiếp, hoặc đáp án bị lộ sớm trước khi hết nhịp suy nghĩ. |

**Định dạng log ngắn sau khi xem `video.mp4`:**
- `VIDEO QA [PASS]` — ghi 1 dòng xác nhận thời lượng, chất lượng giọng & độ khớp tiếng–hình.
- `VIDEO QA [FIX]` — liệt kê timestamp (vd `0:14`, `0:38`) + lỗi cụ thể + hành động sửa (`spoken_text`, `pronunciation.json`, `storyboard.json`, hoặc `tts --force`), chạy lại tối đa 2 vòng trước khi `publish`.
