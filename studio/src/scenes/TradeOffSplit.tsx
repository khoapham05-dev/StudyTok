import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { TradeOffColumn, TradeOffSplitProps } from "../schema/timeline";
import {
  ACCENT_GLOW,
  ACCENT_HEX,
  ACCENT_SOFT,
  COLORS,
  SAFE_ZONE,
  TRADEOFF_TONE_COLORS,
} from "../theme/tokens";
import { FONT_FAMILY } from "../theme/fonts";
import { AutoFitText } from "../components/AutoFitText";

const DIMMED_OPACITY = 0.48;

interface TradeOffSplitComponentProps {
  props: TradeOffSplitProps;
  durationFrames: number;
  activeFocusTarget?: string | null;
}

const ColumnCard: React.FC<{
  column: TradeOffColumn;
  frame: number;
  fps: number;
  baseDelay: number;
  pointStepFrames: number;
  isFocused: boolean;
  isDimmed: boolean;
  forceRevealPoints: boolean;
}> = ({
  column,
  frame,
  fps,
  baseDelay,
  pointStepFrames,
  isFocused,
  isDimmed,
  forceRevealPoints,
}) => {
  const palette = TRADEOFF_TONE_COLORS[column.tone];
  const cardSpring = spring({
    frame: Math.max(0, frame - baseDelay),
    fps,
    config: { damping: 16, stiffness: 120 },
  });
  const cardOpacity = isDimmed ? cardSpring * DIMMED_OPACITY : cardSpring;

  return (
    <div
      style={{
        flex: 1,
        display: "flex",
        flexDirection: "column",
        gap: 20,
        padding: "28px 24px",
        borderRadius: 24,
        backgroundColor: COLORS.bgSurface,
        border: isFocused
          ? `2px solid ${palette.border}`
          : `1.5px solid ${COLORS.borderStrong}`,
        borderTop: `6px solid ${palette.border}`,
        boxShadow: isFocused
          ? `0 0 0 1px ${palette.border}, 0 16px 40px ${palette.badgeBg}`
          : "none",
        opacity: cardOpacity,
        transform: `translateY(${interpolate(cardSpring, [0, 1], [24, 0])}px)`,
      }}
    >
      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        <div
          style={{
            alignSelf: "flex-start",
            padding: "6px 14px",
            borderRadius: 999,
            backgroundColor: palette.badgeBg,
            color: palette.badgeText,
            fontFamily: FONT_FAMILY.mono,
            fontSize: 18,
            fontWeight: 700,
          }}
        >
          {column.badge}
        </div>
        <AutoFitText
          text={column.label}
          maxWidth={400}
          maxFontSize={34}
          minFontSize={24}
          maxLines={2}
          fontWeight={800}
          style={{ color: COLORS.textPrimary }}
        />
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 16, marginTop: 6 }}>
        {column.points.map((point, idx) => {
          const revealFrame = baseDelay + 12 + idx * pointStepFrames;
          const itemSpring = forceRevealPoints
            ? 1
            : spring({
                frame: Math.max(0, frame - revealFrame),
                fps,
                config: { damping: 17, stiffness: 130 },
              });

          return (
            <div
              key={`${column.label}-${idx}`}
              style={{
                display: "flex",
                alignItems: "flex-start",
                gap: 14,
                padding: "16px 16px",
                borderRadius: 14,
                backgroundColor: "rgba(30, 41, 59, 0.72)",
                border: `1px solid ${COLORS.borderSubtle}`,
                opacity: itemSpring,
                transform: `translateY(${interpolate(itemSpring, [0, 1], [14, 0])}px)`,
              }}
            >
              <span
                style={{
                  width: 11,
                  height: 11,
                  borderRadius: "50%",
                  backgroundColor: palette.bullet,
                  marginTop: 11,
                  flexShrink: 0,
                  boxShadow: `0 0 10px ${palette.bullet}`,
                }}
              />
              <span
                style={{
                  fontFamily: FONT_FAMILY.sans,
                  fontSize: 25,
                  fontWeight: 500,
                  lineHeight: 1.38,
                  color: COLORS.textPrimary,
                }}
              >
                {point}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export const TradeOffSplit: React.FC<TradeOffSplitComponentProps> = ({
  props,
  durationFrames,
  activeFocusTarget,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleSpring = spring({ frame, fps, config: { damping: 16, stiffness: 130 } });
  const maxPoints = Math.max(props.left.points.length, props.right.points.length);
  const pointStepFrames = Math.max(12, Math.floor((durationFrames * 0.42) / Math.max(1, maxPoints)));
  const verdictDelay = Math.min(Math.floor(durationFrames * 0.58), 24 + maxPoints * pointStepFrames);
  const verdictSpring = spring({
    frame: Math.max(0, frame - verdictDelay),
    fps,
    config: { damping: 15, stiffness: 120 },
  });

  const hasFocus = Boolean(activeFocusTarget);
  const isLeftFocused = activeFocusTarget === "left";
  const isRightFocused = activeFocusTarget === "right";
  const isVerdictFocused = activeFocusTarget === "verdict";

  const verdictProgress = isVerdictFocused ? 1 : verdictSpring;
  const verdictOpacity =
    hasFocus && !isVerdictFocused ? verdictProgress * DIMMED_OPACITY : verdictProgress;

  return (
    <div
      style={{
        flex: 1,
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        gap: 28,
        paddingTop: 24,
      }}
    >
      <div
        style={{
          opacity: titleSpring,
          transform: `translateY(${interpolate(titleSpring, [0, 1], [16, 0])}px)`,
        }}
      >
        <AutoFitText
          text={props.title}
          maxWidth={SAFE_ZONE.contentWidth}
          maxFontSize={52}
          minFontSize={36}
          maxLines={2}
          fontWeight={800}
          style={{ color: COLORS.textPrimary }}
        />
      </div>

      <div style={{ display: "flex", gap: 24, alignItems: "stretch" }}>
        <ColumnCard
          column={props.left}
          frame={frame}
          fps={fps}
          baseDelay={4}
          pointStepFrames={pointStepFrames}
          isFocused={isLeftFocused}
          isDimmed={hasFocus && !isLeftFocused}
          forceRevealPoints={isVerdictFocused}
        />
        <ColumnCard
          column={props.right}
          frame={frame}
          fps={fps}
          baseDelay={10}
          pointStepFrames={pointStepFrames}
          isFocused={isRightFocused}
          isDimmed={hasFocus && !isRightFocused}
          forceRevealPoints={isVerdictFocused}
        />
      </div>

      <div
        style={{
          padding: "24px 28px",
          borderRadius: 22,
          backgroundColor: ACCENT_SOFT.amber,
          border: isVerdictFocused
            ? `2.5px solid ${ACCENT_HEX.amber}`
            : `2px solid ${ACCENT_HEX.amber}`,
          boxShadow: isVerdictFocused
            ? `0 0 0 1px ${ACCENT_HEX.amber}, 0 18px 44px ${ACCENT_GLOW.amber}`
            : "none",
          display: "flex",
          flexDirection: "column",
          gap: 10,
          opacity: verdictOpacity,
          transform: `translateY(${interpolate(verdictProgress, [0, 1], [20, 0])}px)`,
        }}
      >
        <span
          style={{
            fontFamily: FONT_FAMILY.mono,
            fontSize: 19,
            fontWeight: 700,
            letterSpacing: "0.1em",
            color: ACCENT_HEX.amber,
          }}
        >
          VERDICT
        </span>
        <div
          style={{
            fontFamily: FONT_FAMILY.sans,
            fontSize: 28,
            fontWeight: 700,
            lineHeight: 1.38,
            color: COLORS.textPrimary,
          }}
        >
          {props.verdict}
        </div>
      </div>
    </div>
  );
};
