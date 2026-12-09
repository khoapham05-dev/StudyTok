import { z } from "zod";

export const BeatTypeSchema = z.enum(["hook", "core", "tradeoff", "takeaway"]);
export const TransitionTypeSchema = z.enum(["fade", "slide_left", "none"]);
export const AccentColorSchema = z.enum(["cyan", "amber", "rose", "emerald"]);
export const NodeKindSchema = z.enum([
  "client",
  "service",
  "db",
  "queue",
  "coordinator",
  "external",
]);
export const EdgeStyleSchema = z.enum(["solid", "dashed"]);
export const NodeStateSchema = z.enum([
  "idle",
  "active",
  "success",
  "error",
  "locked",
]);
export const TradeOffToneSchema = z.enum(["pros", "cons", "neutral"]);
export const BulletIconSchema = z.enum([
  "bolt",
  "check",
  "warning",
  "lock",
  "info",
  "arrow",
]);

export const HookCardPropsSchema = z.object({
  kicker: z.string().min(1).max(35),
  headline: z.string().min(1).max(65),
  subheadline: z.string().min(1).max(90),
  call_to_action: z.string().max(50).nullable().optional(),
  accent: AccentColorSchema.default("cyan"),
});

export const FlowNodeSchema = z.object({
  id: z.string().min(1).max(32),
  label: z.string().min(1).max(22),
  sublabel: z.string().max(24).nullable().optional(),
  kind: NodeKindSchema,
  row: z.number().int().min(0).max(4),
  col: z.number().int().min(0).max(2),
});

export const FlowEdgeSchema = z.object({
  id: z.string().min(1).max(32),
  from: z.string().min(1).max(32),
  to: z.string().min(1).max(32),
  label: z.string().max(18).default(""),
  style: EdgeStyleSchema.default("solid"),
});

export const FlowStepSchema = z.object({
  step_index: z.number().int().min(0),
  step_label: z.string().min(1).max(60),
  active_nodes: z.array(z.string()).default([]),
  active_edges: z.array(z.string()).default([]),
  packet_edges: z.array(z.string()).default([]),
  node_states: z.record(z.string(), NodeStateSchema).default({}),
});

export const FlowDiagramPropsSchema = z.object({
  title: z.string().min(1).max(50),
  nodes: z.array(FlowNodeSchema).min(2).max(6),
  edges: z.array(FlowEdgeSchema).max(12).default([]),
  steps: z.array(FlowStepSchema).min(1).max(6),
});

export const TradeOffColumnSchema = z.object({
  label: z.string().min(1).max(30),
  badge: z.string().min(1).max(30),
  tone: TradeOffToneSchema,
  points: z.array(z.string().min(1).max(58)).min(2).max(4),
});

export const TradeOffSplitPropsSchema = z.object({
  title: z.string().min(1).max(50),
  left: TradeOffColumnSchema,
  right: TradeOffColumnSchema,
  verdict: z.string().min(1).max(90),
});

export const ConceptBulletSchema = z.object({
  icon: BulletIconSchema.default("check"),
  text: z.string().min(1).max(65),
});

export const CodeSnippetSchema = z.object({
  language: z.string().min(1).max(20),
  code: z.string().min(1),
  highlight_lines: z.array(z.number().int().min(1)).default([]),
});

export const ConceptCardPropsSchema = z.object({
  title: z.string().min(1).max(50),
  summary: z.string().min(1).max(120),
  bullets: z.array(ConceptBulletSchema).max(4).default([]),
  code_snippet: CodeSnippetSchema.nullable().optional(),
});

export const TakeawayCardPropsSchema = z.object({
  title: z.string().min(1).max(50),
  core_rule: z.string().min(1).max(115),
  when_to_use: z.array(z.string().min(1).max(55)).max(2).default([]),
  when_to_avoid: z.array(z.string().min(1).max(55)).max(2).default([]),
  next_topic_hint: z.string().max(80).nullable().optional(),
});

export const ExamTrapCardPropsSchema = z.object({
  title: z.string().min(1).max(55),
  myth_label: z.string().min(1).max(30).default("NGỘ NHẬN PHỔ BIẾN"),
  myth: z.string().min(1).max(100),
  truth_label: z.string().min(1).max(30).default("CƠ CHẾ THẬT"),
  truth: z.string().min(1).max(115),
  why_it_breaks: z.string().min(1).max(115),
  real_world_example: z.string().min(1).max(85).nullable().optional(),
});

export const SlideFigureRegionSchema = z.object({
  id: z.string().min(1).max(32),
  label: z.string().min(1).max(80),
  x: z.number().min(0).max(100),
  y: z.number().min(0).max(100),
  w: z.number().positive().max(100),
  h: z.number().positive().max(100),
  zoom: z.number().min(1).max(3.5).default(1),
  color: AccentColorSchema.default("cyan"),
});

export const SlideFigureCardPropsSchema = z.object({
  title: z.string().min(1).max(60),
  badge: z.string().min(1).max(32).nullable().optional(),
  image_src: z.string().min(1),
  caption: z.string().min(1).max(150).nullable().optional(),
  regions: z.array(SlideFigureRegionSchema).max(8).default([]),
});

export const TimelineCueSchema = z.object({
  cue_id: z.string().min(1).max(48),
  text: z.string().min(1).max(180),
  spoken_text: z.string().min(1).max(240),
  audio_src: z.string().min(1),
  duration_ms: z.number().int().positive(),
  start_frame_in_scene: z.number().int().min(0),
  audio_duration_frames: z.number().int().positive(),
  duration_frames: z.number().int().positive(),
  highlight_step: z.number().int().min(0).nullable().optional(),
  focus_target: z.string().min(1).max(32).nullable().optional(),
});

const TimelineSceneBaseShape = {
  id: z.string().min(1).max(32),
  beat: BeatTypeSchema,
  start_frame: z.number().int().min(0),
  duration_frames: z.number().int().positive(),
  transition_out: TransitionTypeSchema.default("fade"),
  transition_out_frames: z.number().int().min(0).default(0),
  cues: z.array(TimelineCueSchema).min(1),
};

export const HookCardTimelineSceneSchema = z.object({
  ...TimelineSceneBaseShape,
  template: z.literal("HookCard"),
  props: HookCardPropsSchema,
});

export const FlowDiagramTimelineSceneSchema = z.object({
  ...TimelineSceneBaseShape,
  template: z.literal("FlowDiagram"),
  props: FlowDiagramPropsSchema,
});

export const TradeOffSplitTimelineSceneSchema = z.object({
  ...TimelineSceneBaseShape,
  template: z.literal("TradeOffSplit"),
  props: TradeOffSplitPropsSchema,
});

export const ConceptCardTimelineSceneSchema = z.object({
  ...TimelineSceneBaseShape,
  template: z.literal("ConceptCard"),
  props: ConceptCardPropsSchema,
});

export const TakeawayCardTimelineSceneSchema = z.object({
  ...TimelineSceneBaseShape,
  template: z.literal("TakeawayCard"),
  props: TakeawayCardPropsSchema,
});

export const ExamTrapCardTimelineSceneSchema = z.object({
  ...TimelineSceneBaseShape,
  template: z.literal("ExamTrapCard"),
  props: ExamTrapCardPropsSchema,
});

export const SlideFigureCardTimelineSceneSchema = z.object({
  ...TimelineSceneBaseShape,
  template: z.literal("SlideFigureCard"),
  props: SlideFigureCardPropsSchema,
});

export const TimelineSceneSchema = z.discriminatedUnion("template", [
  HookCardTimelineSceneSchema,
  FlowDiagramTimelineSceneSchema,
  TradeOffSplitTimelineSceneSchema,
  ConceptCardTimelineSceneSchema,
  TakeawayCardTimelineSceneSchema,
  ExamTrapCardTimelineSceneSchema,
  SlideFigureCardTimelineSceneSchema,
]);

export const TimelineSchema = z.object({
  schema_version: z.literal("1.0"),
  topic_id: z
    .string()
    .min(1)
    .max(64)
    .regex(/^[a-z0-9][a-z0-9-_]*$/),
  course: z.string().min(1).max(60),
  module: z.string().min(1).max(60),
  title: z.string().min(1).max(90),
  tags: z.array(z.string()).max(8).default([]),
  fps: z.number().int().positive().default(30),
  width: z.number().int().positive().default(1080),
  height: z.number().int().positive().default(1920),
  total_duration_frames: z.number().int().positive(),
  total_duration_sec: z.number().positive(),
  tts_provider_used: z.string().min(1),
  scenes: z.array(TimelineSceneSchema).min(1),
});

export type BeatType = z.infer<typeof BeatTypeSchema>;
export type TransitionType = z.infer<typeof TransitionTypeSchema>;
export type AccentColor = z.infer<typeof AccentColorSchema>;
export type NodeKind = z.infer<typeof NodeKindSchema>;
export type NodeState = z.infer<typeof NodeStateSchema>;
export type HookCardProps = z.infer<typeof HookCardPropsSchema>;
export type FlowNode = z.infer<typeof FlowNodeSchema>;
export type FlowEdge = z.infer<typeof FlowEdgeSchema>;
export type FlowStep = z.infer<typeof FlowStepSchema>;
export type FlowDiagramProps = z.infer<typeof FlowDiagramPropsSchema>;
export type TradeOffColumn = z.infer<typeof TradeOffColumnSchema>;
export type TradeOffSplitProps = z.infer<typeof TradeOffSplitPropsSchema>;
export type ConceptCardProps = z.infer<typeof ConceptCardPropsSchema>;
export type TakeawayCardProps = z.infer<typeof TakeawayCardPropsSchema>;
export type ExamTrapCardProps = z.infer<typeof ExamTrapCardPropsSchema>;
export type SlideFigureRegion = z.infer<typeof SlideFigureRegionSchema>;
export type SlideFigureCardProps = z.infer<typeof SlideFigureCardPropsSchema>;
export type TimelineCue = z.infer<typeof TimelineCueSchema>;
export type TimelineScene = z.infer<typeof TimelineSceneSchema>;
export type Timeline = z.infer<typeof TimelineSchema>;
