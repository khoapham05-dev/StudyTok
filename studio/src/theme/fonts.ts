import { loadFont as loadBeVietnamPro } from "@remotion/google-fonts/BeVietnamPro";
import { loadFont as loadJetBrainsMono } from "@remotion/google-fonts/JetBrainsMono";

const sansFont = loadBeVietnamPro("normal", {
  weights: ["400", "500", "600", "700", "800"],
  subsets: ["vietnamese", "latin"],
});

const monoFont = loadJetBrainsMono("normal", {
  weights: ["400", "500", "600", "700"],
  subsets: ["vietnamese", "latin"],
});

export const FONT_FAMILY = {
  sans: sansFont.fontFamily,
  mono: monoFont.fontFamily,
} as const;
