import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import type { ConceptCardProps } from "../schema/timeline";
import { ACCENT_GLOW, ACCENT_HEX, ACCENT_SOFT, COLORS, SAFE_ZONE } from "../theme/tokens";
import { FONT_FAMILY } from "../theme/fonts";
import { AutoFitText } from "../components/AutoFitText";

const DIMMED_OPACITY = 0.48;

interface ConceptCardComponentProps {
  props: ConceptCardProps;
  activeFocusTarget?: string | null;
}

const BulletGlyph: React.FC<{ icon: ConceptCardProps["bullets"][number]["icon"] }> = ({
  icon,
}) => {
  const colorMap: Record<ConceptCardProps["bullets"][number]["icon"], string> = {
    bolt: ACCENT_HEX.cyan,
    check: ACCENT_HEX.emerald,
    warning: ACCENT_HEX.rose,
    lock: ACCENT_HEX.amber,
    info: ACCENT_HEX.cyan,
    arrow: ACCENT_HEX.cyan,
  };
  const stroke = colorMap[icon];

  return (
    <div
      style={{
        width: 48,
        height: 48,
        borderRadius: 14,
        backgroundColor: "rgba(30, 41, 59, 0.9)",
        border: `1.5px solid ${stroke}`,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        flexShrink: 0,
      }}
    >
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
        {icon === "bolt" && (
          <path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z" fill={stroke} />
        )}
        {icon === "check" && (
          <path
            d="M5 13l4 4L19 7"
            stroke={stroke}
            strokeWidth="2.8"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        )}
        {icon === "warning" && (
          <>
            <path
              d="M12 3L2.5 20h19L12 3z"
              stroke={stroke}
              strokeWidth="2.2"
              strokeLinejoin="round"
            />
            <path d="M12 9v5" stroke={stroke} strokeWidth="2.4" strokeLinecap="round" />
            <circle cx="12" cy="17" r="1.2" fill={stroke} />
          </>
        )}
        {icon === "lock" && (
          <>
            <rect
              x="5"
              y="11"
              width="14"
              height="10"
              rx="2.5"
              stroke={stroke}
              strokeWidth="2.2"
            />
            <path
              d="M8 11V7a4 4 0 118 0v4"
              stroke={stroke}
              strokeWidth="2.2"
              strokeLinecap="round"
            />
          </>
        )}
        {icon === "info" && (
          <>
            <circle cx="12" cy="12" r="9" stroke={stroke} strokeWidth="2.2" />
            <path d="M12 10v6" stroke={stroke} strokeWidth="2.4" strokeLinecap="round" />
            <circle cx="12" cy="7" r="1.2" fill={stroke} />
          </>
        )}
        {icon === "arrow" && (
          <path
            d="M5 12h14m-6-6l6 6-6 6"
            stroke={stroke}
            strokeWidth="2.5"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        )}
      </svg>
    </div>
  );
};

export const ConceptCard: React.FC<ConceptCardComponentProps> = ({
  props,
  activeFocusTarget,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const headerSpring = spring({ frame, fps, config: { damping: 16, stiffness: 130 } });
  const codeSpring = spring({
    frame: Math.max(0, frame - 26),
    fps,
    config: { damping: 18, stiffness: 120 },
  });

  const codeLines = props.code_snippet ? props.code_snippet.code.split("\n") : [];
  const highlightSet = new Set(props.code_snippet?.highlight_lines ?? []);

  const hasFocus = Boolean(activeFocusTarget);
  const isSummaryFocused = activeFocusTarget === "summary";
  const isCodeFocused = activeFocusTarget === "code";
  const cyanFocusShadow = `0 0 0 1px ${ACCENT_HEX.cyan}, 0 14px 36px ${ACCENT_GLOW.cyan}`;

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
          opacity: headerSpring,
          transform: `translateY(${interpolate(headerSpring, [0, 1], [18, 0])}px)`,
          display: "flex",
          flexDirection: "column",
          gap: 18,
        }}
      >
        <AutoFitText
          text={props.title}
          maxWidth={SAFE_ZONE.contentWidth}
          maxFontSize={54}
          minFontSize={36}
          maxLines={2}
          fontWeight={800}
          style={{ color: COLORS.textPrimary }}
        />

        <div
          style={{
            padding: "24px 28px",
            borderRadius: 20,
            backgroundColor: COLORS.bgSurface,
            border: isSummaryFocused
              ? `2px solid ${ACCENT_HEX.cyan}`
              : `1px solid ${COLORS.borderStrong}`,
            borderLeft: `6px solid ${ACCENT_HEX.cyan}`,
            boxShadow: isSummaryFocused ? cyanFocusShadow : "none",
            opacity: hasFocus && !isSummaryFocused ? DIMMED_OPACITY : 1,
          }}
        >
          <div
            style={{
              fontFamily: FONT_FAMILY.sans,
              fontSize: 30,
              fontWeight: 500,
              lineHeight: 1.42,
              color: COLORS.textSecondary,
            }}
          >
            {props.summary}
          </div>
        </div>
      </div>

      {props.bullets.length > 0 ? (
        <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          {props.bullets.map((bullet, idx) => {
            const itemSpring = spring({
              frame: Math.max(0, frame - (10 + idx * 8)),
              fps,
              config: { damping: 16, stiffness: 130 },
            });
            const isBulletFocused = activeFocusTarget === `bullet:${idx}`;
            const bulletOpacity =
              hasFocus && !isBulletFocused ? itemSpring * DIMMED_OPACITY : itemSpring;

            return (
              <div
                key={`${bullet.icon}-${idx}`}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 20,
                  padding: "20px 24px",
                  borderRadius: 18,
                  backgroundColor: "rgba(17, 24, 39, 0.88)",
                  border: isBulletFocused
                    ? `2px solid ${ACCENT_HEX.cyan}`
                    : `1px solid ${COLORS.borderSubtle}`,
                  boxShadow: isBulletFocused ? cyanFocusShadow : "none",
                  opacity: bulletOpacity,
                  transform: `translateX(${interpolate(itemSpring, [0, 1], [-22, 0])}px)`,
                }}
              >
                <BulletGlyph icon={bullet.icon} />
                <div
                  style={{
                    fontFamily: FONT_FAMILY.sans,
                    fontSize: 28,
                    fontWeight: 600,
                    lineHeight: 1.35,
                    color: COLORS.textPrimary,
                  }}
                >
                  {bullet.text}
                </div>
              </div>
            );
          })}
        </div>
      ) : null}

      {props.code_snippet ? (
        <div
          style={{
            borderRadius: 22,
            backgroundColor: "#090E1A",
            border: isCodeFocused
              ? `2px solid ${ACCENT_HEX.cyan}`
              : `1.5px solid ${COLORS.borderStrong}`,
            overflow: "hidden",
            boxShadow: isCodeFocused
              ? cyanFocusShadow
              : "0 18px 40px rgba(2, 6, 23, 0.55)",
            opacity: hasFocus && !isCodeFocused ? codeSpring * DIMMED_OPACITY : codeSpring,
            transform: `translateY(${interpolate(codeSpring, [0, 1], [24, 0])}px)`,
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              padding: "14px 22px",
              backgroundColor: COLORS.bgSurface,
              borderBottom: `1px solid ${COLORS.borderSubtle}`,
            }}
          >
            <div style={{ display: "flex", gap: 10 }}>
              <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#F43F5E" }} />
              <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#F59E0B" }} />
              <span style={{ width: 13, height: 13, borderRadius: "50%", backgroundColor: "#10B981" }} />
            </div>
            <span
              style={{
                fontFamily: FONT_FAMILY.mono,
                fontSize: 19,
                fontWeight: 700,
                textTransform: "uppercase",
                color: ACCENT_HEX.cyan,
                padding: "4px 12px",
                borderRadius: 8,
                backgroundColor: ACCENT_SOFT.cyan,
              }}
            >
              {props.code_snippet.language}
            </span>
          </div>

          <div style={{ padding: "18px 0" }}>
            {codeLines.map((line, index) => {
              const lineNum = index + 1;
              const isHighlighted = highlightSet.has(lineNum);
              return (
                <div
                  key={lineNum}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    padding: "8px 24px",
                    backgroundColor: isHighlighted ? "rgba(34, 211, 238, 0.14)" : "transparent",
                    borderLeft: isHighlighted
                      ? `4px solid ${ACCENT_HEX.cyan}`
                      : "4px solid transparent",
                  }}
                >
                  <span
                    style={{
                      width: 44,
                      fontFamily: FONT_FAMILY.mono,
                      fontSize: 22,
                      color: isHighlighted ? ACCENT_HEX.cyan : COLORS.textMuted,
                      userSelect: "none",
                      flexShrink: 0,
                    }}
                  >
                    {lineNum}
                  </span>
                  <span
                    style={{
                      fontFamily: FONT_FAMILY.mono,
                      fontSize: 24,
                      fontWeight: isHighlighted ? 700 : 500,
                      color: isHighlighted ? COLORS.textPrimary : COLORS.textSecondary,
                      whiteSpace: "pre",
                    }}
                  >
                    {line || " "}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      ) : null}
    </div>
  );
};
