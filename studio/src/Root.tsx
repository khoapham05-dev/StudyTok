import React from "react";
import { Composition } from "remotion";
import { TimelineSchema, type Timeline } from "./schema/timeline";
import { StudyTokComposition } from "./scenes/SceneRouter";
import { CANVAS } from "./theme/tokens";
import sampleTimelineJson from "./fixtures/sample_timeline.json";

const defaultTimeline: Timeline = TimelineSchema.parse(sampleTimelineJson);

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="StudyTokVideo"
      component={StudyTokComposition}
      durationInFrames={defaultTimeline.total_duration_frames}
      fps={CANVAS.fps}
      width={CANVAS.width}
      height={CANVAS.height}
      schema={TimelineSchema}
      defaultProps={defaultTimeline}
      calculateMetadata={({ props }) => {
        return {
          durationInFrames: props.total_duration_frames,
          fps: props.fps,
          width: props.width,
          height: props.height,
        };
      }}
    />
  );
};
