import React from "react";
import { interpolate } from "remotion";
import type { AccentColor, BeatType } from "../schema/timeline";
import { ACCENT_HEX, ACCENT_SOFT, BEAT_META, COLORS, SAFE_ZONE } from "../theme/tokens";
import { FONT_FAMILY } from "../theme/fonts";

interface ProgressHeaderProps {
  course: string;
  moduleName: string;
  beat: BeatType;
  globalFrame: number;
  totalFrames: number;
  accentOverride?: AccentColor;
}

export const ProgressHeader: React.FC<ProgressHeaderProps> = ({
  course,
  moduleName,
  beat,
  globalFrame,
  totalFrames,
  accentOverride,
}) => {
  const beatInfo = BEAT_META[beat];
  const accentKey = accentOverride ?? beatInfo.accent;
  const accentHex = ACCENT_HEX[accentKey];
  const accentSoft = ACCENT_SOFT[accentKey];

  const progressPct = interpolate(globalFrame, [0, Math.max(1, totalFrames - 1)], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        top: 56,
        left: SAFE_ZONE.left,
        right: SAFE_ZONE.right,
        display: "flex",
        flexDirection: "column",
        gap: 14,
        pointerEvents: "none",
        zIndex: 20,
      }}
    >
      <div
        style={{
          width: "100%",
          height: 6,
          borderRadius: 999,
          backgroundColor: "rgba(148, 163, 184, 0.2)",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            width: `${progressPct}%`,
            height: "100%",
            borderRadius: 999,
            backgroundColor: accentHex,
            boxShadow: `0 0 14px ${accentHex}`,
          }}
        />
      </div>

      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 16,
        }}
      >
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 10,
            padding: "8px 18px",
            borderRadius: 999,
            backgroundColor: "rgba(17, 24, 39, 0.85)",
            border: `1px solid ${COLORS.borderStrong}`,
            maxWidth: 680,
          }}
        >
          <span
            style={{
              fontFamily: FONT_FAMILY.sans,
              fontSize: 22,
              fontWeight: 700,
              color: COLORS.textPrimary,
              whiteSpace: "nowrap",
              overflow: "hidden",
              textOverflow: "ellipsis",
            }}
          >
            {course}
          </span>
          <span style={{ color: COLORS.textMuted, fontSize: 20 }}>•</span>
          <span
            style={{
              fontFamily: FONT_FAMILY.sans,
              fontSize: 21,
              fontWeight: 500,
              color: COLORS.textSecondary,
              whiteSpace: "nowrap",
              overflow: "hidden",
              textOverflow: "ellipsis",
            }}
          >
            {moduleName}
          </span>
        </div>

        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 8,
            padding: "8px 18px",
            borderRadius: 999,
            backgroundColor: accentSoft,
            border: `1px solid ${accentHex}`,
            flexShrink: 0,
          }}
        >
          <span
            style={{
              width: 9,
              height: 9,
              borderRadius: "50%",
              backgroundColor: accentHex,
              boxShadow: `0 0 10px ${accentHex}`,
            }}
          />
          <span
            style={{
              fontFamily: FONT_FAMILY.mono,
              fontSize: 20,
              fontWeight: 700,
              letterSpacing: "0.08em",
              color: accentHex,
            }}
          >
            {beatInfo.label}
          </span>
        </div>
      </div>
    </div>
  );
};
