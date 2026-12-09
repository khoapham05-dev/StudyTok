# StudyTok Script Style Guide (v2)

Tài liệu định chuẩn giọng kể, nhịp dựng và nguyên tắc sư phạm cho kịch bản video học dọc 9:16 (**45–75 giây**, ~105–185 từ tiếng Việt) theo phong cách **ByteByteGo** (trực quan hóa cơ chế + neo production) kết hợp **Fireship** (nhịp gọn, đánh thẳng bản chất).

---

## 1. Cấu trúc 4 nhịp & Thời lượng chuẩn (45–75s)

Mỗi Atomic Topic giải quyết trọn vẹn **1 cơ chế, 1 vấn đề hoặc 1 trade-off**. Tốc độ đọc mục tiêu **~130–155 từ tiếng Việt/phút** (`speaking_rate: 1.0–1.05`), tổng **105–185 từ / clip 45–75s**.

| Nhịp (`beat`) | Thời lượng gợi ý | Số câu thoại | Mục tiêu | Template ưu tiên |
|---|---|---|---|---|
| `hook` | 5–10s | 1–2 câu | Mở bằng sự cố cụ thể, nghịch lý hoặc bẫy thi khiến người xem dừng lướt ngay 3 giây đầu | `HookCard` |
| `core` | 20–40s | 3–7 câu (1–2 scene) | Bóc tách cơ chế theo chuỗi *Concrete → Fading*, chèn 1 nhịp *Pause-and-Predict* có đáp án ngay | `FlowDiagram`, `ConceptCard`, `ExamTrapCard` |
| `tradeoff` | 10–15s | 2–3 câu | Chỉ ra cái giá phải trả, gotcha production hoặc so sánh 2 phương án | `TradeOffSplit`, `ConceptCard` |
| `takeaway` | 8–12s | 1–2 câu | Chốt 1 quy tắc nhớ lâu + khi nào dùng / khi nào tránh + nối tập sau | `TakeawayCard` |

**Lưu ý độ dài:**
- Chuẩn mục tiêu: **45–75s** (~105–185 từ). Khái niệm rất gọn có thể 40s; không kéo dài quá 90s.
- Nếu cơ chế vượt 75s hoặc nhiều hơn 4 bước nhân–quả chính, tách thành 2 scene `core` hoặc tách thành 2 Atomic Topics nối bằng `next_topic_hint`.
- Với `audience: "review"` (ôn thi, mặc định ở Checkpoint 1), bỏ qua định nghĩa sơ khai — đi thẳng vào cơ chế ẩn, edge-case lỗi và so sánh phân biệt.

---

## 2. Công thức kể chuyện: Concrete-before-Abstract + Functional Analogy + Real-World Anchor

1. **Concrete-before-Abstract (3 pha bắt buộc):**
   - **Pha 1 — Concrete (`hook` / đầu `core`):** Bắt đầu bằng 1 tình huống/dữ liệu cụ thể (vd: *đơn hàng #42 trừ tiền ví nhưng kho báo hết*, *key `x=5` đọc ra số cũ*, *latency p99 nhảy vọt*).
   - **Pha 2 — Fading (`core`):** Chuyển tình huống cụ thể đó lên sơ đồ `FlowDiagram` hoặc `code_snippet` để thấy luồng chạy.
   - **Pha 3 — Abstract (`takeaway`):** Sau khi mắt đã thấy cơ chế, mới chốt định lý/quy tắc tổng quát ở `TakeawayCard`.
2. **Cấm mở đầu hàn lâm và cấm `P0/P1/P2` vô hồn:**
   - Không chào hỏi (*"Xin chào..."*), không mở bài sách giáo khoa (*"Hôm nay ta tìm hiểu..."*), không bắt đầu bằng định nghĩa trừu tượng.
   - Đổi ký hiệu vô hồn (`P0`, `P1`, `Node A`, `Process 2`) thành **vai trò thật** (*Order Service*, *Payment DB*, *Leader*, *Follower*, *Inventory Cache*).
3. **Real-World Anchor (bắt buộc):**
   - Mỗi clip **bắt buộc neo ít nhất 1 hệ thống production thật** phù hợp ngữ cảnh (*Kafka, Redis, Kubernetes/etcd, Shopee Flash Sale, Banking Ledger, Discord, Blockchain...*) để người học thấy kiến thức này sống ở đâu ngoài đời.
4. **Functional Analogy:**
   - Khi dùng phép ẩn dụ, phải bảo toàn đúng **quan hệ nhân–quả kỹ thuật** (không dùng ví dụ vui nhưng sai cơ chế gốc trong slide).
5. **Tiếng Việt tự nhiên + giữ nguyên thuật ngữ tiếng Anh:**
   - Nên viết: *"Coordinator gửi lệnh Prepare tới Order DB rồi ghi WAL xuống đĩa."*
   - Tránh dịch gượng: *"Bộ điều phối gửi lệnh chuẩn bị rồi ghi nhật ký viết trước..."*
   - Mỗi `narration_lines[].text` **bắt buộc `<= 180` ký tự**, lý tưởng **65–135 ký tự** (1 ý / 1 câu, tối đa 2 dòng trên `SubtitleBar`).

---

## 2.5. Quy tắc Chống Ngộ Độc Thuật Ngữ (Anti-Jargon Overload)

Dựa trên thực hành chuẩn của các kênh explainer kỹ thuật ngắn (*Fireship*, *ByteByteGo / Alex Xu*) và khoa học nhận thức (*Sweller's Cognitive Load Theory*, *Mayer's Pre-Training Principle*, chống *Curse of Knowledge*): **văn bản kỹ thuật để đọc, còn kịch bản video để NGHE theo tốc độ cố định** — nhồi quá nhiều thuật ngữ liên tiếp sẽ làm tắc bộ nhớ làm việc khiến người xem bỏ cuộc ngay lập tức.

1. **Ngân sách thuật ngữ cứng (Jargon Budget):**
   - **Tối đa 1–2 thuật ngữ chuyên ngành trong cùng 1 câu thoại** (không tính tên công nghệ trung tâm của clip đã giới thiệu ở đầu). **CẤM** nhồi 3+ thuật ngữ kỹ thuật liên tiếp trong 1 câu (vd: *"chạy `StatefulSet` kèm `Headless Service` lấy `DNS` cố định mở cổng cho `Raft peer`"*).
   - **Tối đa 2–3 thuật ngữ mới trọng tâm / clip.** Mọi thuật ngữ phụ không bắt buộc cho takeaway chính (vd: `Control Plane`, `Data Plane`, `degraded mode`, `last-known-good`, `liveness`, `backpressure`) phải được **đổi sang tiếng Việt đời thường** (vd: *"đường đẩy số liệu"*, *"chế độ cầm cự bằng bản cấu hình cũ đang chạy ngon"*).
2. **Concept-before-Term (Hình ảnh đời thường trước → Gọi tên kỹ thuật sau):**
   - **Không bao giờ** ném thuật ngữ lạnh tanh trước rồi mới định nghĩa kiểu sách giáo khoa.
   - Luôn mô tả **nó làm gì** (*functional definition*) hoặc dùng **ẩn dụ vật lý gần gũi** trước, để người nghe hiểu bản chất trong 1 giây rồi mới gắn tên kỹ thuật.
   - *Ví dụ:* Thay vì *"Dùng Reader-Writer Lock chống race condition"*, hãy nói: *"Dùng khóa đọc-ghi, gọi là Reader-Writer Lock — giống cuốn sổ chung: nhiều người xem cùng lúc được, nhưng ai đang sửa thì mọi người phải dừng chờ sửa xong."*
3. **Write for the Ear, Anchor for the Eye (Tách vai Tai nghe vs Mắt nhìn):**
   - **Mắt nhìn (Card / Code / FlowDiagram):** Giữ nguyên tên kỹ thuật, tên hàm/class chính xác (`add_watch_prefix_callback`, `StatefulSet`, `PutEvent`, `DeleteEvent`) để người học neo nhớ khi ôn thi/vấn đáp.
   - **Tai nghe (Audio / Narration):** Diễn đạt bằng động từ đời thường ngắn gọn, **KHÔNG đọc thô nguyên chuỗi tên hàm dài có nhiều gạch dưới** hoặc cụm flag YAML dài vào tai người nghe (vd: code hiện `etcd.add_watch_prefix_callback(...)`, còn lời đọc nói *"Server bật chế độ theo dõi cả thư mục heartbeat"*).
4. **Định vị 1 câu dễ hiểu ngay sau Hook (Micro Pre-Training):**
   - Kể cả ở chế độ `audience: "review"` (ôn thi/ôn lab), ngay sau câu Hook 3 giây nên có **1 câu ngắn (12–18 từ)** giải thích công nghệ/cơ chế này dùng để làm gì bằng ngôn ngữ bình dân, giúp người xem clip lẻ không bị mất phương hướng.
5. **Jargon Audit trước khi chốt (Bảng Trước → Sau):**

| ❌ Dễ gây ngộ độc thuật ngữ | ✅ Rõ ràng, chuẩn tai nghe (vẫn trúng ý vấn đáp) |
|---|---|
| *"Trên K8s, etcd chạy StatefulSet kèm Headless Service lấy DNS cố định, mở 2379 cho client và 2380 cho Raft peer."* | *"Trên Kubernetes, ta cấp cho mỗi máy etcd một tên địa chỉ cố định để chúng nhận ra nhau. Cổng 2379 nhận lệnh từ ứng dụng, còn 2380 để các máy tự đồng bộ dữ liệu."* *(nhãn `StatefulSet + Headless Service` hiện trên Card)* |
| *"Server đăng ký `add_watch_prefix_callback` trên tiền tố heartbeat nhận `PutEvent`."* | *"Server bật theo dõi cả thư mục heartbeat: mỗi lần Agent báo danh, Server nhận ngay tín hiệu máy đang sống."* *(tên hàm & `PutEvent` hiện trên sơ đồ/code)* |
| *"Cần tư duy `degraded mode` giữ `last-known-good` và tách ranh giới `Control Plane` vs `Data Plane`."* | *"Nếu cấu hình mới bị lỗi, Agent phải giữ lại bản cấu hình cũ đang chạy ngon thay vì sập theo — và tách rạch ròi đường gửi số liệu với đường chỉnh cấu hình."* |

---

## 3. Từ khóa trên Card, Câu trọn vẹn ở Audio/Subtitle (Chống Mayer Redundancy)

Màn hình dọc 9:16 đã có `SubtitleBar` hiển thị câu thoại đầy đủ để neo thuật ngữ Anh–Việt. Vì vậy **không lặp nguyên văn câu thoại lên Card**:

- **Audio + `SubtitleBar`:** Mang câu văn hoàn chỉnh, tự nhiên, giải thích nhân–quả.
- **Card (`ConceptCard`, `TradeOffSplit`, `TakeawayCard`, `ExamTrapCard`):** Chỉ hiển thị **từ khóa, nhãn ngắn hoặc công thức cô đọng**:
  - `ConceptCard.summary`: ưu tiên **`<= 65` chars** (schema max 120) — viết như nhãn/công thức, không viết đoạn văn.
  - `ConceptCard.bullets[].text` & `TradeOffSplit.*.points[]`: ưu tiên **cụm từ khóa `<= 40` chars (3–7 từ)** (schema max 65 / 58).
  - `TakeawayCard.core_rule`: 1 mệnh đề cô đọng, sắc nét — không copy-paste y nguyên câu narration.
- **Bỏ câu marketing ở `HookCard.call_to_action`:**
  - Cấm viết kiểu *"Hiểu trọn cơ chế trong 60 giây"*, *"Xem ngay kẻo mất điểm"*.
  - Thay bằng **advance framing ngắn** nêu phạm vi/2 phe đối đầu (vd: *"CP vs AP khi mạng chia cắt"*, *"2PC vs Saga khi Coordinator sập"*) hoặc để **`null`**.

---

## 4. Pause-and-Predict (Active Recall) & Nhịp ngắt (`pause_after_ms`)

Biến clip ngắn từ xem thụ động thành ôn tập chủ động:

1. **Quy tắc Pause-and-Predict:**
   - Trong mỗi clip cơ chế (`FlowDiagram` / `ConceptCard`) hoặc `ExamTrapCard`, đặt **1 câu hỏi dự đoán 2 lựa chọn ngắn** trước điểm gãy/đáp án (vd: *"Coordinator sập lúc này: DB sẽ tự hủy hay treo lock?"* hoặc *"Theo bạn câu này sai ở C, A hay P?"*).
   - Gắn **`pause_after_ms: 1500–2000`** ngay sau câu hỏi để người xem tự chọn trong đầu.
   - **Bắt buộc trả lời & giải thích ngay ở câu kế tiếp.** Cấm đặt câu hỏi mở không có đáp án ở cuối clip.
2. **Bảng nhịp ngắt `pause_after_ms`** (Engine mặc định `150ms` nếu `null`, giới hạn `0..3000`):

| Tình huống | `pause_after_ms` gợi ý | Lý do |
|---|---|---|
| Chuyển tiếp nhanh giữa 2 ý liên kết chặt | `120–160` | Giữ nhịp Fireship dứt khoát |
| Sau bước chuyển động của `FlowDiagram` | `180–250` | Đủ thời gian mắt nhìn packet chạy và node đổi màu |
| Chuyển pha mật độ thuật ngữ cao (`core → tradeoff`) | `350–500` | Giảm quá tải *Transient Information* |
| **Câu hỏi Pause-and-Predict (Active Recall)** | **`1500–2000`** | Tạo khoảng lặng để người xem tự dự đoán trước khi lộ đáp án |
| Câu cuối của scene | `180–220` | Engine tự cộng `exit_pad_frames` trước transition |

---

## 5. Khống chế tải nhận thức & Đồng bộ `focus_target`

### 5.1. Giới hạn tải nhận thức trên `FlowDiagram`
- Ưu tiên **`<= 4` nodes & `<= 4` steps** trong 1 scene `FlowDiagram` để không vượt ngưỡng trí nhớ làm việc (~4 chunks).
- Nếu cơ chế có 5+ bước nhân–quả, **tách thành 2 scene `core`** thay vì nhồi hết vào 1 sơ đồ dày đặc.
- Luôn giữ **`node_states` tích lũy** qua các step (giữ trạng thái `locked`/`error`/`success` của các node trước đó) để mắt không bị mất ngữ cảnh.

### 5.2. Đồng bộ highlight bằng `focus_target`
Mỗi `narration_line` có thể gắn `focus_target` để làm nổi bật đúng khối đang nói trên màn hình (đạt *Temporal Contiguity* & *Signaling*):

| Template | `focus_target` hợp lệ | Ghi chú |
|---|---|---|
| `ConceptCard` | `"summary"`, `"bullet:0"`..`"bullet:3"`, `"code"`, hoặc `null` | `bullet:i` phải tồn tại trong `props.bullets` |
| `TradeOffSplit` | `"left"`, `"right"`, `"verdict"`, hoặc `null` | Nói cột nào focus cột đó rồi mới focus `"verdict"` |
| `TakeawayCard` | `"rule"`, `"use"`, `"avoid"`, `"next"`, hoặc `null` | Khớp thứ tự câu thoại với khối trên thẻ |
| `ExamTrapCard` | `"myth"`, `"why"`, `"truth"`, hoặc `null` | Đi đúng pha `"myth"` (pause 1.5–2s) → `"why"` → `"truth"` |
| `HookCard`, `FlowDiagram` | **Bắt buộc `null`** | `FlowDiagram` đồng bộ bằng `highlight_step` |

---

## 6. Ánh xạ 6 Scene Templates & 2 Archetype đặc biệt

### 6.1. Bảng ánh xạ 6 Templates

| Loại kiến thức | Template | Cách trình bày hiệu quả |
|---|---|---|
| Mở đầu sự cố, nghịch lý, bẫy thi | `HookCard` | `kicker` VIẾT HOA ngắn; `headline` đánh thẳng nỗi đau; `call_to_action` là *advance framing* ngắn hoặc `null` |
| Giao thức, luồng request, vòng đời dữ liệu | `FlowDiagram` | `<= 4` nodes, `<= 4` steps trên lưới `row 0..4 × col 0..2`; dùng `highlight_step`, `packet_edges`, `node_states` tích lũy |
| Định nghĩa lõi, Jargon Buster, code/SQL/CLI | `ConceptCard` | `summary <= 65` chars + 2–4 `bullets` từ khóa `<= 40` chars; `code_snippet <= 8` dòng (`<= 38` chars/dòng); gắn `focus_target` |
| So sánh 2 phương án, ưu vs nhược, Before vs After | `TradeOffSplit` | 2 cột song song (2–3 `points <= 40` chars/cột) + `verdict` chỉ rõ ngữ cảnh chọn; gắn `focus_target` |
| Bóc ngộ nhận kinh điển / bẫy thi / phỏng vấn | `ExamTrapCard` | ❌ `myth` (gắn `focus_target: "myth"` + Pause-and-Predict) → `why_it_breaks` (`"why"`) → ✅ `truth` + `real_world_example` (`"truth"`) |
| Chốt quy tắc vàng, khi nào dùng / tránh | `TakeawayCard` | `core_rule` cô đọng + tối đa 2 dòng `when_to_use`, 2 dòng `when_to_avoid` + `next_topic_hint`; gắn `focus_target` |

### 6.2. Cấu trúc riêng cho Tập 0 (`<ch>-00-intro`, 40–55s, `archetype: "intro"`)
Bắt buộc khi chương có `>= 3` Atomic Topics (*Advance Organizer + Pre-training*):
1. **`s1` (`hook` | `HookCard` — Why):** 1 sự cố production đời thực bao trùm cả chương (vd: *Flash Sale 100k đơn cùng lúc gây trừ tiền 2 lần hoặc mất dữ liệu*).
2. **`s2` (`core` | `ConceptCard` — Jargon Buster):** Giải mã 3–4 thuật ngữ sống còn của chương bằng ngôn ngữ đời thường (mỗi bullet `<= 40` chars, dùng `focus_target: "bullet:0".."bullet:3"`).
3. **`s3` (`takeaway` | `FlowDiagram` hoặc `TakeawayCard` — Chapter Map):** Bản đồ 3–4 mảnh ghép/tập tiếp theo trong chương + `next_topic_hint` dẫn thẳng sang Tập 1.

### 6.3. Cấu trúc riêng cho Tập chốt (`<ch>-99-exam-trap`, 45–65s, `archetype: "exam_trap"`)
1. **`s1` (`hook` | `HookCard`):** Đặt bẫy thi/phỏng vấn kinh điển khiến đa số chọn sai.
2. **`s2` (`core` | `ExamTrapCard`):** Nêu ❌ `myth` (`focus_target: "myth"`, `pause_after_ms: 1500–2000` cho người xem đoán sai ở đâu) → chỉ điểm gãy (`"why"`) → lật ✅ `truth` kèm hệ thống production thật (`"truth"`).
3. **`s3` (`tradeoff` | `TradeOffSplit` hoặc `ConceptCard`):** Đối chiếu nhanh 2 tình huống hay bị đánh tráo (vd: *CP Banking/etcd vs AP Cart/DNS*).
4. **`s4` (`takeaway` | `TakeawayCard`):** 1 câu chốt ăn điểm thi + điều cần tránh khi khoanh trắc nghiệm/trả lời phỏng vấn.

---

## 7. Quy tắc `spoken_text` & `configs/pronunciation.json`

`SubtitleBar` luôn hiển thị `text` gốc (giữ đúng ký hiệu kỹ thuật để mắt đọc nhanh), còn TTS đọc `spoken_text`.

1. **Mặc định để `"spoken_text": null`:** Engine tự chạy `text_normalizer` thay thế các từ đã có trong `configs/pronunciation.json`:
   - Giao thức / DB: `2PC`, `3PC`, `ACID`, `CAP`, `WAL`, `SQL`, `NoSQL`, `DB`, `MQ`
   - Web / Infra: `API`, `REST`, `gRPC`, `k8s`, `CI/CD`, `CDN`, `DNS`, `TCP`, `UDP`, `HTTP`, `JSON`, `JWT`, `OAuth`, `CRUD`, `ORM`, `SDK`, `CLI`
   - Metrics / AI: `p99` *(case-sensitive)*, `SLA`, `SLO`, `LLM`, `RAG`, `TTS`
2. **Chỉ điền `spoken_text` thủ công** (`<= 240` ký tự) khi câu thoại chứa:
   - Từ viết tắt chuyên ngành mới **chưa có** trong `configs/pronunciation.json` (vd: `MVCC`, `LSM`, `B+Tree`, `CQRS`, `Paxos`, `Raft`, `etcd`, `O(log n)`, `N+1`).
   - Ký hiệu toán học / độ phức tạp / mũi tên mà TTS dễ đọc sai (vd: `O(n log n)` → `"O n log n"`, `>=` → `"lớn hơn hoặc bằng"`, `->` → `"dẫn tới"`).
3. **Lưu ý:** Khi `spoken_text` khác `null`, Engine dùng nguyên chuỗi đó cho TTS và **không** chạy lại `pronunciation.json` trên nó, nên cần phiên âm đầy đủ cả các từ viết tắt khác trong cùng câu.

---

## 8. Mẫu định dạng `scripts_batch.md` (Checkpoint 2)

```markdown
# Batch Scripts — <Course>: <Module> (Audience: review)

## Topic 1: <title> (`<topic_id>` | `core`) — ~60s (~145 từ)
- **Real-World Anchor:** Shopee Flash Sale / Banking Ledger + etcd

### Scene 1 (`s1` | `hook` | `HookCard`)
- **Visual:** Kicker `DISTRIBUTED TRANSACTIONS` | Headline `Đơn #42 trừ tiền nhưng kho báo hết?` | CTA `2PC vs Saga khi Coordinator sập` | Accent `rose`
- **Narration:**
  1. "Đơn Flash Sale vừa trừ tiền ví mà kho báo hết hàng: đó là lý do người ta dùng Two-Phase Commit." *(pause: 200ms)*
  2. "Nhưng chỉ cần Coordinator sập đúng nhịp, cả cụm Order DB và Payment DB có thể đứng hình." *(pause: 220ms)*

### Scene 2 (`s2` | `core` | `FlowDiagram`)
- **Visual:** 3 nodes (`coord` @ 0,1; `order_db` @ 2,0; `pay_db` @ 2,2) | 3 steps (Prepare -> Vote Yes -> Crash/Locked)
- **Narration:**
  1. [step 0] "Phase 1, Coordinator gửi Prepare tới Order DB và Payment DB để giữ lock và ghi WAL." *(pause: 200ms)*
  2. [step 1] "Giả sử Coordinator sập ngay sau khi hai DB trả Vote Yes: theo bạn DB sẽ tự hủy hay treo lock?" *(pause: 1700ms)*
  3. [step 2] "Đáp án là treo lock, vì DB đã hứa chờ lệnh cuối nên không dám tự ý commit hay abort." *(pause: 220ms)*

### Scene 3 (`s3` | `tradeoff` | `TradeOffSplit`)
- **Visual:** `2PC` (ACID chặt | Giữ lock lâu) vs `Saga` (Không lock | Tự viết bù trừ) | Verdict: `Tải cao chọn Saga; DB nội bộ chọn 2PC`
- **Narration:**
  1. [focus: left] "2PC đảm bảo ACID tức thì nhưng giữ lock lâu, rất dễ nghẽn khi có sự cố mạng." *(pause: 180ms)*
  2. [focus: right] "Ngược lại, Saga trên microservices chịu tải cao hơn nhưng bạn phải tự viết bước bù trừ." *(pause: 180ms)*
  3. [focus: verdict] "Nên thanh toán nội bộ chọn 2PC, còn luồng đặt hàng đa service chọn Saga." *(pause: 200ms)*

### Scene 4 (`s4` | `takeaway` | `TakeawayCard`)
- **Visual:** Core rule: `2PC đổi Availability lấy Atomicity: Coordinator sập là treo lock` | Use / Avoid | Next topic hint
- **Narration:**
  1. [focus: rule] "Chốt lại: 2PC đánh đổi Availability lấy Atomicity tuyệt đối." *(pause: 180ms)*
  2. [focus: use] "Dùng cho DB nội bộ tải thấp; né ngay với microservices đa vùng cần latency p99 thấp." *(pause: 200ms)*
```
