import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type {
  FlowDiagramProps,
  FlowEdge,
  FlowNode,
  NodeKind,
  NodeState,
} from "../schema/timeline";
import { ACCENT_HEX, COLORS, NODE_STATE_COLORS, SAFE_ZONE } from "../theme/tokens";
import { FONT_FAMILY } from "../theme/fonts";
import { AutoFitText } from "../components/AutoFitText";

interface FlowDiagramComponentProps {
  props: FlowDiagramProps;
  activeStepIndex: number;
  stepProgress: number;
}

const SVG_WIDTH = SAFE_ZONE.contentWidth;
const SVG_HEIGHT = 900;
const NODE_W = 264;
const NODE_H = 136;
const COL_X = [164, 468, 772] as const;

interface Point {
  x: number;
  y: number;
}

const getNodeCenters = (nodes: FlowNode[]): Map<string, Point> => {
  const rows = nodes.map((n) => n.row);
  const minRow = Math.min(...rows);
  const maxRow = Math.max(...rows);
  const rowSpan = Math.max(1, maxRow - minRow);
  const rowStep = rowSpan <= 2 ? 230 : 176;
  const midRow = (minRow + maxRow) / 2;

  const centers = new Map<string, Point>();
  for (const node of nodes) {
    const x = COL_X[node.col] ?? 468;
    const y = SVG_HEIGHT / 2 + (node.row - midRow) * rowStep;
    centers.set(node.id, { x, y });
  }
  return centers;
};

const clipToNodeRect = (center: Point, target: Point, pad = 10): Point => {
  const dx = target.x - center.x;
  const dy = target.y - center.y;
  if (dx === 0 && dy === 0) {
    return center;
  }
  const halfW = NODE_W / 2 + pad;
  const halfH = NODE_H / 2 + pad;
  const scaleX = dx !== 0 ? halfW / Math.abs(dx) : Number.POSITIVE_INFINITY;
  const scaleY = dy !== 0 ? halfH / Math.abs(dy) : Number.POSITIVE_INFINITY;
  const t = Math.min(scaleX, scaleY);
  return {
    x: center.x + dx * t,
    y: center.y + dy * t,
  };
};

const evalQuadBezier = (p0: Point, ctrl: Point, p2: Point, t: number): Point => {
  const u = 1 - t;
  return {
    x: u * u * p0.x + 2 * u * t * ctrl.x + t * t * p2.x,
    y: u * u * p0.y + 2 * u * t * ctrl.y + t * t * p2.y,
  };
};

const NodeIcon: React.FC<{ kind: NodeKind; color: string }> = ({ kind, color }) => {
  return (
    <g stroke={color} strokeWidth="2.2" fill="none" strokeLinecap="round" strokeLinejoin="round">
      {kind === "db" && (
        <>
          <ellipse cx="14" cy="7" rx="9" ry="3.8" />
          <path d="M5 7v10c0 2.1 4 3.8 9 3.8s9-1.7 9-3.8V7" />
          <path d="M5 12c0 2.1 4 3.8 9 3.8s9-1.7 9-3.8" />
        </>
      )}
      {kind === "coordinator" && (
        <>
          <circle cx="14" cy="14" r="4" />
          <circle cx="14" cy="4.5" r="2.2" />
          <circle cx="5.5" cy="21" r="2.2" />
          <circle cx="22.5" cy="21" r="2.2" />
          <path d="M14 10V6.7M11 16.5L7.3 19.4M17 16.5L20.7 19.4" />
        </>
      )}
      {kind === "service" && (
        <>
          <rect x="4" y="4" width="20" height="8" rx="2" />
          <rect x="4" y="16" width="20" height="8" rx="2" />
          <circle cx="8.5" cy="8" r="1" fill={color} />
          <circle cx="8.5" cy="20" r="1" fill={color} />
        </>
      )}
      {kind === "queue" && (
        <>
          <rect x="3" y="6" width="22" height="16" rx="3" />
          <path d="M9 6v16M15 6v16M21 6v16" />
        </>
      )}
      {kind === "client" && (
        <>
          <rect x="3" y="4" width="22" height="14" rx="2.5" />
          <path d="M9 22h10M14 18v4" />
        </>
      )}
      {kind === "external" && (
        <>
          <circle cx="14" cy="14" r="9.5" />
          <path d="M4.5 14h19M14 4.5c3 3 3 16 0 19M14 4.5c-3 3-3 16 0 19" />
        </>
      )}
    </g>
  );
};

export const FlowDiagram: React.FC<FlowDiagramComponentProps> = ({
  props,
  activeStepIndex,
  stepProgress,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const currentStep =
    props.steps.find((s) => s.step_index === activeStepIndex) ?? props.steps[0];
  const stepPosition = Math.max(0, props.steps.indexOf(currentStep)) + 1;

  const activeNodeSet = new Set(currentStep.active_nodes);
  const activeEdgeSet = new Set(currentStep.active_edges);
  const packetEdgeSet = new Set(currentStep.packet_edges);

  const hasErrorState = Object.values(currentStep.node_states).includes("error");
  const hasLockedState = Object.values(currentStep.node_states).includes("locked");
  const bannerAccent = hasErrorState
    ? ACCENT_HEX.rose
    : hasLockedState
      ? ACCENT_HEX.amber
      : ACCENT_HEX.cyan;

  const titleSpring = spring({ frame, fps, config: { damping: 16, stiffness: 130 } });
  const centers = getNodeCenters(props.nodes);

  const pairCount = new Map<string, number>();
  for (const edge of props.edges) {
    const key = [edge.from, edge.to].sort().join("::");
    pairCount.set(key, (pairCount.get(key) ?? 0) + 1);
  }

  const packetT = interpolate(stepProgress, [0.06, 0.9], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const buildEdgeGeometry = (edge: FlowEdge) => {
    const fromCenter = centers.get(edge.from);
    const toCenter = centers.get(edge.to);
    if (!fromCenter || !toCenter) {
      return null;
    }

    const pairKey = [edge.from, edge.to].sort().join("::");
    const hasBidirectional = (pairCount.get(pairKey) ?? 0) > 1;
    const dx = toCenter.x - fromCenter.x;
    const dy = toCenter.y - fromCenter.y;
    const dist = Math.max(1, Math.hypot(dx, dy));
    const nx = -dy / dist;
    const ny = dx / dist;
    const curveOffset = hasBidirectional ? 58 : 0;

    const midRaw: Point = {
      x: (fromCenter.x + toCenter.x) / 2 + nx * curveOffset,
      y: (fromCenter.y + toCenter.y) / 2 + ny * curveOffset,
    };

    const start = clipToNodeRect(fromCenter, midRaw, 8);
    const end = clipToNodeRect(toCenter, midRaw, 12);
    const labelT = hasBidirectional && Math.abs(dy) > Math.abs(dx) ? 0.32 : 0.5;
    const labelPoint = evalQuadBezier(start, midRaw, end, labelT);
    const packetPoint = evalQuadBezier(start, midRaw, end, packetT);

    return {
      path: `M ${start.x.toFixed(1)} ${start.y.toFixed(1)} Q ${midRaw.x.toFixed(1)} ${midRaw.y.toFixed(1)} ${end.x.toFixed(1)} ${end.y.toFixed(1)}`,
      labelPoint,
      packetPoint,
    };
  };

  return (
    <div
      style={{
        flex: 1,
        display: "flex",
        flexDirection: "column",
        gap: 20,
        paddingTop: 18,
      }}
    >
      <div
        style={{
          opacity: titleSpring,
          transform: `translateY(${interpolate(titleSpring, [0, 1], [14, 0])}px)`,
        }}
      >
        <AutoFitText
          text={props.title}
          maxWidth={SAFE_ZONE.contentWidth}
          maxFontSize={48}
          minFontSize={32}
          maxLines={2}
          fontWeight={800}
          style={{ color: COLORS.textPrimary }}
        />
      </div>

      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 16,
          padding: "16px 22px",
          borderRadius: 18,
          backgroundColor: COLORS.bgSurface,
          border: `1.5px solid ${bannerAccent}`,
          boxShadow: `0 0 24px rgba(15, 23, 42, 0.7)`,
        }}
      >
        <span
          style={{
            padding: "6px 14px",
            borderRadius: 10,
            backgroundColor: bannerAccent,
            color: COLORS.bgPrimary,
            fontFamily: FONT_FAMILY.mono,
            fontSize: 19,
            fontWeight: 800,
            flexShrink: 0,
          }}
        >
          STEP {stepPosition}/{props.steps.length}
        </span>
        <span
          style={{
            fontFamily: FONT_FAMILY.sans,
            fontSize: 26,
            fontWeight: 700,
            color: COLORS.textPrimary,
            lineHeight: 1.3,
          }}
        >
          {currentStep.step_label}
        </span>
      </div>

      <div
        style={{
          width: SVG_WIDTH,
          height: SVG_HEIGHT,
          borderRadius: 26,
          backgroundColor: "rgba(17, 24, 39, 0.65)",
          border: `1px solid ${COLORS.borderSubtle}`,
          overflow: "hidden",
          position: "relative",
        }}
      >
        <svg width={SVG_WIDTH} height={SVG_HEIGHT} viewBox={`0 0 ${SVG_WIDTH} ${SVG_HEIGHT}`}>
          <defs>
            <marker
              id="arrow-idle"
              viewBox="0 0 12 12"
              refX="9"
              refY="6"
              markerWidth="8"
              markerHeight="8"
              orient="auto-start-reverse"
            >
              <path d="M 1 1.5 L 10.5 6 L 1 10.5 z" fill="#475569" />
            </marker>
            <marker
              id="arrow-active"
              viewBox="0 0 12 12"
              refX="9"
              refY="6"
              markerWidth="9"
              markerHeight="9"
              orient="auto-start-reverse"
            >
              <path d="M 1 1.5 L 10.5 6 L 1 10.5 z" fill={ACCENT_HEX.cyan} />
            </marker>
            <filter id="packet-glow" x="-80%" y="-80%" width="260%" height="260%">
              <feGaussianBlur stdDeviation="6" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>

          {props.edges.map((edge) => {
            const geom = buildEdgeGeometry(edge);
            if (!geom) {
              return null;
            }
            const isActive = activeEdgeSet.has(edge.id);
            const hasPacket = packetEdgeSet.has(edge.id);
            const strokeColor = isActive ? ACCENT_HEX.cyan : "#475569";
            const labelWidth = Math.max(92, edge.label.length * 12 + 26);

            return (
              <g key={edge.id}>
                <path
                  d={geom.path}
                  fill="none"
                  stroke={strokeColor}
                  strokeWidth={isActive ? 4 : 2.5}
                  strokeDasharray={edge.style === "dashed" ? "10 8" : undefined}
                  opacity={isActive ? 1 : 0.45}
                  markerEnd={isActive ? "url(#arrow-active)" : "url(#arrow-idle)"}
                />

                {hasPacket ? (
                  <g filter="url(#packet-glow)">
                    <circle
                      cx={geom.packetPoint.x}
                      cy={geom.packetPoint.y}
                      r={16}
                      fill={ACCENT_HEX.cyan}
                      opacity={0.32}
                    />
                    <circle
                      cx={geom.packetPoint.x}
                      cy={geom.packetPoint.y}
                      r={8.5}
                      fill="#F8FAFC"
                      stroke={ACCENT_HEX.cyan}
                      strokeWidth={3}
                    />
                  </g>
                ) : null}

                {edge.label ? (
                  <g
                    transform={`translate(${geom.labelPoint.x - labelWidth / 2}, ${
                      geom.labelPoint.y - 17
                    })`}
                  >
                    <rect
                      width={labelWidth}
                      height={34}
                      rx={10}
                      fill="#0B1120"
                      stroke={strokeColor}
                      strokeWidth={isActive ? 1.8 : 1}
                      opacity={isActive ? 0.98 : 0.72}
                    />
                    <text
                      x={labelWidth / 2}
                      y={22}
                      textAnchor="middle"
                      fill={isActive ? COLORS.textPrimary : COLORS.textMuted}
                      fontFamily={FONT_FAMILY.mono}
                      fontSize="17"
                      fontWeight={isActive ? 700 : 500}
                    >
                      {edge.label}
                    </text>
                  </g>
                ) : null}
              </g>
            );
          })}

          {props.nodes.map((node, index) => {
            const center = centers.get(node.id);
            if (!center) {
              return null;
            }
            const nodeState: NodeState = currentStep.node_states[node.id] ?? "idle";
            const stateStyle = NODE_STATE_COLORS[nodeState];
            const isActive = activeNodeSet.has(node.id) || nodeState !== "idle";

            const entrance = spring({
              frame: Math.max(0, frame - index * 4),
              fps,
              config: { damping: 16, stiffness: 130 },
            });
            const pulseScale =
              nodeState === "error"
                ? 1 + Math.sin(frame * 0.35) * 0.018
                : isActive
                  ? 1.02
                  : 1;
            const scale = interpolate(entrance, [0, 1], [0.9, 1]) * pulseScale;

            return (
              <g
                key={node.id}
                transform={`translate(${center.x}, ${center.y}) scale(${scale})`}
                opacity={isActive ? 1 : 0.62}
              >
                <rect
                  x={-NODE_W / 2}
                  y={-NODE_H / 2}
                  width={NODE_W}
                  height={NODE_H}
                  rx={20}
                  fill="#111827"
                  stroke={stateStyle.stroke}
                  strokeWidth={isActive ? 3 : 1.8}
                />
                <rect
                  x={-NODE_W / 2}
                  y={-NODE_H / 2}
                  width={NODE_W}
                  height={NODE_H}
                  rx={20}
                  fill={stateStyle.fill}
                />

                <g transform={`translate(${-NODE_W / 2 + 18}, ${-NODE_H / 2 + 20})`}>
                  <rect
                    width={42}
                    height={42}
                    rx={12}
                    fill="rgba(15, 23, 42, 0.85)"
                    stroke={stateStyle.stroke}
                    strokeWidth={1.4}
                  />
                  <g transform="translate(7, 7)">
                    <NodeIcon kind={node.kind} color={stateStyle.stroke} />
                  </g>
                </g>

                {nodeState !== "idle" ? (
                  <g transform={`translate(${NODE_W / 2 - 92}, ${-NODE_H / 2 + 16})`}>
                    <rect
                      width={76}
                      height={26}
                      rx={8}
                      fill={stateStyle.badgeBg}
                      stroke={stateStyle.stroke}
                      strokeWidth={1.2}
                    />
                    <text
                      x={38}
                      y={18}
                      textAnchor="middle"
                      fill={stateStyle.stroke}
                      fontFamily={FONT_FAMILY.mono}
                      fontSize="13"
                      fontWeight="700"
                    >
                      {stateStyle.label}
                    </text>
                  </g>
                ) : null}

                <text
                  x={-NODE_W / 2 + 20}
                  y={22}
                  fill={COLORS.textPrimary}
                  fontFamily={FONT_FAMILY.sans}
                  fontSize="25"
                  fontWeight="700"
                >
                  {node.label}
                </text>

                {node.sublabel ? (
                  <text
                    x={-NODE_W / 2 + 20}
                    y={49}
                    fill={COLORS.textMuted}
                    fontFamily={FONT_FAMILY.sans}
                    fontSize="19"
                    fontWeight="500"
                  >
                    {node.sublabel}
                  </text>
                ) : null}
              </g>
            );
          })}
        </svg>
      </div>
    </div>
  );
};
