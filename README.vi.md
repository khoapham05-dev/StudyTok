<div align="center">

# StudyTok

**Biến slide bài giảng PDF hàng trăm trang thành video dọc 60 giây sắc nét, dễ ôn bài — kết hợp sức mạnh của Coding Agent và Remotion 4.**

[English](README.md) | **Tiếng Việt**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](pyproject.toml)
[![Remotion 4](https://img.shields.io/badge/Remotion-4.0-0B84F3.svg)](studio/package.json)
[![Platforms](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-slate.svg)](#chạy-thử-nhanh-trong-5-phút-0-đồng)

[Tại sao có StudyTok?](#tại-sao-có-studytok) • [Kiến trúc](#cách-hoạt-động-brain--muscle) • [Scene Templates](#các-scene-template-dựng-sẵn) • [Chạy thử nhanh](#chạy-thử-nhanh-trong-5-phút-0-đồng) • [Agent Skill](#dùng-coding-agent-skill) • [TTS Providers](#các-tts-provider-được-hỗ-trợ)

<br />

<img src="docs/assets/hero-banner.png" alt="StudyTok Pipeline — Từ slide PDF 80 trang tới video dọc 9:16 60 giây" width="100%" />

*Biến slide PDF dày đặc thành video giải thích 1080×1920, 30fps bằng SVG sắc nét — không cần cài FFmpeg ngoài.*

</div>

---

## Tại sao có StudyTok?

### Vấn đề thực tế
Kiến thức môn học, tài liệu thiết kế hệ thống (System Design) và bài giảng kỹ thuật thường bị "nhốt" trong những bộ **slide PDF 60–100 trang**. Mở slide ngang 16:9 đọc lại trên điện thoại trước kỳ thi cực kỳ mệt mắt — còn dùng các công cụ tạo video AI phổ thông lại vấp nặng với nội dung kỹ thuật:
- **Vỡ sơ đồ & sai code:** Model video tạo sinh thường vẽ sai mũi tên, méo chữ, sai cú pháp code hoặc công thức.
- **Bố cục thiếu kiểm soát:** Không giữ vùng an toàn 9:16, chữ đè lên phụ đề, nhịp đọc và hình ảnh lệch nhau.
- **Khó sửa từng chi tiết:** Muốn chỉnh một câu giải thích phải render/generate lại cả video tốn tiền và không ổn định.

### Cách StudyTok giải quyết
StudyTok tách rạch ròi **phần tư duy sư phạm (Brain)** khỏi **phần dựng hình xác định (Muscle)**:
1. **Coding Agent làm Brain:** Đọc text + ảnh sơ đồ từ slide gốc, chia nhỏ thành các bài học vi mô ~60 giây (atomic topics), tự kiểm duyệt theo tiêu chí sư phạm, rồi xuất ra file `storyboard.json` chuẩn schema.
2. **Python + Remotion 4 làm Muscle:** Tự động tổng hợp giọng đọc từng câu, đo thời lượng chính xác đến từng frame, và render đồ họa **React + SVG** sắc nét (`1080×1920`, `30fps`) kèm phụ đề đồng bộ — **không vỡ chữ, không ảo giác hình ảnh, không cần cài `ffmpeg` ngoài**.

| Tiêu chí | Công cụ AI Video phổ thông | StudyTok |
|---|---|---|
| **Code & Sơ đồ kiến trúc** | Hay méo chữ, sai luồng mũi tên | React + SVG thuần + code block highlight cú pháp |
| **Chỉnh sửa & lặp nhanh** | Phải generate lại cả video | Sửa 1 dòng `storyboard.json`, tận dụng cache TTS & render lại ngay |
| **Đọc thuật ngữ kỹ thuật** | Đọc sai từ viết tắt (`2PC`, `WAL`, `gRPC`) | Có từ điển phát âm riêng `configs/pronunciation.json` (chữ hiển thị giữ nguyên) |
| **Chi phí bắt đầu** | Thuê bao SaaS hàng tháng | **0 đồng** với Edge TTS hoặc VieNeu-TTS chạy offline |
| **Phân phối ôn bài** | Tải tay, lưu rời rạc | Tùy chọn tự động đăng lên kênh Telegram học tập riêng tư |

---

## Cách hoạt động: Brain + Muscle

```mermaid
flowchart LR
    A["Slide PDF / Markdown"] -->|"studytok extract<br/>(pypdfium2 + Pillow)"| B["text.md + Ảnh Slide PNG"]
    B -->|"Brain: Coding Agent<br/>(skills/studytok/)"| C["storyboard.json<br/>(Pydantic v2 + Zod)"]
    C -->|"studytok tts<br/>(VieNeu / Gemini / GCP / Edge)"| D["Audio từng cue +<br/>timeline.json"]
    D -->|"studytok qa / render<br/>(Remotion 4 SVG)"| E["Video MP4 1080×1920"]
    E -.->|"studytok publish<br/>(tùy chọn)"| F["Telegram Channel"]
```

- **Hợp đồng dữ liệu kép (Dual Contract):** [`engine/studytok/domain/models.py`](engine/studytok/domain/models.py) (Pydantic v2) và [`studio/src/schema/timeline.ts`](studio/src/schema/timeline.ts) (Zod) đồng bộ 1-1 — lỗi sơ đồ, thiếu node, hay dòng code quá dài đều bị chặn ngay trước khi render.
- **Kiểm tra thị giác trước khi render nặng:** `studytok qa` xuất sẵn các khung hình đại diện (theo scene hoặc theo từng bước) để bạn hoặc Agent soi lỗi bố cục trước khi xuất MP4.

---

## Các Scene Template dựng sẵn

<p align="center">
  <img src="docs/assets/frame-anatomy.png" alt="Giải phẫu một khung hình 9:16 của StudyTok" width="100%" />
</p>

Mỗi video được lắp ghép từ 7 template 9:16 chuyên biệt cho giảng dạy kỹ thuật:

| Template | Vai trò sư phạm |
|---|---|
| `HookCard` | Mở đầu bằng câu hỏi gắt, sự cố thực tế hoặc tình huống gây tò mò |
| `FlowDiagram` | Sơ đồ kiến trúc/giao thức chạy từng bước, highlight đồng bộ theo câu đọc |
| `ConceptCard` | Giải thích bản chất, các ý cốt lõi kèm khối code highlight cú pháp |
| `TradeOffSplit` | So sánh 2 cột (ví dụ: *2PC vs Saga*) kèm kết luận chọn lựa (Verdict) |
| `ExamTrapCard` | Bóc tách các bẫy hiểu nhầm / bẫy đề thi phổ biến và lật lại đáp án đúng |
| `SlideFigureCard` | Cắt và phóng to trực tiếp hình/sơ đồ gốc từ slide bài giảng của bạn |
| `TakeawayCard` | Chốt quy tắc cốt lõi, *Khi nên dùng / Khi nên tránh* và gợi mở tập tiếp theo |

---

## Chạy thử nhanh trong 5 phút (0 đồng)

Chạy ngay trên storyboard mẫu Two-Phase Commit (`examples/2pc_storyboard.json`) với **Edge TTS** — không cần API key hay tài khoản trả phí.

### Yêu cầu môi trường
- **Python** `>= 3.12`
- **Node.js** `>= 20` và **pnpm**

### 1. Clone & cài đặt

**macOS / Linux:**
```bash
git clone https://github.com/khoapham05-dev/StudyTok.git
cd StudyTok
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pnpm --dir studio install
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/khoapham05-dev/StudyTok.git
cd StudyTok
py -3.12 -m venv .venv
.\.venv\Scripts\pip.exe install -e ".[dev]"
pnpm --dir studio install
```

### 2. Kiểm định, tạo giọng đọc và render video mẫu

**macOS / Linux:**
```bash
studytok validate examples/2pc_storyboard.json
studytok tts examples/2pc_storyboard.json --provider edge
studytok render outputs/db-2pc-blocking/timeline.json
```

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\studytok.exe validate examples/2pc_storyboard.json
.\.venv\Scripts\studytok.exe tts examples/2pc_storyboard.json --provider edge
.\.venv\Scripts\studytok.exe render outputs/db-2pc-blocking/timeline.json
```

Video MP4 1080×1920 đầu ra sẽ nằm trong `outputs/db-2pc-blocking/`.

*(Hoặc chạy gọn 1 lệnh: `studytok build examples/2pc_storyboard.json --provider edge`.)*

---

## Dùng Coding Agent Skill

StudyTok đi kèm bộ quy trình chuẩn cho Coding Agent tại [`skills/studytok/`](skills/studytok/) (dùng được với **Claude Code**, **Codex**, **Cursor**, **Antigravity**...):

1. **Trích xuất slide PDF hoặc ghi chú Markdown:**
   ```bash
   studytok extract path/to/lecture.pdf --out outputs/my-course/extracted
   ```
   Các trang có ảnh hoặc sơ đồ vector sẽ tự động được xuất sang PNG để Agent *nhìn thấy trực tiếp* sơ đồ thay vì chỉ đọc text thô.
2. **Kích hoạt skill:** Trỏ Coding Agent tới [`skills/studytok/SKILL.md`](skills/studytok/SKILL.md) và thư mục `outputs/my-course/extracted`. Agent sẽ tự động:
   - Đề xuất danh sách chủ đề vi mô (**Checkpoint 1**),
   - Viết kịch bản và tự chấm theo rubric sư phạm (**Checkpoint 2**),
   - Xuất file `storyboard.json` hợp lệ.
3. **Render & xuất bản:** Chạy `studytok build <storyboard.json>` để tổng hợp giọng đọc, chụp khung hình QA, render MP4 và tùy chọn đăng lên Telegram.

---

## Các TTS Provider được hỗ trợ

Cấu hình key trong `.env` (sao chép từ [`.env.example`](.env.example)):

| Provider | Cờ CLI | Chi phí / Chế độ | Phù hợp cho |
|---|---|---|---|
| **Edge TTS** | `--provider edge` | Miễn phí, không cần key | Chạy thử nhanh và kiểm thử |
| **VieNeu-TTS** | `--provider vieneu` | Miễn phí, chạy offline 100% | Giọng tiếng Việt tự nhiên không giới hạn quota (`pip install -e ".[vieneu]"`) |
| **Gemini 2.5 Flash TTS** | `--provider gemini` | Free tier / API key | Giọng đọc công nghệ giàu cảm xúc; hỗ trợ xoay vòng nhiều key (`GEMINI_API_KEYS`) |
| **GCP Chirp 3 HD** | `--provider gcp` | GCP free tier / trả phí | Giọng studio đa ngôn ngữ độ rõ cao |
| **gTTS** | `--provider gtts` | Miễn phí | Dự phòng tối giản không cần cấu hình |

> **Mẹo:** Tùy chỉnh [`configs/pronunciation.json`](configs/pronunciation.json) để giọng đọc phát âm chuẩn các thuật ngữ viết tắt (`2PC`, `WAL`, `ACID`, `gRPC`) mà không làm thay đổi chữ hiển thị trên màn hình.

---

## Danh sách lệnh CLI

| Lệnh | Chức năng |
|---|---|
| `studytok extract <source>` | Trích xuất PDF/Markdown thành `text.md`, `slides_meta.json` và ảnh slide PNG |
| `studytok validate <storyboard>` | Kiểm định `storyboard.json` theo Pydantic v2 và ràng buộc đồ thị sơ đồ |
| `studytok tts <storyboard>` | Tổng hợp audio từng câu (có cache) và sinh `timeline.json` |
| `studytok qa <timeline>` | Render ảnh PNG đại diện (`--mode per-scene` hoặc `steps`) để kiểm tra thị giác |
| `studytok render <timeline>` | Render video MP4 1080×1920 (H.264) bằng Remotion 4 |
| `studytok publish <video>` | Đăng video lên Telegram Channel kèm kiểm tra chống đăng trùng (idempotency) |
| `studytok build <storyboard>` | Chạy trọn luồng: `validate -> tts -> qa -> render -> (publish)` |

---

## Kiểm thử & Phát triển

```bash
# Unit tests Python
pytest engine/tests -v

# Lint Python
ruff check engine

# Kiểm tra TypeScript cho Remotion Studio
pnpm --dir studio exec tsc --noEmit
```

---

## Giấy phép & Lưu ý thư viện bên thứ ba

Mã nguồn StudyTok được phát hành theo **[MIT License](LICENSE)**.

### Lưu ý quan trọng về license bên thứ ba
- **Remotion 4 (`studio/`):** Sử dụng [Remotion License](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) — miễn phí cho cá nhân, tổ chức phi lợi nhuận và công ty lợi nhuận tối đa 3 nhân sự. Doanh nghiệp lớn hơn cần mua Remotion Company License.
- **PDF & Audio:** `pypdfium2` (Apache-2.0 / BSD-3-Clause), `Pillow` (MIT-CMU) và `tinytag` (MIT).
- **TTS Adapters:** `edge-tts` (LGPL-3.0); `vieneu` (Apache-2.0 — trọng số model tải từ Hugging Face có thể áp dụng điều khoản riêng của model).
