import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import type { AccentColor, TimelineCue } from "../schema/timeline";
import { ACCENT_HEX, COLORS, SAFE_ZONE } from "../theme/tokens";
import { FONT_FAMILY } from "../theme/fonts";

interface SubtitleBarProps {
  cues: TimelineCue[];
  accent?: AccentColor;
}

export const SubtitleBar: React.FC<SubtitleBarProps> = ({ cues, accent = "cyan" }) => {
  const frame = useCurrentFrame();

  const activeCue = cues.find(
    (cue) =>
      frame >= cue.start_frame_in_scene &&
      frame < cue.start_frame_in_scene + cue.duration_frames
  );

  if (!activeCue) {
    return null;
  }

  const localFrame = frame - activeCue.start_frame_in_scene;
  const fadeOutStart = Math.max(6, activeCue.duration_frames - 6);

  const opacity = interpolate(
    localFrame,
    [0, 5, fadeOutStart, activeCue.duration_frames],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const translateY = interpolate(localFrame, [0, 6], [12, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const accentHex = ACCENT_HEX[accent];
  const textLen = activeCue.text.length;
  const fontSize = textLen > 135 ? 24 : textLen > 100 ? 28 : 33;

  return (
    <div
      style={{
        position: "absolute",
        left: 56,
        right: 56,
        bottom: SAFE_ZONE.subtitleBottom,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        zIndex: 30,
        opacity,
        transform: `translateY(${translateY}px)`,
      }}
    >
      <div
        style={{
          maxWidth: 968,
          width: "100%",
          padding: "20px 28px",
          borderRadius: 20,
          backgroundColor: "rgba(15, 23, 42, 0.9)",
          border: `1px solid ${COLORS.borderStrong}`,
          borderLeft: `5px solid ${accentHex}`,
          boxShadow: "0 14px 38px rgba(2, 6, 23, 0.65)",
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontFamily: FONT_FAMILY.sans,
            fontSize,
            fontWeight: 600,
            lineHeight: 1.32,
            color: COLORS.textPrimary,
            display: "-webkit-box",
            WebkitLineClamp: 3,
            WebkitBoxOrient: "vertical",
            overflow: "hidden",
            textShadow: "0 2px 6px rgba(0, 0, 0, 0.55)",
          }}
        >
          {activeCue.text}
        </div>
      </div>
    </div>
  );
};
