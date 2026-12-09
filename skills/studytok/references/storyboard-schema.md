# StudyTok Storyboard Schema Reference (`v1.0`)

> **Nguồn sự thật (Single Source of Truth):** `engine/studytok/domain/models.py` (Pydantic v2).
> Mọi `storyboard.json` phải pass `.\.venv\Scripts\studytok.exe validate <path>` trước khi chạy TTS/Render.

---

## 1. Cấu trúc mức gốc (`Storyboard`)

| Field | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `schema_version` | `Literal["1.0"]` | Không | `"1.0"` | Chỉ nhận `"1.0"` |
| `topic_id` | `string` | Có | — | `1..64` chars, regex `^[a-z0-9][a-z0-9-_]*$` |
| `course` | `string` | Có | — | `1..60` chars |
| `module` | `string` | Có | — | `1..60` chars |
| `title` | `string` | Có | — | `1..90` chars |
| `tags` | `list[string]` | Không | `[]` | Tối đa `8` phần tử |
| `target_duration_sec` | `int` | Không | `60` | `20..120` |
| `tts_override` | `TTSOverride \| null` | Không | `null` | Xem bảng `TTSOverride` bên dưới |
| `scenes` | `list[StoryboardScene]` | Có | — | `1..10` scene; mọi `scene.id` phải duy nhất |

### `TTSOverride`
| Field | Kiểu | Mặc định | Ràng buộc |
|---|---|---|---|
| `voice` | `string \| null` | `null` | `null` dùng voice mặc định trong `configs/studytok.yaml` |
| `speaking_rate` | `float` | `1.0` | `0.5..2.0` |

---

## 2. Cấu trúc chung cho mỗi Scene (`StoryboardScene`)

Discriminator: `template` (`"HookCard" | "FlowDiagram" | "TradeOffSplit" | "ConceptCard" | "TakeawayCard" | "ExamTrapCard"`).

| Field | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `id` | `string` | Có | — | `1..32` chars, duy nhất trong `scenes` |
| `beat` | `BeatType` | Có | — | `"hook" \| "core" \| "tradeoff" \| "takeaway"` |
| `template` | `string` | Có | — | 1 trong 6 tên template chuẩn |
| `transition_out` | `TransitionType` | Không | `"fade"` | `"fade" \| "slide_left" \| "none"` (scene cuối nên đặt `"none"`) |
| `narration_lines` | `list[NarrationLine]` | Có | — | `1..8` câu |
| `props` | `object` | Có | — | Khớp đúng schema của `template` tương ứng |

### `NarrationLine`
| Field | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `text` | `string` | Có | — | `1..180` chars (hiển thị trên `SubtitleBar`) |
| `spoken_text` | `string \| null` | Không | `null` | `1..240` chars nếu khác `null`. Để `null` để Engine tự chuẩn hóa qua `configs/pronunciation.json` |
| `pause_after_ms` | `int \| null` | Không | `null` | `0..3000` (nếu `null`, Engine dùng mặc định `150` ms) |
| `highlight_step` | `int \| null` | Không | `null` | `>= 0` nếu khác `null` |
| `focus_target` | `string \| null` | Không | `null` | `1..32` chars nếu khác `null`; xem bảng giá trị hợp lệ bên dưới |

### Quy tắc bắt buộc cho `highlight_step`
- **Chỉ hợp lệ với `template: "FlowDiagram"`:** khi khác `null`, giá trị `highlight_step` **bắt buộc phải tồn tại** trong `props.steps[].step_index` của chính scene đó.
- **Mọi template khác (`HookCard`, `TradeOffSplit`, `ConceptCard`, `TakeawayCard`, `ExamTrapCard`):** `highlight_step` **BẮT BUỘC là `null`** (nếu truyền số sẽ bị validator từ chối).

### Quy tắc & Bảng giá trị hợp lệ cho `focus_target`
`focus_target` (tùy chọn, mặc định `null`) dùng để đồng bộ highlight trực quan theo từng câu thoại. Nếu `null`, template giữ hành vi hiển thị mặc định (tương thích ngược 100%).

| Template | Giá trị `focus_target` hợp lệ | Ghi chú validator (`models.py`) |
|---|---|---|
| `HookCard` | **Bắt buộc `null`** | Không hỗ trợ `focus_target`; truyền chuỗi sẽ lỗi validation |
| `FlowDiagram` | **Bắt buộc `null`** | Dùng `highlight_step` thay thế; truyền chuỗi sẽ lỗi validation |
| `ConceptCard` | `null` \| `"summary"` \| `"code"` \| `"bullet:0"`..`"bullet:<n-1>"` | `bullet:i` chỉ hợp lệ với index `i` tồn tại trong `props.bullets` (`0 <= i < len(props.bullets)`) |
| `TradeOffSplit` | `null` \| `"left"` \| `"right"` \| `"verdict"` | Nổi bật cột trái, cột phải hoặc thanh kết luận |
| `TakeawayCard` | `null` \| `"rule"` \| `"use"` \| `"avoid"` \| `"next"` | Nổi bật quy tắc lõi, khối khi dùng, khi tránh hoặc gợi ý tập sau |
| `ExamTrapCard` | `null` \| `"myth"` \| `"why"` \| `"truth"` | `"myth"` bật khối ❌ Ngộ nhận; `"why"`/`"truth"` gạch mờ ngộ nhận và bật sáng ✅ Cơ chế thật + lý do + ví dụ |

---

## 3. Enums dùng chung

| Enum | Giá trị hợp lệ |
|---|---|
| `BeatType` | `"hook"`, `"core"`, `"tradeoff"`, `"takeaway"` |
| `TransitionType` | `"fade"`, `"slide_left"`, `"none"` |
| `AccentColor` | `"cyan"`, `"amber"`, `"rose"`, `"emerald"` |
| `NodeKind` | `"client"`, `"service"`, `"db"`, `"queue"`, `"coordinator"`, `"external"` |
| `EdgeStyle` | `"solid"`, `"dashed"` |
| `NodeState` | `"idle"`, `"active"`, `"success"`, `"error"`, `"locked"` |
| `TradeOffTone` | `"pros"`, `"cons"`, `"neutral"` |
| `BulletIcon` | `"bolt"`, `"check"`, `"warning"`, `"lock"`, `"info"`, `"arrow"` |

---

## 4. Chi tiết `props` & Ví dụ JSON hợp lệ cho 6 Templates

### 4.1. `HookCard`
Dùng mở đầu video (`beat: "hook"`).

| Field | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `kicker` | `string` | Có | — | `1..35` chars |
| `headline` | `string` | Có | — | `1..65` chars |
| `subheadline` | `string` | Có | — | `1..90` chars |
| `call_to_action` | `string \| null` | Không | `null` | `<= 50` chars |
| `accent` | `AccentColor` | Không | `"cyan"` | `"cyan" \| "amber" \| "rose" \| "emerald"` |

```json
{
  "id": "s1",
  "beat": "hook",
  "template": "HookCard",
  "transition_out": "fade",
  "narration_lines": [
    {
      "text": "Chuyện gì xảy ra nếu Coordinator của 2PC sập đúng lúc đang commit?",
      "spoken_text": null,
      "pause_after_ms": 220,
      "highlight_step": null
    }
  ],
  "props": {
    "kicker": "DISTRIBUTED TRANSACTIONS",
    "headline": "1 Coordinator sập, cả cụm DB treo lock?",
    "subheadline": "Lỗ hổng blocking kinh điển của giao thức Two-Phase Commit",
    "call_to_action": "Hiểu trọn cơ chế trong 60 giây",
    "accent": "rose"
  }
}
```

---

### 4.2. `FlowDiagram`
Dùng vẽ sơ đồ luồng, giao thức, kiến trúc (`beat: "core"`).

#### Quy tắc lưới tọa độ `row 0..4` × `col 0..2`
- Hệ lưới dọc 9:16 gồm **5 hàng (`row`: `0..4`)** × **3 cột (`col`: `0..2`)**.
- Cặp `(row, col)` **không được trùng nhau** giữa bất kỳ 2 node nào trong cùng 1 scene.
- Gợi ý bố cục thoáng:
  - 3 node hình tam giác: `(0, 1)` trên đỉnh, `(2, 0)` và `(2, 2)` ở giữa.
  - 4 node tuyến tính/nhánh: `(0, 1)` → `(1, 1)` → `(3, 0)` & `(3, 2)`.
  - Tránh đặt 3 node kề sát nhau trên cùng 1 hàng nếu có nhiều edge ngang có label.

#### Bảng trường `FlowDiagramProps`
| Field | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `title` | `string` | Có | — | `1..50` chars |
| `nodes` | `list[FlowNode]` | Có | — | `2..6` node; `id` duy nhất; `(row, col)` duy nhất |
| `edges` | `list[FlowEdge]` | Không | `[]` | `0..12` edge; `id` duy nhất |
| `steps` | `list[FlowStep]` | Có | — | `1..6` step; `step_index` duy nhất |

- **`FlowNode`:**
  - `id`: `1..32` chars (duy nhất)
  - `label`: `1..22` chars
  - `sublabel`: `string | null`, mặc định `null`, `<= 24` chars
  - `kind`: `NodeKind` (`"client" | "service" | "db" | "queue" | "coordinator" | "external"`)
  - `row`: `int`, `0..4`
  - `col`: `int`, `0..2`
- **`FlowEdge`:**
  - `id`: `1..32` chars (duy nhất)
  - `from`: `1..32` chars, phải tồn tại trong `nodes[].id`
  - `to`: `1..32` chars, phải tồn tại trong `nodes[].id`
  - `label`: `string`, mặc định `""`, `<= 18` chars
  - `style`: `EdgeStyle` (`"solid" | "dashed"`), mặc định `"solid"`
- **`FlowStep`:**
  - `step_index`: `int`, `>= 0` (duy nhất)
  - `step_label`: `1..60` chars
  - `active_nodes`: `list[string]`, mặc định `[]` (mọi ID phải có trong `nodes[].id`)
  - `active_edges`: `list[string]`, mặc định `[]` (mọi ID phải có trong `edges[].id`)
  - `packet_edges`: `list[string]`, mặc định `[]` (mọi ID phải có trong `edges[].id`)
  - `node_states`: `dict[string, NodeState]`, mặc định `{}` (key trong `nodes[].id`; value ∈ `"idle" | "active" | "success" | "error" | "locked"`)

```json
{
  "id": "s2",
  "beat": "core",
  "template": "FlowDiagram",
  "transition_out": "slide_left",
  "narration_lines": [
    {
      "text": "Ở Phase 1, Coordinator gửi lệnh Prepare tới DB Orders và DB Payment.",
      "spoken_text": null,
      "pause_after_ms": 180,
      "highlight_step": 0
    },
    {
      "text": "Nhưng nếu Coordinator sập lúc này, các DB kẹt lock vì không biết nên commit hay abort.",
      "spoken_text": null,
      "pause_after_ms": 220,
      "highlight_step": 1
    }
  ],
  "props": {
    "title": "Luồng Two-Phase Commit (2PC)",
    "nodes": [
      { "id": "coord", "label": "Coordinator", "sublabel": "Tx Manager", "kind": "coordinator", "row": 0, "col": 1 },
      { "id": "p1", "label": "DB Orders", "sublabel": "Participant A", "kind": "db", "row": 2, "col": 0 },
      { "id": "p2", "label": "DB Payment", "sublabel": "Participant B", "kind": "db", "row": 2, "col": 2 }
    ],
    "edges": [
      { "id": "e1", "from": "coord", "to": "p1", "label": "1. Prepare", "style": "solid" },
      { "id": "e2", "from": "coord", "to": "p2", "label": "1. Prepare", "style": "solid" }
    ],
    "steps": [
      {
        "step_index": 0,
        "step_label": "Phase 1: Prepare và giữ lock tài nguyên",
        "active_nodes": ["coord", "p1", "p2"],
        "active_edges": ["e1", "e2"],
        "packet_edges": ["e1", "e2"],
        "node_states": { "coord": "active", "p1": "locked", "p2": "locked" }
      },
      {
        "step_index": 1,
        "step_label": "Coordinator sập -> DB kẹt lock vô thời hạn",
        "active_nodes": ["p1", "p2"],
        "active_edges": [],
        "packet_edges": [],
        "node_states": { "coord": "error", "p1": "locked", "p2": "locked" }
      }
    ]
  }
}
```

---

### 4.3. `TradeOffSplit`
Dùng so sánh 2 phương án hoặc ưu/nhược điểm (`beat: "tradeoff"`).

| Field | Kiểu | Bắt buộc | Ràng buộc |
|---|---|---|---|
| `title` | `string` | Có | `1..50` chars |
| `left` | `TradeOffColumn` | Có | Xem bên dưới |
| `right` | `TradeOffColumn` | Có | Xem bên dưới |
| `verdict` | `string` | Có | `1..90` chars |

- **`TradeOffColumn`:**
  - `label`: `1..30` chars
  - `badge`: `1..30` chars
  - `tone`: `TradeOffTone` (`"pros" | "cons" | "neutral"`)
  - `points`: `list[string]`, `2..4` phần tử; mỗi phần tử không được rỗng/toàn khoảng trắng và `<= 58` chars

```json
{
  "id": "s4",
  "beat": "tradeoff",
  "template": "TradeOffSplit",
  "transition_out": "fade",
  "narration_lines": [
    {
      "text": "2PC giữ ACID chặt nhưng đánh đổi độ trễ; còn Saga chịu tải cao nhưng phải tự viết bước bù trừ.",
      "spoken_text": null,
      "pause_after_ms": 200,
      "highlight_step": null
    }
  ],
  "props": {
    "title": "2PC vs Saga Pattern",
    "left": {
      "label": "Two-Phase Commit",
      "badge": "Strong Consistency",
      "tone": "pros",
      "points": [
        "Đảm bảo ACID chặt chẽ ngay lập tức",
        "Dễ suy luận logic đọc và ghi",
        "Giữ lock lâu, dễ nghẽn khi sập node"
      ]
    },
    "right": {
      "label": "Saga Pattern",
      "badge": "Eventual Consistency",
      "tone": "neutral",
      "points": [
        "Không giữ distributed lock dài hạn",
        "Chịu tải cao cho microservices",
        "Phải tự viết compensating tx"
      ]
    },
    "verdict": "Microservices tải cao chọn Saga; DB nội bộ cần ACID chọn 2PC"
  }
}
```

---

### 4.4. `ConceptCard`
Dùng giải thích khái niệm, định nghĩa, tính chất hoặc minh họa code ngắn (`beat: "core"` hoặc `"tradeoff"`).

| Field | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `title` | `string` | Có | — | `1..50` chars |
| `summary` | `string` | Có | — | `1..120` chars |
| `bullets` | `list[ConceptBullet]` | Không | `[]` | `0..4` phần tử |
| `code_snippet` | `CodeSnippet \| null` | Không | `null` | Xem bên dưới |

- **`ConceptBullet`:**
  - `icon`: `BulletIcon` (`"bolt" | "check" | "warning" | "lock" | "info" | "arrow"`), mặc định `"check"`
  - `text`: `1..65` chars
- **`CodeSnippet`:**
  - `language`: `1..20` chars (vd: `"sql"`, `"python"`, `"ts"`, `"bash"`)
  - `code`: `1..8` dòng (`MAX_CODE_LINES = 8`), mỗi dòng `<= 38` chars (`MAX_CODE_LINE_LENGTH = 38`)
  - `highlight_lines`: `list[int]`, mặc định `[]`; số dòng 1-indexed trong khoảng `1..len(lines)`

```json
{
  "id": "s3",
  "beat": "core",
  "template": "ConceptCard",
  "transition_out": "fade",
  "narration_lines": [
    {
      "text": "Sau lệnh Prepare Transaction, DB đã cam kết chờ lệnh cuối cùng từ Coordinator.",
      "spoken_text": null,
      "pause_after_ms": 200,
      "highlight_step": null
    }
  ],
  "props": {
    "title": "Tại sao không thể tự hủy?",
    "summary": "Sau khi Vote Yes và ghi WAL, Participant đã hứa không tự ý đổi quyết định.",
    "bullets": [
      { "icon": "lock", "text": "Giữ row lock suốt thời gian chờ Coordinator hồi phục" },
      { "icon": "warning", "text": "Tự abort sẽ phá vỡ Atomicity nếu node khác đã commit" }
    ],
    "code_snippet": {
      "language": "sql",
      "code": "BEGIN;\nPREPARE TRANSACTION 'tx_42';\n-- Coordinator crash -> lock held!\nCOMMIT PREPARED 'tx_42';",
      "highlight_lines": [2, 3]
    }
  }
}
```

---

### 4.5. `TakeawayCard`
Dùng chốt bài nhớ nhanh ở cuối video (`beat: "takeaway"`).

| Field | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `title` | `string` | Có | — | `1..50` chars |
| `core_rule` | `string` | Có | — | `1..115` chars |
| `when_to_use` | `list[string]` | Không | `[]` | `0..2` dòng; mỗi dòng không rỗng và `<= 55` chars |
| `when_to_avoid` | `list[string]` | Không | `[]` | `0..2` dòng; mỗi dòng không rỗng và `<= 55` chars |
| `next_topic_hint` | `string \| null` | Không | `null` | `<= 80` chars |

```json
{
  "id": "s5",
  "beat": "takeaway",
  "template": "TakeawayCard",
  "transition_out": "none",
  "narration_lines": [
    {
      "text": "Chốt lại: 2PC đánh đổi Availability lấy Atomicity tuyệt đối.",
      "spoken_text": null,
      "pause_after_ms": 180,
      "highlight_step": null
    }
  ],
  "props": {
    "title": "Chốt lại 2PC",
    "core_rule": "2PC đánh đổi Availability lấy Atomicity tuyệt đối: Coordinator sập là cả hệ thống đứng đợi.",
    "when_to_use": [
      "Single-region DB cần ACID chặt",
      "Tải ghi thấp, mạng nội bộ ổn định"
    ],
    "when_to_avoid": [
      "Microservices đa service hoặc đa region",
      "Endpoint yêu cầu latency p99 thấp"
    ],
    "next_topic_hint": "Tập sau: Saga Pattern giải quyết bài toán này ra sao?"
  }
}
```

---

### 4.6. `ExamTrapCard`
Dùng cho **Misconception Refutation / Pause-and-Predict / Tập chốt Exam Trap** (`beat: "core"` hoặc `"tradeoff"`).

| Field | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `title` | `string` | Có | — | `1..55` chars |
| `myth_label` | `string` | Không | `"NGỘ NHẬN PHỔ BIẾN"` | `1..30` chars |
| `myth` | `string` | Có | — | `1..100` chars |
| `truth_label` | `string` | Không | `"CƠ CHẾ THẬT"` | `1..30` chars |
| `truth` | `string` | Có | — | `1..115` chars |
| `why_it_breaks` | `string` | Có | — | `1..115` chars |
| `real_world_example` | `string \| null` | Không | `null` | `1..85` chars nếu khác `null` |

```json
{
  "id": "s2",
  "beat": "core",
  "template": "ExamTrapCard",
  "transition_out": "slide_left",
  "narration_lines": [
    {
      "text": "Nhiều người nghĩ: hệ thống được chọn CA, bỏ P cho khỏe. Bạn nghĩ câu này sai ở đâu?",
      "spoken_text": null,
      "pause_after_ms": 1600,
      "highlight_step": null,
      "focus_target": "myth"
    },
    {
      "text": "Sai ở chỗ mạng phân tán thực tế không thể cấm đứt cáp hay rớt gói tin, nên P luôn bắt buộc.",
      "spoken_text": null,
      "pause_after_ms": 200,
      "highlight_step": null,
      "focus_target": "why"
    },
    {
      "text": "Cơ chế thật: bình thường vẫn đạt cả C và A; chỉ khi Partition mới chọn CP như Banking hay AP như Shopping Cart.",
      "spoken_text": null,
      "pause_after_ms": 220,
      "highlight_step": null,
      "focus_target": "truth"
    }
  ],
  "props": {
    "title": "Bẫy thi kinh điển về CAP Theorem",
    "myth_label": "NGỘ NHẬN PHỔ BIẾN",
    "myth": "Lúc bình thường hệ thống chỉ được chọn 2 trong 3: C, A hoặc P",
    "truth_label": "CƠ CHẾ THẬT",
    "truth": "Bình thường đạt cả C và A; chỉ khi Partition mới phải chọn C hoặc A",
    "why_it_breaks": "Mạng phân tán thực tế không thể bỏ P vì đứt cáp luôn có thể xảy ra",
    "real_world_example": "Banking/etcd chọn CP (chặn ghi); Shopping Cart chọn AP (hòa giải sau)"
  }
}
```
