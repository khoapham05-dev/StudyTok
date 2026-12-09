"""Pydantic v2 contracts for StudyTok storyboards and rendered timelines."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

BeatType = Literal["hook", "core", "tradeoff", "takeaway"]
TransitionType = Literal["fade", "slide_left", "none"]
AccentColor = Literal["cyan", "amber", "rose", "emerald"]
NodeKind = Literal["client", "service", "db", "queue", "coordinator", "external"]
EdgeStyle = Literal["solid", "dashed"]
NodeState = Literal["idle", "active", "success", "error", "locked"]
TradeOffTone = Literal["pros", "cons", "neutral"]
BulletIcon = Literal["bolt", "check", "warning", "lock", "info", "arrow"]

MAX_CODE_LINES = 8
MAX_CODE_LINE_LENGTH = 38
MAX_TRADEOFF_POINT_LENGTH = 58
MAX_TAKEAWAY_ITEM_LENGTH = 55

_TRADEOFF_FOCUS_TARGETS = frozenset({"left", "right", "verdict"})
_TAKEAWAY_FOCUS_TARGETS = frozenset({"rule", "use", "avoid", "next"})
_EXAM_TRAP_FOCUS_TARGETS = frozenset({"myth", "why", "truth"})


def _validate_focus_targets(
    items: list[NarrationLine] | list[TimelineCue],
    allowed: set[str] | frozenset[str],
    item_label: str,
    template_name: str,
) -> None:
    for idx, item in enumerate(items):
        if item.focus_target is None:
            continue
        if not allowed:
            raise ValueError(
                f"{item_label}[{idx}].focus_target is not supported for {template_name} scenes"
            )
        if item.focus_target not in allowed:
            raise ValueError(
                f"{item_label}[{idx}].focus_target='{item.focus_target}' "
                f"is not valid for {template_name} (allowed: {sorted(allowed)})"
            )


def _validate_string_list_lengths(
    items: list[str],
    max_length: int,
    field_name: str,
) -> list[str]:
    for idx, item in enumerate(items):
        if not item.strip():
            raise ValueError(f"{field_name}[{idx}] must not be empty")
        if len(item) > max_length:
            raise ValueError(
                f"{field_name}[{idx}] exceeds max length of {max_length} chars ({len(item)})"
            )
    return items


class HookCardProps(BaseModel):
    kicker: str = Field(..., min_length=1, max_length=35)
    headline: str = Field(..., min_length=1, max_length=65)
    subheadline: str = Field(..., min_length=1, max_length=90)
    call_to_action: str | None = Field(default=None, max_length=50)
    accent: AccentColor = "cyan"


class FlowNode(BaseModel):
    id: str = Field(..., min_length=1, max_length=32)
    label: str = Field(..., min_length=1, max_length=22)
    sublabel: str | None = Field(default=None, max_length=24)
    kind: NodeKind
    row: int = Field(..., ge=0, le=4)
    col: int = Field(..., ge=0, le=2)


class FlowEdge(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str = Field(..., min_length=1, max_length=32)
    from_node: str = Field(..., alias="from", min_length=1, max_length=32)
    to: str = Field(..., min_length=1, max_length=32)
    label: str = Field(default="", max_length=18)
    style: EdgeStyle = "solid"


class FlowStep(BaseModel):
    step_index: int = Field(..., ge=0)
    step_label: str = Field(..., min_length=1, max_length=60)
    active_nodes: list[str] = Field(default_factory=list)
    active_edges: list[str] = Field(default_factory=list)
    packet_edges: list[str] = Field(default_factory=list)
    node_states: dict[str, NodeState] = Field(default_factory=dict)


class FlowDiagramProps(BaseModel):
    title: str = Field(..., min_length=1, max_length=50)
    nodes: list[FlowNode] = Field(..., min_length=2, max_length=6)
    edges: list[FlowEdge] = Field(default_factory=list, max_length=12)
    steps: list[FlowStep] = Field(..., min_length=1, max_length=6)

    @model_validator(mode="after")
    def validate_graph_integrity(self) -> FlowDiagramProps:
        node_ids: set[str] = set()
        coords: set[tuple[int, int]] = set()
        for node in self.nodes:
            if node.id in node_ids:
                raise ValueError(f"Duplicate FlowNode id '{node.id}'")
            node_ids.add(node.id)

            pos = (node.row, node.col)
            if pos in coords:
                raise ValueError(f"Duplicate FlowNode grid position {pos}")
            coords.add(pos)

        edge_ids: set[str] = set()
        for edge in self.edges:
            if edge.id in edge_ids:
                raise ValueError(f"Duplicate FlowEdge id '{edge.id}'")
            edge_ids.add(edge.id)
            if edge.from_node not in node_ids:
                raise ValueError(
                    f"Edge '{edge.id}' references unknown from node '{edge.from_node}'"
                )
            if edge.to not in node_ids:
                raise ValueError(f"Edge '{edge.id}' references unknown to node '{edge.to}'")

        step_indices: set[int] = set()
        for step in self.steps:
            if step.step_index in step_indices:
                raise ValueError(f"Duplicate FlowStep step_index {step.step_index}")
            step_indices.add(step.step_index)

            for nid in step.active_nodes:
                if nid not in node_ids:
                    raise ValueError(
                        f"Step {step.step_index} references unknown active_node '{nid}'"
                    )
            for eid in step.active_edges:
                if eid not in edge_ids:
                    raise ValueError(
                        f"Step {step.step_index} references unknown active_edge '{eid}'"
                    )
            for eid in step.packet_edges:
                if eid not in edge_ids:
                    raise ValueError(
                        f"Step {step.step_index} references unknown packet_edge '{eid}'"
                    )
            for nid in step.node_states:
                if nid not in node_ids:
                    raise ValueError(
                        f"Step {step.step_index} references unknown node_state '{nid}'"
                    )

        return self


class TradeOffColumn(BaseModel):
    label: str = Field(..., min_length=1, max_length=30)
    badge: str = Field(..., min_length=1, max_length=30)
    tone: TradeOffTone
    points: list[str] = Field(..., min_length=2, max_length=4)

    @field_validator("points")
    @classmethod
    def validate_points(cls, value: list[str]) -> list[str]:
        return _validate_string_list_lengths(value, MAX_TRADEOFF_POINT_LENGTH, "points")


class TradeOffSplitProps(BaseModel):
    title: str = Field(..., min_length=1, max_length=50)
    left: TradeOffColumn
    right: TradeOffColumn
    verdict: str = Field(..., min_length=1, max_length=90)


class ConceptBullet(BaseModel):
    icon: BulletIcon = "check"
    text: str = Field(..., min_length=1, max_length=65)


class CodeSnippet(BaseModel):
    language: str = Field(..., min_length=1, max_length=20)
    code: str = Field(..., min_length=1)
    highlight_lines: list[int] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_code_bounds(self) -> CodeSnippet:
        lines = self.code.splitlines()
        if not lines or len(lines) > MAX_CODE_LINES:
            raise ValueError(
                f"code_snippet.code must have 1..{MAX_CODE_LINES} lines (got {len(lines)})"
            )
        for idx, line in enumerate(lines, start=1):
            if len(line) > MAX_CODE_LINE_LENGTH:
                raise ValueError(
                    f"code_snippet.code line {idx} exceeds "
                    f"{MAX_CODE_LINE_LENGTH} chars ({len(line)})"
                )
        for line_no in self.highlight_lines:
            if line_no < 1 or line_no > len(lines):
                raise ValueError(
                    f"highlight_lines entry {line_no} is out of range 1..{len(lines)}"
                )
        return self


class ConceptCardProps(BaseModel):
    title: str = Field(..., min_length=1, max_length=50)
    summary: str = Field(..., min_length=1, max_length=120)
    bullets: list[ConceptBullet] = Field(default_factory=list, max_length=4)
    code_snippet: CodeSnippet | None = None


class TakeawayCardProps(BaseModel):
    title: str = Field(..., min_length=1, max_length=50)
    core_rule: str = Field(..., min_length=1, max_length=115)
    when_to_use: list[str] = Field(default_factory=list, max_length=2)
    when_to_avoid: list[str] = Field(default_factory=list, max_length=2)
    next_topic_hint: str | None = Field(default=None, max_length=80)

    @field_validator("when_to_use")
    @classmethod
    def validate_when_to_use(cls, value: list[str]) -> list[str]:
        return _validate_string_list_lengths(value, MAX_TAKEAWAY_ITEM_LENGTH, "when_to_use")

    @field_validator("when_to_avoid")
    @classmethod
    def validate_when_to_avoid(cls, value: list[str]) -> list[str]:
        return _validate_string_list_lengths(value, MAX_TAKEAWAY_ITEM_LENGTH, "when_to_avoid")


class ExamTrapCardProps(BaseModel):
    title: str = Field(..., min_length=1, max_length=55)
    myth_label: str = Field(default="NGỘ NHẬN PHỔ BIẾN", min_length=1, max_length=30)
    myth: str = Field(..., min_length=1, max_length=100)
    truth_label: str = Field(default="CƠ CHẾ THẬT", min_length=1, max_length=30)
    truth: str = Field(..., min_length=1, max_length=115)
    why_it_breaks: str = Field(..., min_length=1, max_length=115)
    real_world_example: str | None = Field(default=None, min_length=1, max_length=85)


class SlideFigureRegion(BaseModel):
    id: str = Field(..., min_length=1, max_length=32)
    label: str = Field(..., min_length=1, max_length=80)
    x: float = Field(..., ge=0.0, le=100.0)
    y: float = Field(..., ge=0.0, le=100.0)
    w: float = Field(..., gt=0.0, le=100.0)
    h: float = Field(..., gt=0.0, le=100.0)
    zoom: float = Field(default=1.0, ge=1.0, le=3.5)
    color: AccentColor = "cyan"


class SlideFigureCardProps(BaseModel):
    title: str = Field(..., min_length=1, max_length=60)
    badge: str | None = Field(default=None, min_length=1, max_length=32)
    image_src: str = Field(..., min_length=1)
    caption: str | None = Field(default=None, min_length=1, max_length=150)
    regions: list[SlideFigureRegion] = Field(default_factory=list, max_length=8)

    @field_validator("image_src")
    @classmethod
    def validate_image_posix_path(cls, value: str) -> str:
        if "\\" in value or value.startswith("/"):
            raise ValueError(f"image_src must be a POSIX relative path, got '{value}'")
        return value

    @model_validator(mode="after")
    def validate_unique_region_ids(self) -> SlideFigureCardProps:
        seen: set[str] = set()
        for region in self.regions:
            if region.id in seen:
                raise ValueError(f"Duplicate SlideFigureRegion id '{region.id}'")
            seen.add(region.id)
        return self


class NarrationLine(BaseModel):
    text: str = Field(..., min_length=1, max_length=180)
    spoken_text: str | None = Field(default=None, min_length=1, max_length=240)
    pause_after_ms: int | None = Field(default=None, ge=0, le=3000)
    highlight_step: int | None = Field(default=None, ge=0)
    focus_target: str | None = Field(default=None, min_length=1, max_length=32)


class TTSOverride(BaseModel):
    voice: str | None = None
    speaking_rate: float = Field(default=1.0, ge=0.5, le=2.0)


class _StoryboardSceneBase(BaseModel):
    id: str = Field(..., min_length=1, max_length=32)
    beat: BeatType
    transition_out: TransitionType = "fade"
    narration_lines: list[NarrationLine] = Field(..., min_length=1, max_length=10)


class _NonFlowStoryboardScene(_StoryboardSceneBase):
    @model_validator(mode="after")
    def disallow_highlight_step(self) -> _NonFlowStoryboardScene:
        for idx, line in enumerate(self.narration_lines):
            if line.highlight_step is not None:
                raise ValueError(
                    f"narration_lines[{idx}].highlight_step is only valid for FlowDiagram scenes"
                )
        return self


class HookCardScene(_NonFlowStoryboardScene):
    template: Literal["HookCard"] = "HookCard"
    props: HookCardProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> HookCardScene:
        _validate_focus_targets(self.narration_lines, frozenset(), "narration_lines", "HookCard")
        return self


class FlowDiagramScene(_StoryboardSceneBase):
    template: Literal["FlowDiagram"] = "FlowDiagram"
    props: FlowDiagramProps

    @model_validator(mode="after")
    def validate_highlight_steps(self) -> FlowDiagramScene:
        valid_steps = {step.step_index for step in self.props.steps}
        for idx, line in enumerate(self.narration_lines):
            if line.highlight_step is not None and line.highlight_step not in valid_steps:
                raise ValueError(
                    f"narration_lines[{idx}].highlight_step={line.highlight_step} "
                    f"not found in steps {sorted(valid_steps)}"
                )
        _validate_focus_targets(
            self.narration_lines, frozenset(), "narration_lines", "FlowDiagram"
        )
        return self


class TradeOffSplitScene(_NonFlowStoryboardScene):
    template: Literal["TradeOffSplit"] = "TradeOffSplit"
    props: TradeOffSplitProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> TradeOffSplitScene:
        _validate_focus_targets(
            self.narration_lines, _TRADEOFF_FOCUS_TARGETS, "narration_lines", "TradeOffSplit"
        )
        return self


class ConceptCardScene(_NonFlowStoryboardScene):
    template: Literal["ConceptCard"] = "ConceptCard"
    props: ConceptCardProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> ConceptCardScene:
        allowed = {"summary", "code"} | {f"bullet:{i}" for i in range(len(self.props.bullets))}
        _validate_focus_targets(self.narration_lines, allowed, "narration_lines", "ConceptCard")
        return self


class TakeawayCardScene(_NonFlowStoryboardScene):
    template: Literal["TakeawayCard"] = "TakeawayCard"
    props: TakeawayCardProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> TakeawayCardScene:
        _validate_focus_targets(
            self.narration_lines, _TAKEAWAY_FOCUS_TARGETS, "narration_lines", "TakeawayCard"
        )
        return self


class ExamTrapCardScene(_NonFlowStoryboardScene):
    template: Literal["ExamTrapCard"] = "ExamTrapCard"
    props: ExamTrapCardProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> ExamTrapCardScene:
        _validate_focus_targets(
            self.narration_lines, _EXAM_TRAP_FOCUS_TARGETS, "narration_lines", "ExamTrapCard"
        )
        return self


class SlideFigureCardScene(_NonFlowStoryboardScene):
    template: Literal["SlideFigureCard"] = "SlideFigureCard"
    props: SlideFigureCardProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> SlideFigureCardScene:
        allowed = {"overview"} | {f"region:{r.id}" for r in self.props.regions}
        _validate_focus_targets(
            self.narration_lines, allowed, "narration_lines", "SlideFigureCard"
        )
        return self


StoryboardScene = Annotated[
    HookCardScene
    | FlowDiagramScene
    | TradeOffSplitScene
    | ConceptCardScene
    | TakeawayCardScene
    | ExamTrapCardScene
    | SlideFigureCardScene,
    Field(discriminator="template"),
]


class Storyboard(BaseModel):
    schema_version: Literal["1.0"] = "1.0"
    topic_id: str = Field(..., min_length=1, max_length=64, pattern=r"^[a-z0-9][a-z0-9-_]*$")
    course: str = Field(..., min_length=1, max_length=60)
    module: str = Field(..., min_length=1, max_length=60)
    title: str = Field(..., min_length=1, max_length=90)
    tags: list[str] = Field(default_factory=list, max_length=8)
    target_duration_sec: int = Field(default=60, ge=20, le=600)
    tts_override: TTSOverride | None = None
    scenes: list[StoryboardScene] = Field(..., min_length=1, max_length=24)

    @model_validator(mode="after")
    def validate_unique_scene_ids(self) -> Storyboard:
        seen: set[str] = set()
        for scene in self.scenes:
            if scene.id in seen:
                raise ValueError(f"Duplicate scene id '{scene.id}'")
            seen.add(scene.id)
        return self


class TimelineCue(BaseModel):
    cue_id: str = Field(..., min_length=1, max_length=48)
    text: str = Field(..., min_length=1, max_length=180)
    spoken_text: str = Field(..., min_length=1, max_length=240)
    audio_src: str = Field(..., min_length=1)
    duration_ms: int = Field(..., gt=0)
    start_frame_in_scene: int = Field(..., ge=0)
    audio_duration_frames: int = Field(..., gt=0)
    duration_frames: int = Field(..., gt=0)
    highlight_step: int | None = Field(default=None, ge=0)
    focus_target: str | None = Field(default=None, min_length=1, max_length=32)

    @field_validator("audio_src")
    @classmethod
    def validate_posix_relative_path(cls, value: str) -> str:
        if "\\" in value or value.startswith("/"):
            raise ValueError(f"audio_src must be a POSIX relative path, got '{value}'")
        return value


class _TimelineSceneBase(BaseModel):
    id: str = Field(..., min_length=1, max_length=32)
    beat: BeatType
    start_frame: int = Field(..., ge=0)
    duration_frames: int = Field(..., gt=0)
    transition_out: TransitionType = "fade"
    transition_out_frames: int = Field(default=0, ge=0)
    cues: list[TimelineCue] = Field(..., min_length=1)


class HookCardTimelineScene(_TimelineSceneBase):
    template: Literal["HookCard"] = "HookCard"
    props: HookCardProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> HookCardTimelineScene:
        _validate_focus_targets(self.cues, frozenset(), "cues", "HookCard")
        return self


class FlowDiagramTimelineScene(_TimelineSceneBase):
    template: Literal["FlowDiagram"] = "FlowDiagram"
    props: FlowDiagramProps

    @model_validator(mode="after")
    def validate_cue_highlight_steps(self) -> FlowDiagramTimelineScene:
        valid_steps = {step.step_index for step in self.props.steps}
        for idx, cue in enumerate(self.cues):
            if cue.highlight_step is not None and cue.highlight_step not in valid_steps:
                raise ValueError(
                    f"cues[{idx}].highlight_step={cue.highlight_step} "
                    f"not found in steps {sorted(valid_steps)}"
                )
        _validate_focus_targets(self.cues, frozenset(), "cues", "FlowDiagram")
        return self


class TradeOffSplitTimelineScene(_TimelineSceneBase):
    template: Literal["TradeOffSplit"] = "TradeOffSplit"
    props: TradeOffSplitProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> TradeOffSplitTimelineScene:
        _validate_focus_targets(self.cues, _TRADEOFF_FOCUS_TARGETS, "cues", "TradeOffSplit")
        return self


class ConceptCardTimelineScene(_TimelineSceneBase):
    template: Literal["ConceptCard"] = "ConceptCard"
    props: ConceptCardProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> ConceptCardTimelineScene:
        allowed = {"summary", "code"} | {f"bullet:{i}" for i in range(len(self.props.bullets))}
        _validate_focus_targets(self.cues, allowed, "cues", "ConceptCard")
        return self


class TakeawayCardTimelineScene(_TimelineSceneBase):
    template: Literal["TakeawayCard"] = "TakeawayCard"
    props: TakeawayCardProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> TakeawayCardTimelineScene:
        _validate_focus_targets(self.cues, _TAKEAWAY_FOCUS_TARGETS, "cues", "TakeawayCard")
        return self


class ExamTrapCardTimelineScene(_TimelineSceneBase):
    template: Literal["ExamTrapCard"] = "ExamTrapCard"
    props: ExamTrapCardProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> ExamTrapCardTimelineScene:
        _validate_focus_targets(self.cues, _EXAM_TRAP_FOCUS_TARGETS, "cues", "ExamTrapCard")
        return self


class SlideFigureCardTimelineScene(_TimelineSceneBase):
    template: Literal["SlideFigureCard"] = "SlideFigureCard"
    props: SlideFigureCardProps

    @model_validator(mode="after")
    def validate_focus_target(self) -> SlideFigureCardTimelineScene:
        allowed = {"overview"} | {f"region:{r.id}" for r in self.props.regions}
        _validate_focus_targets(self.cues, allowed, "cues", "SlideFigureCard")
        return self


TimelineScene = Annotated[
    HookCardTimelineScene
    | FlowDiagramTimelineScene
    | TradeOffSplitTimelineScene
    | ConceptCardTimelineScene
    | TakeawayCardTimelineScene
    | ExamTrapCardTimelineScene
    | SlideFigureCardTimelineScene,
    Field(discriminator="template"),
]


class Timeline(BaseModel):
    schema_version: Literal["1.0"] = "1.0"
    topic_id: str = Field(..., min_length=1, max_length=64, pattern=r"^[a-z0-9][a-z0-9-_]*$")
    course: str = Field(..., min_length=1, max_length=60)
    module: str = Field(..., min_length=1, max_length=60)
    title: str = Field(..., min_length=1, max_length=90)
    tags: list[str] = Field(default_factory=list, max_length=8)
    fps: int = Field(default=30, gt=0)
    width: int = Field(default=1080, gt=0)
    height: int = Field(default=1920, gt=0)
    total_duration_frames: int = Field(..., gt=0)
    total_duration_sec: float = Field(..., gt=0)
    tts_provider_used: str = Field(..., min_length=1)
    scenes: list[TimelineScene] = Field(..., min_length=1)
