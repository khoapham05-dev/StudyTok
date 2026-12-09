import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import type {
  AccentColor,
  SlideFigureCardProps,
  SlideFigureRegion,
  TimelineCue,
} from "../schema/timeline";
import { ACCENT_GLOW, ACCENT_HEX, ACCENT_SOFT, COLORS, SAFE_ZONE } from "../theme/tokens";
import { FONT_FAMILY } from "../theme/fonts";
import { AutoFitText } from "../components/AutoFitText";

interface SlideFigureCardComponentProps {
  props: SlideFigureCardProps;
  cues: TimelineCue[];
  accent: AccentColor;
}

interface CameraState {
  zoom: number;
  tx: number;
  ty: number;
}

const OVERVIEW_CAMERA: CameraState = { zoom: 1, tx: 0, ty: 0 };

const clamp = (value: number, min: number, max: number): number =>
  Math.max(min, Math.min(max, value));

const cameraForRegion = (region: SlideFigureRegion | null): CameraState => {
  if (!region || region.zoom <= 1.01) {
    return OVERVIEW_CAMERA;
  }
  const zoom = region.zoom;
  const cx = region.x + region.w / 2;
  const cy = region.y + region.h / 2;
  const maxShift = 50 * (zoom - 1);
  return {
    zoom,
    tx: clamp((50 - cx) * zoom, -maxShift, maxShift),
    ty: clamp((50 - cy) * zoom, -maxShift, maxShift),
  };
};

const findRegion = (
  regions: SlideFigureRegion[],
  target: string | null
): SlideFigureRegion | null => {
  if (!target || !target.startsWith("region:")) {
    return null;
  }
  const id = target.slice("region:".length);
  return regions.find((r) => r.id === id) ?? null;
};

const resolveTransitionState = (
  cues: TimelineCue[],
  sceneFrame: number
): { currentTarget: string | null; prevTarget: string | null; framesSinceChange: number } => {
  let currentTarget: string | null = null;
  let prevTarget: string | null = null;
  let changeFrame = 0;

  for (const cue of cues) {
    if (sceneFrame < cue.start_frame_in_scene) {
      break;
    }
    if (cue.focus_target && cue.focus_target !== currentTarget) {
      prevTarget = currentTarget;
      currentTarget = cue.focus_target;
      changeFrame = cue.start_frame_in_scene;
    }
  }

  return {
    currentTarget,
    prevTarget,
    framesSinceChange: Math.max(0, sceneFrame - changeFrame),
  };
};

export const SlideFigureCard: React.FC<SlideFigureCardComponentProps> = ({
  props,
  cues,
  accent,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleSpring = spring({ frame, fps, config: { damping: 16, stiffness: 130 } });
  const stageSpring = spring({
    frame: Math.max(0, frame - 4),
    fps,
    config: { damping: 18, stiffness: 120 },
  });

  const { currentTarget, prevTarget, framesSinceChange } = resolveTransitionState(cues, frame);
  const activeRegion = findRegion(props.regions, currentTarget);
  const prevRegion = findRegion(props.regions, prevTarget);

  const camProgress = spring({
    frame: framesSinceChange,
    fps,
    config: { damping: 20, stiffness: 110 },
  });

  const fromCam = cameraForRegion(prevRegion);
  const toCam = cameraForRegion(activeRegion);
  const zoom = interpolate(camProgress, [0, 1], [fromCam.zoom, toCam.zoom]);
  const tx = interpolate(camProgress, [0, 1], [fromCam.tx, toCam.tx]);
  const ty = interpolate(camProgress, [0, 1], [fromCam.ty, toCam.ty]);

  const activeColor: AccentColor = activeRegion ? activeRegion.color : accent;
  const pulse = 0.72 + 0.28 * Math.sin(frame * 0.2);

  return (
    <div
      style={{
        flex: 1,
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        gap: 20,
        paddingTop: 14,
        paddingBottom: 6,
      }}
    >
      {/* Header */}
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          gap: 10,
          opacity: titleSpring,
          transform: `translateY(${interpolate(titleSpring, [0, 1], [14, 0])}px)`,
        }}
      >
        {props.badge ? (
          <span
            style={{
              alignSelf: "flex-start",
              padding: "5px 14px",
              borderRadius: 999,
              backgroundColor: ACCENT_SOFT[accent],
              border: `1px solid ${ACCENT_HEX[accent]}`,
              color: ACCENT_HEX[accent],
              fontFamily: FONT_FAMILY.mono,
              fontSize: 17,
              fontWeight: 700,
              letterSpacing: "0.08em",
            }}
          >
            {props.badge}
          </span>
        ) : null}

        <AutoFitText
          text={props.title}
          maxWidth={SAFE_ZONE.contentWidth}
          maxFontSize={46}
          minFontSize={30}
          maxLines={2}
          fontWeight={800}
          style={{ color: COLORS.textPrimary }}
        />
      </div>

      {/* Figure Stage */}
      <div
        style={{
          flex: 1,
          minHeight: 0,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          borderRadius: 24,
          backgroundColor: "#FFFFFF",
          border: `2px solid ${activeRegion ? ACCENT_HEX[activeColor] : COLORS.borderStrong}`,
          boxShadow: activeRegion
            ? `0 0 0 1px ${ACCENT_HEX[activeColor]}, 0 20px 48px ${ACCENT_GLOW[activeColor]}`
            : "0 18px 40px rgba(0, 0, 0, 0.35)",
          overflow: "hidden",
          padding: 12,
          opacity: stageSpring,
          transform: `scale(${interpolate(stageSpring, [0, 1], [0.97, 1])})`,
        }}
      >
        <div
          style={{
            position: "relative",
            width: "100%",
            height: "100%",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            overflow: "hidden",
            borderRadius: 14,
          }}
        >
          {/* Tight wrapper around the actual image so % region coords match pixels 1:1 */}
          <div
            style={{
              position: "relative",
              display: "inline-flex",
              maxWidth: "100%",
              maxHeight: "100%",
              transformOrigin: "50% 50%",
              transform: `translate(${tx}%, ${ty}%) scale(${zoom})`,
            }}
          >
            <Img
              src={staticFile(props.image_src)}
              style={{
                display: "block",
                maxWidth: "100%",
                maxHeight: 820,
                width: "auto",
                height: "auto",
                borderRadius: 8,
              }}
            />

            {activeRegion ? (
              <div
                style={{
                  position: "absolute",
                  left: `${activeRegion.x}%`,
                  top: `${activeRegion.y}%`,
                  width: `${activeRegion.w}%`,
                  height: `${activeRegion.h}%`,
                  border: `4px solid ${ACCENT_HEX[activeRegion.color]}`,
                  borderRadius: 12,
                  boxShadow: `0 0 0 9999px rgba(11, 17, 32, 0.36), 0 0 24px ${ACCENT_GLOW[activeRegion.color]}`,
                  opacity: interpolate(camProgress, [0, 1], [0.2, 1]) * (0.85 + 0.15 * pulse),
                  pointerEvents: "none",
                  boxSizing: "border-box",
                }}
              />
            ) : null}
          </div>
        </div>
      </div>

      {/* Callout / Caption Panel */}
      {activeRegion || props.caption ? (
        <div
          style={{
            padding: "18px 24px",
            borderRadius: 20,
            backgroundColor: activeRegion ? "rgba(17, 24, 39, 0.94)" : COLORS.bgSurface,
            border: `2px solid ${activeRegion ? ACCENT_HEX[activeColor] : COLORS.borderStrong}`,
            borderLeft: `6px solid ${ACCENT_HEX[activeColor]}`,
            display: "flex",
            flexDirection: "column",
            gap: 8,
          }}
        >
          {activeRegion ? (
            <div
              style={{
                fontFamily: FONT_FAMILY.sans,
                fontSize: 28,
                fontWeight: 700,
                lineHeight: 1.32,
                color: COLORS.textPrimary,
              }}
            >
              {activeRegion.label}
            </div>
          ) : null}

          {props.caption ? (
            <div
              style={{
                fontFamily: FONT_FAMILY.sans,
                fontSize: activeRegion ? 22 : 26,
                fontWeight: activeRegion ? 500 : 600,
                lineHeight: 1.36,
                color: activeRegion ? COLORS.textSecondary : COLORS.textPrimary,
              }}
            >
              {props.caption}
            </div>
          ) : null}
        </div>
      ) : null}
    </div>
  );
};
