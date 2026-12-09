"""Unit tests for Pydantic v2 Storyboard and Timeline contracts."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from studytok.domain.models import (
    CodeSnippet,
    ConceptBullet,
    ConceptCardProps,
    ConceptCardScene,
    ExamTrapCardProps,
    ExamTrapCardScene,
    FlowDiagramProps,
    FlowDiagramScene,
    FlowEdge,
    FlowNode,
    FlowStep,
    HookCardProps,
    HookCardScene,
    NarrationLine,
    Storyboard,
    TakeawayCardProps,
    TakeawayCardScene,
    TimelineCue,
    TradeOffColumn,
    TradeOffSplitProps,
    TradeOffSplitScene,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_STORYBOARD = REPO_ROOT / "examples" / "2pc_storyboard.json"
EXAM_TRAP_STORYBOARD = REPO_ROOT / "examples" / "exam_trap_demo_storyboard.json"


def test_example_2pc_storyboard_validates() -> None:
    raw = SAMPLE_STORYBOARD.read_text(encoding="utf-8")
    storyboard = Storyboard.model_validate_json(raw)

    assert storyboard.topic_id == "db-2pc-blocking"
    assert len(storyboard.scenes) == 5
    assert storyboard.tags == ["2PC", "Atomicity", "Database", "DistributedSystems"]


def test_flow_edge_serializes_from_alias() -> None:
    edge = FlowEdge(id="e1", from_node="coord", to="p1", label="Prepare")
    dumped = json.loads(edge.model_dump_json(by_alias=True))
    assert dumped["from"] == "coord"
    assert "from_node" not in dumped


def test_flow_diagram_rejects_duplicate_grid_position() -> None:
    with pytest.raises(ValidationError, match="Duplicate FlowNode grid position"):
        FlowDiagramProps(
            title="Test",
            nodes=[
                FlowNode(id="a", label="Node A", kind="service", row=1, col=1),
                FlowNode(id="b", label="Node B", kind="db", row=1, col=1),
            ],
            edges=[],
            steps=[FlowStep(step_index=0, step_label="Init")],
        )


def test_flow_diagram_rejects_unknown_edge_node() -> None:
    with pytest.raises(ValidationError, match="unknown to node"):
        FlowDiagramProps(
            title="Test",
            nodes=[
                FlowNode(id="a", label="Node A", kind="service", row=0, col=0),
                FlowNode(id="b", label="Node B", kind="db", row=1, col=1),
            ],
            edges=[FlowEdge(id="e1", from_node="a", to="missing")],
            steps=[FlowStep(step_index=0, step_label="Init")],
        )


def test_non_flow_scene_disallows_highlight_step() -> None:
    with pytest.raises(ValidationError, match="only valid for FlowDiagram"):
        HookCardScene(
            id="s1",
            beat="hook",
            narration_lines=[NarrationLine(text="Hello", highlight_step=0)],
            props=HookCardProps(
                kicker="TEST",
                headline="Headline",
                subheadline="Subheadline",
            ),
        )


def test_code_snippet_rejects_long_line() -> None:
    with pytest.raises(ValidationError, match="exceeds 38 chars"):
        CodeSnippet(language="python", code="x = '" + "a" * 40 + "'")


def test_timeline_cue_rejects_windows_backslash_audio_src() -> None:
    with pytest.raises(ValidationError, match="POSIX relative path"):
        TimelineCue(
            cue_id="s1_c01",
            text="Hello",
            spoken_text="Hello",
            audio_src=r"runs\topic\s1_c01.mp3",
            duration_ms=1000,
            start_frame_in_scene=6,
            audio_duration_frames=30,
            duration_frames=35,
        )


def test_example_exam_trap_demo_storyboard_validates() -> None:
    raw = EXAM_TRAP_STORYBOARD.read_text(encoding="utf-8")
    storyboard = Storyboard.model_validate_json(raw)

    assert storyboard.topic_id == "cap-theorem-exam-trap"
    assert len(storyboard.scenes) == 4
    assert storyboard.scenes[1].template == "ExamTrapCard"
    assert storyboard.scenes[1].narration_lines[0].focus_target == "myth"
    assert storyboard.scenes[1].narration_lines[0].pause_after_ms == 1600


def test_exam_trap_card_defaults_and_valid_focus_targets() -> None:
    scene = ExamTrapCardScene(
        id="s2",
        beat="core",
        narration_lines=[
            NarrationLine(text="Myth line", focus_target="myth"),
            NarrationLine(text="Why line", focus_target="why"),
            NarrationLine(text="Truth line", focus_target="truth"),
        ],
        props=ExamTrapCardProps(
            title="CAP Trap",
            myth="Pick any 2 of 3",
            truth="Pick C or A only on partition",
            why_it_breaks="Partitions cannot be disabled",
        ),
    )

    assert scene.props.myth_label == "NGỘ NHẬN PHỔ BIẾN"
    assert scene.props.truth_label == "CƠ CHẾ THẬT"
    assert scene.props.real_world_example is None


def test_focus_target_valid_for_concept_tradeoff_takeaway() -> None:
    concept = ConceptCardScene(
        id="c1",
        beat="core",
        narration_lines=[
            NarrationLine(text="Summary", focus_target="summary"),
            NarrationLine(text="First bullet", focus_target="bullet:0"),
            NarrationLine(text="Code", focus_target="code"),
        ],
        props=ConceptCardProps(
            title="Concept",
            summary="Summary text",
            bullets=[ConceptBullet(text="Point 1")],
        ),
    )
    assert [line.focus_target for line in concept.narration_lines] == [
        "summary",
        "bullet:0",
        "code",
    ]

    tradeoff = TradeOffSplitScene(
        id="t1",
        beat="tradeoff",
        narration_lines=[
            NarrationLine(text="Left", focus_target="left"),
            NarrationLine(text="Right", focus_target="right"),
            NarrationLine(text="Verdict", focus_target="verdict"),
        ],
        props=TradeOffSplitProps(
            title="A vs B",
            left=TradeOffColumn(label="A", badge="Fast", tone="pros", points=["P1", "P2"]),
            right=TradeOffColumn(label="B", badge="Safe", tone="neutral", points=["Q1", "Q2"]),
            verdict="Depends on workload",
        ),
    )
    assert len(tradeoff.narration_lines) == 3

    takeaway = TakeawayCardScene(
        id="k1",
        beat="takeaway",
        narration_lines=[
            NarrationLine(text="Rule", focus_target="rule"),
            NarrationLine(text="Use", focus_target="use"),
            NarrationLine(text="Avoid", focus_target="avoid"),
            NarrationLine(text="Next", focus_target="next"),
        ],
        props=TakeawayCardProps(title="Takeaway", core_rule="Core rule"),
    )
    assert len(takeaway.narration_lines) == 4


def test_focus_target_rejects_invalid_and_unsupported_templates() -> None:
    with pytest.raises(ValidationError, match="not valid for ConceptCard"):
        ConceptCardScene(
            id="c1",
            beat="core",
            narration_lines=[NarrationLine(text="Out of range", focus_target="bullet:1")],
            props=ConceptCardProps(
                title="Concept",
                summary="Summary",
                bullets=[ConceptBullet(text="Only bullet 0")],
            ),
        )

    with pytest.raises(ValidationError, match="not valid for ExamTrapCard"):
        ExamTrapCardScene(
            id="e1",
            beat="core",
            narration_lines=[NarrationLine(text="Bad", focus_target="summary")],
            props=ExamTrapCardProps(
                title="Trap",
                myth="Myth",
                truth="Truth",
                why_it_breaks="Why",
            ),
        )

    with pytest.raises(ValidationError, match="not supported for HookCard"):
        HookCardScene(
            id="h1",
            beat="hook",
            narration_lines=[NarrationLine(text="Hook", focus_target="summary")],
            props=HookCardProps(kicker="K", headline="H", subheadline="S"),
        )

    with pytest.raises(ValidationError, match="not supported for FlowDiagram"):
        FlowDiagramScene(
            id="f1",
            beat="core",
            narration_lines=[NarrationLine(text="Flow", focus_target="summary")],
            props=FlowDiagramProps(
                title="Flow",
                nodes=[
                    FlowNode(id="a", label="A", kind="service", row=0, col=0),
                    FlowNode(id="b", label="B", kind="db", row=1, col=0),
                ],
                edges=[],
                steps=[FlowStep(step_index=0, step_label="Step 0")],
            ),
        )
