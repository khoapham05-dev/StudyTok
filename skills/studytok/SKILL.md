---
name: studytok
description: Biến tài liệu môn học (PDF, slide, Markdown) thành chuỗi video kỹ thuật 9:16 (35-90s) bằng pipeline StudyTok. Dùng khi người dùng muốn bóc tách bài giảng thành atomic topics, viết kịch bản 4 nhịp, sinh storyboard.json, chạy QA kiểm tra khung hình, render MP4 hoặc publish lên Telegram Channel.
---

# StudyTok — Agent Brain Workflow

Vận hành StudyTok theo mô hình **Hybrid Brain + Muscle**: bạn (Coding Agent) đọc hiểu tài liệu gốc, thiết kế nội dung và kiểm duyệt hình ảnh QA; Python Engine (`studytok` CLI) và Remotion 4 xử lý TTS, timing, render MP4 và publish Telegram.

## Tài liệu tham chiếu (đọc đúng lúc)
- **Khi viết kịch bản (Bước 3):** đọc [references/script-style-guide.md](references/script-style-guide.md) để áp dụng khung *Concrete-before-Abstract*, *Real-World Anchor*, *Pause-and-Predict*, chống *Mayer Redundancy*, `focus_target`, `pause_after_ms`, `spoken_text`, và ánh xạ sang 6 scene templates.
- **Khi kiểm duyệt chất lượng batch kịch bản (Bước 3.5):** đọc [references/content-review-rubric.md](references/content-review-rubric.md) để chấm 7 tiêu chí (grounding, độ dễ hiểu, hook, TTS-ready, visual-first, active recall, độ "đời" & chống redundancy) trước khi trình user.
- **Khi sinh hoặc sửa `storyboard.json` (Bước 4):** đọc [references/storyboard-schema.md](references/storyboard-schema.md) để tuân thủ chính xác 100% schema 6 templates (bao gồm `ExamTrapCard`), giới hạn `max_length`, enum, lưới `FlowDiagram`, `highlight_step` và `focus_target`.

## Chế độ vận hành
- **Mặc định (có checkpoint):** Dừng chờ user duyệt ở **Checkpoint 1** (danh sách Atomic Topics) và **Checkpoint 2** (batch kịch bản + chọn TTS provider).
- **Chế độ `--auto`:** Khi user truyền cờ `--auto` (hoặc yêu cầu chạy tự động không hỏi), bỏ qua dừng chờ ở Checkpoint 1 & 2, vẫn ghi đầy đủ `topics.json` và `scripts_batch.md` rồi chạy thẳng tới Bước 4 (vẫn giữ vòng lặp QA kiểm tra ảnh).

## Quy ước thư mục đầu ra
```text
outputs/<course_slug>/<lecture_slug>/
├── extracted/           # text.md, slides_meta.json, pages/page_XXX.png
├── topics.json          # Kết quả Checkpoint 1
├── scripts_batch.md     # Kết quả Checkpoint 2
└── topics/<topic_slug>/
    ├── storyboard.json
    ├── timeline.json
    ├── audio/
    ├── qa/              # PNG stills để Agent mở xem trực tiếp
    └── video.mp4
```

---

## Quy trình 4 bước

### Bước 1 — Extract & Đọc sâu tài liệu
1. Chạy lệnh extract từ root repo:
   ```powershell
   .\.venv\Scripts\studytok.exe extract <source_path> --out outputs/<course_slug>/<lecture_slug>/extracted
   ```
   *(Thêm `--render-slides` nếu muốn xuất toàn bộ trang slide sang PNG, hoặc `--pages 1-30` để giới hạn phạm vi.)*
2. Đọc `extracted/text.md` và `extracted/slides_meta.json`.
3. **Bắt buộc mở xem trực tiếp các ảnh `extracted/pages/*.png`** của những trang slide có sơ đồ, biểu đồ, kiến trúc hoặc luồng giao thức để hiểu đúng bản chất kỹ thuật (quan hệ node, chiều mũi tên, trạng thái lỗi).
4. **Quy tắc đồ họa:** Không cắt ghép ảnh từ slide đưa vào video; mọi sơ đồ sẽ được tái thiết kế sạch bằng template `FlowDiagram` ở Bước 4.

**Tiêu chí xong Bước 1:** Đã đọc hết `text.md` và xem toàn bộ ảnh PNG slide chứa sơ đồ trong phạm vi bài giảng.

---

### Bước 2 — Checkpoint 1: Chapter Arc & Atomic Topics
1. Bóc tách bài giảng thành các **Atomic Topics** — mỗi topic giải quyết trọn vẹn **1 cơ chế / 1 vấn đề / 1 trade-off** trong **45–75 giây** (tối đa 90s; tránh gộp cả chương dài vào 1 clip).
2. Thiết kế **Chapter Arc** theo số lượng topic và tính chất chương:
   - **Tập 0 bắt buộc (`<ch>-00-intro`, 40–55s, `archetype: "intro"`):** Khi bài giảng có **`>= 3` Atomic Topics**, **bắt buộc đề xuất Tập 0** đóng vai trò *Advance Organizer + Pre-training* gồm 3 phần:
     1. **Why:** 1 sự cố đời thực bao trùm cả chương.
     2. **Jargon Buster:** giải mã 3–4 thuật ngữ sống còn bằng ngôn ngữ đời thường.
     3. **Chapter Map:** bản đồ liên kết các tập tiếp theo.
   - **Các tập cơ chế lõi (`archetype: "core"`):** Mỗi tập giải đúng 1 cơ chế/giao thức/so sánh trọng tâm.
   - **Tập chốt tùy chọn (`<ch>-99-exam-trap`, 45–65s, `archetype: "exam_trap"`):** Với chương nhiều thuật toán/so sánh hoặc dễ nhầm khi thi/phỏng vấn, đề xuất thêm tập chốt dùng `ExamTrapCard` + `TradeOffSplit` để bóc 1–2 ngộ nhận kinh điển.
3. **Gắn nhãn đối tượng học (`audience`):** Đặt `"audience": "review" | "new"` ở cấp gốc `topics.json` (mặc định **`"review"`** cho ôn thi để tránh giải thích thừa định nghĩa cơ bản; chuyển sang `"new"` khi người học tiếp cận lần đầu).
4. Ghi danh sách ra `outputs/<course_slug>/<lecture_slug>/topics.json`:
   ```json
   {
     "course": "Distributed Systems",
     "module": "Transactions",
     "source": "slides/lecture05_2pc.pdf",
     "audience": "review",
     "topics": [
       {
         "topic_id": "ch05-00-intro",
         "archetype": "intro",
         "title": "Toàn cảnh Distributed Transactions trong 50 giây",
         "target_duration_sec": 50,
         "key_angle": "Why (đơn trừ tiền nhưng mất hàng) + Jargon Buster (Atomicity, Coordinator, WAL) + Chapter Map",
         "recommended_templates": ["HookCard", "ConceptCard", "FlowDiagram"],
         "source_pages": [1, 2, 3]
       },
       {
         "topic_id": "ch05-01-2pc-blocking",
         "archetype": "core",
         "title": "Two-Phase Commit & Điểm nghẽn Blocking",
         "target_duration_sec": 60,
         "key_angle": "Coordinator sập sau Phase 1 khiến Order DB & Payment DB treo lock",
         "recommended_templates": ["HookCard", "FlowDiagram", "ConceptCard", "TradeOffSplit", "TakeawayCard"],
         "source_pages": [4, 5, 6, 8]
       },
       {
         "topic_id": "ch05-99-exam-trap",
         "archetype": "exam_trap",
         "title": "Bẫy thi kinh điển: 2PC có chống được mạng chia cắt?",
         "target_duration_sec": 55,
         "key_angle": "Bóc ngộ nhận 2PC ưu tiên Availability + so sánh nhanh 2PC vs Saga",
         "recommended_templates": ["HookCard", "ExamTrapCard", "TradeOffSplit", "TakeawayCard"],
         "source_pages": [8, 12]
       }
     ]
   }
   ```
   - `topic_id` khớp regex `^[a-z0-9][a-z0-9-_]*$` (tối đa 64 ký tự).
5. Trình bày bảng tóm tắt các topic (STT, `topic_id`, `archetype`, tiêu đề, góc tiếp cận, thời lượng dự kiến) kèm nhãn `audience` cho user.
6. **Dừng chờ user duyệt** (thêm / bớt / gộp / tách topic, xác nhận `audience` và Tập chốt nếu có) trước khi sang Bước 3. Nếu user truyền `--auto`, ghi `topics.json` và chuyển thẳng sang Bước 3.

**Tiêu chí xong Bước 2:** `topics.json` đã lưu (có Tập 0 nếu `>= 3` topics và đã gắn `audience`) và được user xác nhận (hoặc `--auto`).

---

### Bước 3 — Checkpoint 2: Viết Batch Script 4 nhịp
1. Đọc kỹ [references/script-style-guide.md](references/script-style-guide.md) để áp dụng đúng:
   - Khung **Concrete-before-Abstract + Functional Analogy + Real-World Anchor** (gắn vai trò thật & hệ thống production thật).
   - **Chống Ngộ Độc Thuật Ngữ (Anti-Jargon Overload — Mục 2.5):** Tối đa **1–2 thuật ngữ chuyên ngành mỗi câu**, giải thích hành vi/ẩn dụ đời thường **trước** khi gọi tên (*Concept-before-Term*), đổi các buzzword phụ (`Control Plane`, `degraded mode`, `last-known-good`...) sang tiếng Việt bình dân, tách vai **Mắt nhìn** (tên hàm/flag chính xác trên Card/Code) và **Tai nghe** (không đọc thô chuỗi tên hàm dài nhiều gạch dưới).
   - Quy tắc **Từ khóa trên Card, Câu trọn vẹn ở Audio/Subtitle** (chống *Mayer Redundancy*).
   - Quy tắc **Pause-and-Predict** (`pause_after_ms: 1500–2000`, có đáp án ngay câu kế tiếp), giới hạn tải nhận thức `FlowDiagram <= 4 nodes / <= 4 steps`, và đồng bộ **`focus_target`**.
   - Cấu trúc riêng cho **Tập 0 (`00-intro`)** và **Tập chốt (`exam_trap`)** khi có trong `topics.json`.
2. Viết kịch bản hàng loạt cho **tất cả** topic đã duyệt vào `outputs/<course_slug>/<lecture_slug>/scripts_batch.md` (thời lượng chuẩn **45–75s**, hoặc tới ~85s khi user ưu tiên giải thích thong thả rõ ràng — tối đa `<= 90s`; mỗi câu `<= 180` ký tự, đánh dấu `spoken_text` nếu có viết tắt ngoài `pronunciation.json`).

#### Bước 3.5 — Independent Content Review Gate (chạy tự động trước Checkpoint 2)
- Trước khi trình `scripts_batch.md` cho user, gọi **1 subagent `reviewer` (hoặc `researcher`) độc lập** chỉ đọc `extracted/text.md`, `configs/pronunciation.json`, `scripts_batch.md`, và [references/content-review-rubric.md](references/content-review-rubric.md) để chấm toàn bộ batch theo **7 tiêu chí** (bao gồm Jargon Audit chống ngộ độc thuật ngữ ở #2 & #4) + Cross-Topic Check.
- Nếu có bất kỳ **Blocker** nào, sửa trực tiếp `scripts_batch.md` rồi review lại (tối đa 2 vòng) cho tới khi `APPROVED`.

3. Trình bày link tới `scripts_batch.md` (kèm tóm tắt 1–2 dòng điểm Review Gate vừa gọt) và **dừng chờ user**:
   - Duyệt hoặc chỉnh sửa trực tiếp nội dung kịch bản (duyệt 1 lần cho cả batch).
   - Chọn **TTS provider**: `vieneu` (VieNeu-TTS v3 Turbo 48kHz — 100% offline miễn phí không giới hạn quota, khuyên dùng mặc định), `gemini` (Gemini 2.5 Flash TTS — 1 request/video), `gcp` (Google Cloud Chirp 3 HD), `edge`, `gtts`, hoặc `auto`.
   - Nếu user truyền `--auto`, dùng `--provider auto` và chuyển thẳng sang Bước 4.

**Tiêu chí xong Bước 3:** `scripts_batch.md` đã pass Content Review Gate (7 tiêu chí), được user duyệt (hoặc `--auto`) và đã chốt TTS provider.

---

### Bước 4 — Sinh Storyboard, Build, QA Steer Loop & Publish
Lặp cho từng topic đã duyệt trong `outputs/<course_slug>/<lecture_slug>/topics/<topic_slug>/`:

1. **Sinh `storyboard.json`:**
   - Đọc [references/storyboard-schema.md](references/storyboard-schema.md) và đối chiếu từng giới hạn `max_length`, enum, lưới `row 0..4` × `col 0..2`, `highlight_step`, và `focus_target`.
   - Ghi file `topics/<topic_slug>/storyboard.json` (UTF-8).
   - Tham khảo cấu trúc chuẩn tại `examples/2pc_storyboard.json` và `examples/exam_trap_demo_storyboard.json` khi cần.

2. **Validate fail-fast:**
   ```powershell
   .\.venv\Scripts\studytok.exe validate outputs/<course>/<lecture>/topics/<topic_slug>/storyboard.json
   ```
   Nếu exit code khác `0`, sửa ngay các field vi phạm trong `storyboard.json` cho tới khi pass.

3. **Build kèm ảnh QA:**
   ```powershell
   .\.venv\Scripts\studytok.exe build outputs/<course>/<lecture>/topics/<topic_slug>/storyboard.json --provider <vieneu|gemini|gcp|edge|gtts|auto> --qa
   ```
   *(Hoặc chạy tách từng bước `tts` -> `qa` -> `render` nếu muốn duyệt ảnh QA trước khi render MP4 đầy đủ.)*

4. **QA Steer Loop — Ảnh tĩnh (`qa/*.png`):**
   - Mở xem trực tiếp **toàn bộ ảnh** trong `topics/<topic_slug>/qa/*.png`.
   - Kiểm tra 4 hạng mục trên từng khung hình:
     1. **Tràn chữ / cắt chữ:** tiêu đề, bullet, label node/edge, code snippet, `ExamTrapCard` có bị tràn khung hoặc xuống quá nhiều dòng không.
     2. **Lỗi dấu tiếng Việt:** font `Be Vietnam Pro` hiển thị đủ dấu, không vỡ glyph.
     3. **Layout & Safe-zone:** nội dung không đè lên `ProgressHeader` (trên) hoặc `SubtitleBar` (dưới); node/edge trong `FlowDiagram` rõ ràng, không rối chéo; pha `myth` của `ExamTrapCard` không bị lộ (spoil) đáp án.
     4. **Khớp nội dung & Highlight:** `SubtitleBar` hiển thị đúng thuật ngữ gốc (`2PC`, `WAL`, `p99`...), khớp `step_label` hoặc `focus_target` đang highlight.
   - **Nếu phát hiện lỗi:** quay lại sửa `storyboard.json` (rút gọn chữ, đổi tọa độ `row`/`col`, tách scene) -> chạy lại `validate` -> `build --qa` (TTS đã cache theo hash câu nên câu không đổi sẽ không tốn quota) -> mở xem lại `qa/*.png` cho tới khi sạch lỗi.

5. **Final Video Watch & Audio QA Gate (bắt buộc xem & nghe `video.mp4` trước khi Publish):**
   - Mở xem & nghe trực tiếp file `topics/<topic_slug>/video.mp4` (bằng công cụ đọc video/multimodal, có thể giao subagent `reviewer` độc lập) và đối chiếu theo **Mục 4** trong [references/content-review-rubric.md](references/content-review-rubric.md):
     1. **Cắt câu & Âm thanh:** không bị cắt ngang chữ giữa các cue (đặc biệt khi dùng 1-request Gemini batch TTS), không bị đọc dính số thứ tự (`"1, 2, 3"`), không có tiếng rè/cắt đột ngột hoặc khoảng im lặng chết.
     2. **Phát âm thuật ngữ:** tiếng Việt tự nhiên, thuật ngữ tiếng Anh & viết tắt (`2PC`, `WAL`, `CAP`, `etcd`, `p99`...) đọc rõ ràng, không ngọng/sai nghĩa.
     3. **Đồng bộ Tiếng ↔ Hình:** giọng đọc khớp đúng thời điểm xuất hiện `SubtitleBar`, chuyển `highlight_step` trên `FlowDiagram`, và chuyển `focus_target` trên Card.
     4. **Nhịp tổng thể & Pause-and-Predict:** chuyển cảnh mượt không chồng tiếng; nhịp dừng 1.5–2s trên `ExamTrapCard` đủ suy nghĩ và chuyển sang pha `truth` đúng lúc.
   - **Steer Loop nếu có lỗi (tối đa 2 vòng):**
     - Lỗi phát âm → sửa `spoken_text` trong `storyboard.json` hoặc thêm vào `configs/pronunciation.json` rồi chạy lại `build` (chỉ câu đổi mới gọi TTS nhờ hash cache).
     - Lỗi cắt câu PCM bị lệch → chạy lại `studytok tts --force` (hoặc tinh chỉnh `pause_after_ms`) rồi `render` lại.
     - Lỗi nhịp/visual → sửa `storyboard.json` → `build` → xem lại `video.mp4`.

6. **Publish lên Telegram Channel:**
   - Chỉ chạy khi đã pass cả Bước 4.4 (ảnh QA) và Bước 4.5 (xem & nghe `video.mp4`).
   - Chạy thử trước với `--dry-run` để kiểm tra dung lượng (`< 50MB`), caption và hashtags:
     ```powershell
     .\.venv\Scripts\studytok.exe publish outputs/<course>/<lecture>/topics/<topic_slug>/video.mp4 --timeline outputs/<course>/<lecture>/topics/<topic_slug>/timeline.json --dry-run
     ```
   - Khi user xác nhận đăng (hoặc chạy full pipeline có yêu cầu publish), bỏ `--dry-run` để gửi thật lên Telegram và ghi nhận vào `outputs/published.json`.

**Tiêu chí xong Bước 4:** Mọi topic đều pass `studytok validate`, đã kiểm duyệt mắt toàn bộ `qa/*.png`, đã xem & nghe trực tiếp `video.mp4` pass Audio/Sync QA, xuất xong `video.mp4` (`<= 48MB`), và hoàn tất `publish` (hoặc `publish --dry-run` theo yêu cầu).
