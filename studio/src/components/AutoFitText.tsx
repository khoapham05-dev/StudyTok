import React from "react";
import { fitText } from "@remotion/layout-utils";
import { FONT_FAMILY } from "../theme/fonts";

interface AutoFitTextProps {
  text: string;
  maxWidth: number;
  maxFontSize: number;
  minFontSize?: number;
  maxLines?: number;
  fontFamily?: string;
  fontWeight?: number | string;
  lineHeight?: number;
  style?: React.CSSProperties;
}

const computeFittedFontSize = ({
  text,
  maxWidth,
  maxFontSize,
  minFontSize,
  maxLines,
  fontFamily,
  fontWeight,
}: {
  text: string;
  maxWidth: number;
  maxFontSize: number;
  minFontSize: number;
  maxLines: number;
  fontFamily: string;
  fontWeight: number | string;
}): number => {
  if (!text.trim()) {
    return maxFontSize;
  }

  try {
    const effectiveWidth = maxLines > 1 ? maxWidth * maxLines * 0.9 : maxWidth;
    const fitted = fitText({
      text,
      withinWidth: effectiveWidth,
      fontFamily,
      fontWeight,
    });
    return Math.max(minFontSize, Math.min(maxFontSize, Math.floor(fitted.fontSize)));
  } catch {
    const avgCharWidth = maxFontSize * 0.54;
    const estimatedWidth = text.length * avgCharWidth;
    const capacity = maxWidth * maxLines;
    if (estimatedWidth <= capacity) {
      return maxFontSize;
    }
    const scaled = Math.floor((maxFontSize * capacity) / estimatedWidth);
    return Math.max(minFontSize, scaled);
  }
};

export const AutoFitText: React.FC<AutoFitTextProps> = ({
  text,
  maxWidth,
  maxFontSize,
  minFontSize = 18,
  maxLines = 1,
  fontFamily = FONT_FAMILY.sans,
  fontWeight = 700,
  lineHeight = 1.2,
  style,
}) => {
  const fontSize = computeFittedFontSize({
    text,
    maxWidth,
    maxFontSize,
    minFontSize,
    maxLines,
    fontFamily,
    fontWeight,
  });

  return (
    <div
      style={{
        fontFamily,
        fontWeight,
        fontSize,
        lineHeight,
        maxWidth,
        overflow: "hidden",
        display: "-webkit-box",
        WebkitLineClamp: maxLines,
        WebkitBoxOrient: "vertical",
        wordBreak: "break-word",
        ...style,
      }}
    >
      {text}
    </div>
  );
};
