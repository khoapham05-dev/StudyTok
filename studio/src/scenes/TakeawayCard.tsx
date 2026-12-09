import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { TakeawayCardProps } from "../schema/timeline";
import { ACCENT_GLOW, ACCENT_HEX, ACCENT_SOFT, COLORS, SAFE_ZONE } from "../theme/tokens";
import { FONT_FAMILY } from "../theme/fonts";
import { AutoFitText } from "../components/AutoFitText";

const DIMMED_OPACITY = 0.48;

interface TakeawayCardComponentProps {
  props: TakeawayCardProps;
  activeFocusTarget?: string | null;
}

const GuidanceBlock: React.FC<{
  title: string;
  items: string[];
  accentHex: string;
  accentSoft: string;
  accentGlow: string;
  isPositive: boolean;
  progress: number;
  isFocused: boolean;
  isDimmed: boolean;
}> = ({
  title,
  items,
  accentHex,
  accentSoft,
  accentGlow,
  isPositive,
  progress,
  isFocused,
  isDimmed,
}) => {
  if (items.length === 0) {
    return null;
  }

  return (
    <div
      style={{
        flex: 1,
        padding: "24px 24px",
        borderRadius: 20,
        backgroundColor: COLORS.bgSurface,
        border: isFocused
          ? `2px solid ${accentHex}`
          : `1.5px solid ${COLORS.borderStrong}`,
        borderTop: `5px solid ${accentHex}`,
        boxShadow: isFocused
          ? `0 0 0 1px ${accentHex}, 0 16px 38px ${accentGlow}`
          : "none",
        display: "flex",
        flexDirection: "column",
        gap: 16,
        opacity: isDimmed ? progress * DIMMED_OPACITY : progress,
        transform: `translateY(${interpolate(progress, [0, 1], [18, 0])}px)`,
      }}
    >
      <div
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: 10,
          alignSelf: "flex-start",
          padding: "6px 14px",
          borderRadius: 999,
          backgroundColor: accentSoft,
          color: accentHex,
          fontFamily: FONT_FAMILY.sans,
          fontSize: 21,
          fontWeight: 700,
        }}
      >
        <span>{isPositive ? "✓" : "✕"}</span>
        <span>{title}</span>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        {items.map((item, idx) => (
          <div
            key={`${title}-${idx}`}
            style={{
              display: "flex",
              alignItems: "flex-start",
              gap: 12,
              fontFamily: FONT_FAMILY.sans,
              fontSize: 25,
              fontWeight: 500,
              lineHeight: 1.38,
              color: COLORS.textPrimary,
            }}
          >
            <span style={{ color: accentHex, fontWeight: 800 }}>•</span>
            <span>{item}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export const TakeawayCard: React.FC<TakeawayCardComponentProps> = ({
  props,
  activeFocusTarget,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleSpring = spring({ frame, fps, config: { damping: 16, stiffness: 130 } });
  const ruleSpring = spring({
    frame: Math.max(0, frame - 6),
    fps,
    config: { damping: 16, stiffness: 120 },
  });
  const guideSpring = spring({
    frame: Math.max(0, frame - 18),
    fps,
    config: { damping: 16, stiffness: 120 },
  });
  const hintSpring = spring({
    frame: Math.max(0, frame - 30),
    fps,
    config: { damping: 16, stiffness: 120 },
  });

  const hasFocus = Boolean(activeFocusTarget);
  const isRuleFocused = activeFocusTarget === "rule";
  const isUseFocused = activeFocusTarget === "use";
  const isAvoidFocused = activeFocusTarget === "avoid";
  const isNextFocused = activeFocusTarget === "next";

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
          maxFontSize={56}
          minFontSize={38}
          maxLines={2}
          fontWeight={800}
          style={{ color: COLORS.textPrimary }}
        />
      </div>

      <div
        style={{
          padding: "34px 32px",
          borderRadius: 26,
          backgroundColor: "rgba(16, 185, 129, 0.12)",
          border: `2px solid ${ACCENT_HEX.emerald}`,
          boxShadow: isRuleFocused
            ? `0 0 0 1px ${ACCENT_HEX.emerald}, 0 18px 48px ${ACCENT_GLOW.emerald}`
            : "0 16px 42px rgba(16, 185, 129, 0.16)",
          display: "flex",
          flexDirection: "column",
          gap: 14,
          opacity: hasFocus && !isRuleFocused ? ruleSpring * DIMMED_OPACITY : ruleSpring,
          transform: `scale(${interpolate(ruleSpring, [0, 1], [0.96, 1])})`,
        }}
      >
        <span
          style={{
            fontFamily: FONT_FAMILY.mono,
            fontSize: 20,
            fontWeight: 700,
            letterSpacing: "0.1em",
            color: ACCENT_HEX.emerald,
          }}
        >
          CORE RULE
        </span>
        <div
          style={{
            fontFamily: FONT_FAMILY.sans,
            fontSize: 34,
            fontWeight: 700,
            lineHeight: 1.38,
            color: COLORS.textPrimary,
          }}
        >
          {props.core_rule}
        </div>
      </div>

      {(props.when_to_use.length > 0 || props.when_to_avoid.length > 0) ? (
        <div style={{ display: "flex", gap: 22, alignItems: "stretch" }}>
          <GuidanceBlock
            title="Khi nên dùng"
            items={props.when_to_use}
            accentHex={ACCENT_HEX.emerald}
            accentSoft={ACCENT_SOFT.emerald}
            accentGlow={ACCENT_GLOW.emerald}
            isPositive={true}
            progress={guideSpring}
            isFocused={isUseFocused}
            isDimmed={hasFocus && !isUseFocused}
          />
          <GuidanceBlock
            title="Khi nên tránh"
            items={props.when_to_avoid}
            accentHex={ACCENT_HEX.rose}
            accentSoft={ACCENT_SOFT.rose}
            accentGlow={ACCENT_GLOW.rose}
            isPositive={false}
            progress={guideSpring}
            isFocused={isAvoidFocused}
            isDimmed={hasFocus && !isAvoidFocused}
          />
        </div>
      ) : null}

      {props.next_topic_hint ? (
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            gap: 16,
            padding: "20px 26px",
            borderRadius: 18,
            backgroundColor: COLORS.bgSurface,
            border: isNextFocused
              ? `2px solid ${ACCENT_HEX.cyan}`
              : `1px solid ${COLORS.borderStrong}`,
            boxShadow: isNextFocused
              ? `0 0 0 1px ${ACCENT_HEX.cyan}, 0 14px 36px ${ACCENT_GLOW.cyan}`
              : "none",
            opacity: hasFocus && !isNextFocused ? hintSpring * DIMMED_OPACITY : hintSpring,
            transform: `translateY(${interpolate(hintSpring, [0, 1], [14, 0])}px)`,
          }}
        >
          <span
            style={{
              fontFamily: FONT_FAMILY.sans,
              fontSize: 25,
              fontWeight: 600,
              color: COLORS.textSecondary,
            }}
          >
            {props.next_topic_hint}
          </span>
          <span
            style={{
              fontFamily: FONT_FAMILY.mono,
              fontSize: 20,
              fontWeight: 700,
              color: ACCENT_HEX.cyan,
              flexShrink: 0,
            }}
          >
            NEXT →
          </span>
        </div>
      ) : null}
    </div>
  );
};
