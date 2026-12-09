import React from "react";
import { AbsoluteFill } from "remotion";
import type { AccentColor } from "../schema/timeline";
import { ACCENT_GLOW, CANVAS, COLORS, SAFE_ZONE } from "../theme/tokens";
import { FONT_FAMILY } from "../theme/fonts";

interface SafeFrameProps {
  accent?: AccentColor;
  children: React.ReactNode;
}

export const SafeFrame: React.FC<SafeFrameProps> = ({ accent = "cyan", children }) => {
  const glowColor = ACCENT_GLOW[accent];

  return (
    <AbsoluteFill
      style={{
        width: CANVAS.width,
        height: CANVAS.height,
        backgroundColor: COLORS.bgPrimary,
        fontFamily: FONT_FAMILY.sans,
        color: COLORS.textPrimary,
        overflow: "hidden",
      }}
    >
      <svg
        width={CANVAS.width}
        height={CANVAS.height}
        viewBox={`0 0 ${CANVAS.width} ${CANVAS.height}`}
        style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
      >
        <defs>
          <pattern id="studytok-grid" width="48" height="48" patternUnits="userSpaceOnUse">
            <path
              d="M 48 0 L 0 0 0 48"
              fill="none"
              stroke={COLORS.gridLine}
              strokeWidth="1"
            />
          </pattern>
          <radialGradient id={`glow-top-${accent}`} cx="82%" cy="14%" r="55%">
            <stop offset="0%" stopColor={glowColor} stopOpacity="0.65" />
            <stop offset="100%" stopColor={COLORS.bgPrimary} stopOpacity="0" />
          </radialGradient>
          <radialGradient id={`glow-bottom-${accent}`} cx="18%" cy="84%" r="50%">
            <stop offset="0%" stopColor={glowColor} stopOpacity="0.38" />
            <stop offset="100%" stopColor={COLORS.bgPrimary} stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect width={CANVAS.width} height={CANVAS.height} fill="url(#studytok-grid)" />
        <rect width={CANVAS.width} height={CANVAS.height} fill={`url(#glow-top-${accent})`} />
        <rect width={CANVAS.width} height={CANVAS.height} fill={`url(#glow-bottom-${accent})`} />
      </svg>

      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          paddingTop: SAFE_ZONE.top,
          paddingBottom: SAFE_ZONE.bottom,
          paddingLeft: SAFE_ZONE.left,
          paddingRight: SAFE_ZONE.right,
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};
