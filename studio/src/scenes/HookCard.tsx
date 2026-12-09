import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { HookCardProps } from "../schema/timeline";
import { ACCENT_HEX, ACCENT_SOFT, COLORS, SAFE_ZONE } from "../theme/tokens";
import { FONT_FAMILY } from "../theme/fonts";
import { AutoFitText } from "../components/AutoFitText";

interface HookCardComponentProps {
  props: HookCardProps;
}

export const HookCard: React.FC<HookCardComponentProps> = ({ props }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const accentHex = ACCENT_HEX[props.accent];
  const accentSoft = ACCENT_SOFT[props.accent];

  const kickerSpring = spring({ frame, fps, config: { damping: 16, stiffness: 140 } });
  const headlineSpring = spring({
    frame: Math.max(0, frame - 5),
    fps,
    config: { damping: 16, stiffness: 120 },
  });
  const subSpring = spring({
    frame: Math.max(0, frame - 12),
    fps,
    config: { damping: 18, stiffness: 120 },
  });
  const ctaSpring = spring({
    frame: Math.max(0, frame - 20),
    fps,
    config: { damping: 15, stiffness: 130 },
  });

  const dividerWidth = interpolate(frame, [8, 26], [0, 160], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        flex: 1,
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "flex-start",
        gap: 36,
        paddingTop: 40,
        paddingBottom: 60,
      }}
    >
      <div
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: 12,
          padding: "12px 24px",
          borderRadius: 999,
          backgroundColor: accentSoft,
          border: `1.5px solid ${accentHex}`,
          boxShadow: `0 0 28px ${accentSoft}`,
          opacity: kickerSpring,
          transform: `translateY(${interpolate(kickerSpring, [0, 1], [18, 0])}px)`,
        }}
      >
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
          <path
            d="M13 2L4 14h7l-1 8 9-12h-7l1-8z"
            fill={accentHex}
          />
        </svg>
        <span
          style={{
            fontFamily: FONT_FAMILY.mono,
            fontSize: 22,
            fontWeight: 700,
            letterSpacing: "0.1em",
            color: accentHex,
            textTransform: "uppercase",
          }}
        >
          {props.kicker}
        </span>
      </div>

      <div
        style={{
          width: "100%",
          borderLeft: `6px solid ${accentHex}`,
          paddingLeft: 32,
          opacity: headlineSpring,
          transform: `translateY(${interpolate(headlineSpring, [0, 1], [28, 0])}px)`,
        }}
      >
        <AutoFitText
          text={props.headline}
          maxWidth={SAFE_ZONE.contentWidth - 44}
          maxFontSize={76}
          minFontSize={48}
          maxLines={3}
          fontWeight={800}
          lineHeight={1.15}
          style={{
            color: COLORS.textPrimary,
            letterSpacing: "-0.02em",
          }}
        />
      </div>

      <div
        style={{
          width: dividerWidth,
          height: 5,
          borderRadius: 999,
          backgroundColor: accentHex,
          boxShadow: `0 0 18px ${accentHex}`,
        }}
      />

      <div
        style={{
          width: "100%",
          padding: "28px 32px",
          borderRadius: 24,
          backgroundColor: "rgba(17, 24, 39, 0.86)",
          border: `1px solid ${COLORS.borderStrong}`,
          opacity: subSpring,
          transform: `translateY(${interpolate(subSpring, [0, 1], [22, 0])}px)`,
        }}
      >
        <AutoFitText
          text={props.subheadline}
          maxWidth={SAFE_ZONE.contentWidth - 64}
          maxFontSize={36}
          minFontSize={26}
          maxLines={3}
          fontWeight={500}
          lineHeight={1.38}
          style={{ color: COLORS.textSecondary }}
        />
      </div>

      {props.call_to_action ? (
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 14,
            padding: "18px 32px",
            borderRadius: 18,
            backgroundColor: accentHex,
            color: COLORS.bgPrimary,
            boxShadow: `0 12px 32px ${accentSoft}`,
            opacity: ctaSpring,
            transform: `scale(${interpolate(ctaSpring, [0, 1], [0.92, 1])})`,
          }}
        >
          <span
            style={{
              fontFamily: FONT_FAMILY.sans,
              fontSize: 28,
              fontWeight: 800,
              color: "#0B1120",
            }}
          >
            {props.call_to_action}
          </span>
          <svg width="26" height="26" viewBox="0 0 24 24" fill="none">
            <path
              d="M5 12h14m-6-6l6 6-6 6"
              stroke="#0B1120"
              strokeWidth="2.8"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </div>
      ) : null}
    </div>
  );
};
