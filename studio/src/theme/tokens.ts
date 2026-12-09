import type { AccentColor, BeatType, NodeState, TradeOffColumn } from "../schema/timeline";

export const CANVAS = {
  width: 1080,
  height: 1920,
  fps: 30,
} as const;

export const SAFE_ZONE = {
  top: 140,
  bottom: 340,
  left: 72,
  right: 72,
  subtitleBottom: 185,
  contentWidth: 1080 - 72 * 2,
  contentHeight: 1920 - 140 - 340,
} as const;

export const COLORS = {
  bgPrimary: "#0B1120",
  bgSurface: "#111827",
  bgElevated: "#1E293B",
  borderSubtle: "#1F2937",
  borderStrong: "#334155",
  gridLine: "rgba(148, 163, 184, 0.08)",
  textPrimary: "#F8FAFC",
  textSecondary: "#CBD5E1",
  textMuted: "#94A3B8",
} as const;

export const ACCENT_HEX: Record<AccentColor, string> = {
  cyan: "#22D3EE",
  amber: "#F59E0B",
  rose: "#F43F5E",
  emerald: "#10B981",
};

export const ACCENT_SOFT: Record<AccentColor, string> = {
  cyan: "rgba(34, 211, 238, 0.14)",
  amber: "rgba(245, 158, 11, 0.15)",
  rose: "rgba(244, 63, 94, 0.15)",
  emerald: "rgba(16, 185, 129, 0.15)",
};

export const ACCENT_GLOW: Record<AccentColor, string> = {
  cyan: "rgba(34, 211, 238, 0.28)",
  amber: "rgba(245, 158, 11, 0.26)",
  rose: "rgba(244, 63, 94, 0.28)",
  emerald: "rgba(16, 185, 129, 0.26)",
};

export const NODE_STATE_COLORS: Record<
  NodeState,
  { stroke: string; fill: string; badgeBg: string; label: string }
> = {
  idle: {
    stroke: "#334155",
    fill: "#111827",
    badgeBg: "rgba(51, 65, 85, 0.5)",
    label: "IDLE",
  },
  active: {
    stroke: "#22D3EE",
    fill: "rgba(34, 211, 238, 0.12)",
    badgeBg: "rgba(34, 211, 238, 0.2)",
    label: "ACTIVE",
  },
  success: {
    stroke: "#10B981",
    fill: "rgba(16, 185, 129, 0.12)",
    badgeBg: "rgba(16, 185, 129, 0.2)",
    label: "COMMIT",
  },
  error: {
    stroke: "#F43F5E",
    fill: "rgba(244, 63, 94, 0.14)",
    badgeBg: "rgba(244, 63, 94, 0.22)",
    label: "CRASH",
  },
  locked: {
    stroke: "#F59E0B",
    fill: "rgba(245, 158, 11, 0.13)",
    badgeBg: "rgba(245, 158, 11, 0.22)",
    label: "LOCKED",
  },
};

export const BEAT_META: Record<BeatType, { label: string; accent: AccentColor }> = {
  hook: { label: "HOOK", accent: "rose" },
  core: { label: "CORE", accent: "cyan" },
  tradeoff: { label: "TRADE-OFF", accent: "amber" },
  takeaway: { label: "TAKEAWAY", accent: "emerald" },
};

export const TRADEOFF_TONE_COLORS: Record<
  TradeOffColumn["tone"],
  { border: string; badgeBg: string; badgeText: string; bullet: string }
> = {
  pros: {
    border: "#10B981",
    badgeBg: "rgba(16, 185, 129, 0.16)",
    badgeText: "#34D399",
    bullet: "#10B981",
  },
  cons: {
    border: "#F43F5E",
    badgeBg: "rgba(244, 63, 94, 0.16)",
    badgeText: "#FB7185",
    bullet: "#F43F5E",
  },
  neutral: {
    border: "#22D3EE",
    badgeBg: "rgba(34, 211, 238, 0.16)",
    badgeText: "#67E8F9",
    bullet: "#22D3EE",
  },
};
