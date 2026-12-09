import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { ExamTrapCardProps } from "../schema/timeline";
import { ACCENT_GLOW, ACCENT_HEX, ACCENT_SOFT, COLORS, SAFE_ZONE } from "../theme/tokens";
import { FONT_FAMILY } from "../theme/fonts";
import { AutoFitText } from "../components/AutoFitText";

type TrapPhase = "myth" | "why" | "truth";

interface ExamTrapCardComponentProps {
  props: ExamTrapCardProps;
  activeFocusTarget?: string | null;
  durationFrames: number;
}

const resolvePhase = (
  activeFocusTarget: string | null | undefined,
  frame: number,
  durationFrames: number
): TrapPhase => {
  if (
    activeFocusTarget === "myth" ||
    activeFocusTarget === "why" ||
    activeFocusTarget === "truth"
  ) {
    return activeFocusTarget;
  }
  return frame < Math.floor(durationFrames * 0.5) ? "myth" : "truth";
};

export const ExamTrapCard: React.FC<ExamTrapCardComponentProps> = ({
  props,
  activeFocusTarget,
  durationFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const phase = resolvePhase(activeFocusTarget, frame, durationFrames);
  const isMythPhase = phase === "myth";
  const isWhyPhase = phase === "why";
  const isTruthPhase = phase === "truth";

  const titleSpring = spring({ frame, fps, config: { damping: 16, stiffness: 130 } });
  const mythSpring = spring({
    frame: Math.max(0, frame - 4),
    fps,
    config: { damping: 16, stiffness: 125 },
  });
  const whySpring = spring({
    frame: Math.max(0, frame - 12),
    fps,
    config: { damping: 16, stiffness: 120 },
  });
  const truthSpring = spring({
    frame: Math.max(0, frame - 18),
    fps,
    config: { damping: 16, stiffness: 120 },
  });

  const pulseOpacity = 0.65 + 0.35 * Math.sin(frame * 0.22);

  const mythOpacity = isMythPhase ? mythSpring : isWhyPhase ? mythSpring * 0.55 : mythSpring * 0.42;
  const whyOpacity = isMythPhase ? whySpring * 0.16 : isWhyPhase ? whySpring : whySpring * 0.85;
  const truthOpacity = isTruthPhase ? truthSpring : truthSpring * 0.16;

  return (
    <div
      style={{
        flex: 1,
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        gap: 22,
        paddingTop: 20,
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
          maxFontSize={50}
          minFontSize={34}
          maxLines={2}
          fontWeight={800}
          style={{ color: COLORS.textPrimary }}
        />
      </div>

      {/* Myth Block */}
      <div
        style={{
          padding: "24px 28px",
          borderRadius: 22,
          backgroundColor: isMythPhase ? "rgba(244, 63, 94, 0.12)" : COLORS.bgSurface,
          border: isMythPhase
            ? `2px solid ${ACCENT_HEX.rose}`
            : `1.5px solid ${COLORS.borderStrong}`,
          borderLeft: `6px solid ${ACCENT_HEX.rose}`,
          boxShadow: isMythPhase
            ? `0 0 0 1px ${ACCENT_HEX.rose}, 0 16px 40px ${ACCENT_GLOW.rose}`
            : "none",
          display: "flex",
          flexDirection: "column",
          gap: 14,
          opacity: mythOpacity,
          transform: `translateY(${interpolate(mythSpring, [0, 1], [18, 0])}px)`,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            gap: 12,
          }}
        >
          <span
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 8,
              padding: "6px 14px",
              borderRadius: 999,
              backgroundColor: ACCENT_SOFT.rose,
              color: ACCENT_HEX.rose,
              fontFamily: FONT_FAMILY.mono,
              fontSize: 18,
              fontWeight: 700,
              letterSpacing: "0.06em",
            }}
          >
            <span>✕</span>
            <span>{props.myth_label}</span>
          </span>

          {isMythPhase ? (
            <span
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: 8,
                padding: "6px 14px",
                borderRadius: 999,
                backgroundColor: ACCENT_SOFT.amber,
                border: `1px solid ${ACCENT_HEX.amber}`,
                color: ACCENT_HEX.amber,
                fontFamily: FONT_FAMILY.sans,
                fontSize: 18,
                fontWeight: 700,
                opacity: pulseOpacity,
              }}
            >
              <span
                style={{
                  width: 8,
                  height: 8,
                  borderRadius: "50%",
                  backgroundColor: ACCENT_HEX.amber,
                }}
              />
              <span>Suy nghĩ thử...</span>
            </span>
          ) : null}
        </div>

        <div
          style={{
            fontFamily: FONT_FAMILY.sans,
            fontSize: 30,
            fontWeight: 700,
            lineHeight: 1.38,
            color: isMythPhase ? COLORS.textPrimary : COLORS.textSecondary,
            textDecoration: isMythPhase ? "none" : "line-through",
            textDecorationColor: ACCENT_HEX.rose,
            textDecorationThickness: 3,
          }}
        >
          {props.myth}
        </div>
      </div>

      {/* Why It Breaks Block */}
      <div
        style={{
          padding: "20px 26px",
          borderRadius: 20,
          backgroundColor: isWhyPhase ? "rgba(245, 158, 11, 0.13)" : COLORS.bgSurface,
          border: isWhyPhase
            ? `2px solid ${ACCENT_HEX.amber}`
            : `1.5px solid ${COLORS.borderStrong}`,
          borderLeft: `6px solid ${ACCENT_HEX.amber}`,
          boxShadow: isWhyPhase
            ? `0 0 0 1px ${ACCENT_HEX.amber}, 0 16px 38px ${ACCENT_GLOW.amber}`
            : "none",
          display: "flex",
          flexDirection: "column",
          gap: 10,
          opacity: whyOpacity,
          filter: isMythPhase ? "blur(10px)" : "none",
          transform: `translateY(${interpolate(whySpring, [0, 1], [16, 0])}px)`,
        }}
      >
        <span
          style={{
            alignSelf: "flex-start",
            display: "inline-flex",
            alignItems: "center",
            gap: 8,
            padding: "5px 12px",
            borderRadius: 999,
            backgroundColor: ACCENT_SOFT.amber,
            color: ACCENT_HEX.amber,
            fontFamily: FONT_FAMILY.mono,
            fontSize: 17,
            fontWeight: 700,
            letterSpacing: "0.06em",
          }}
        >
          <span>⚡</span>
          <span>TẠI SAO SAI</span>
        </span>
        <div
          style={{
            fontFamily: FONT_FAMILY.sans,
            fontSize: 26,
            fontWeight: 600,
            lineHeight: 1.38,
            color: COLORS.textPrimary,
          }}
        >
          {props.why_it_breaks}
        </div>
      </div>

      {/* Truth Block */}
      <div
        style={{
          padding: "26px 28px",
          borderRadius: 24,
          backgroundColor: isTruthPhase ? "rgba(16, 185, 129, 0.13)" : COLORS.bgSurface,
          border: isTruthPhase
            ? `2px solid ${ACCENT_HEX.emerald}`
            : `1.5px solid ${COLORS.borderStrong}`,
          borderLeft: `6px solid ${ACCENT_HEX.emerald}`,
          boxShadow: isTruthPhase
            ? `0 0 0 1px ${ACCENT_HEX.emerald}, 0 18px 44px ${ACCENT_GLOW.emerald}`
            : "none",
          display: "flex",
          flexDirection: "column",
          gap: 14,
          opacity: truthOpacity,
          filter: isTruthPhase ? "none" : "blur(10px)",
          transform: `translateY(${interpolate(truthSpring, [0, 1], [18, 0])}px)`,
        }}
      >
        <span
          style={{
            alignSelf: "flex-start",
            display: "inline-flex",
            alignItems: "center",
            gap: 8,
            padding: "6px 14px",
            borderRadius: 999,
            backgroundColor: ACCENT_SOFT.emerald,
            color: ACCENT_HEX.emerald,
            fontFamily: FONT_FAMILY.mono,
            fontSize: 18,
            fontWeight: 700,
            letterSpacing: "0.06em",
          }}
        >
          <span>✓</span>
          <span>{props.truth_label}</span>
        </span>

        <div
          style={{
            fontFamily: FONT_FAMILY.sans,
            fontSize: 30,
            fontWeight: 700,
            lineHeight: 1.38,
            color: COLORS.textPrimary,
          }}
        >
          {props.truth}
        </div>

        {props.real_world_example ? (
          <div
            style={{
              marginTop: 4,
              padding: "14px 18px",
              borderRadius: 14,
              backgroundColor: "rgba(11, 17, 32, 0.72)",
              border: `1px solid ${COLORS.borderStrong}`,
              display: "flex",
              alignItems: "flex-start",
              gap: 14,
            }}
          >
            <span
              style={{
                padding: "4px 10px",
                borderRadius: 8,
                backgroundColor: ACCENT_SOFT.cyan,
                color: ACCENT_HEX.cyan,
                fontFamily: FONT_FAMILY.mono,
                fontSize: 16,
                fontWeight: 700,
                letterSpacing: "0.08em",
                flexShrink: 0,
                marginTop: 2,
              }}
            >
              PRODUCTION
            </span>
            <span
              style={{
                fontFamily: FONT_FAMILY.sans,
                fontSize: 23,
                fontWeight: 600,
                lineHeight: 1.38,
                color: COLORS.textSecondary,
              }}
            >
              {props.real_world_example}
            </span>
          </div>
        ) : null}
      </div>
    </div>
  );
};
