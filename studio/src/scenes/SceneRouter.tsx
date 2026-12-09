import React from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import type { AccentColor, Timeline, TimelineCue, TimelineScene } from "../schema/timeline";
import { BEAT_META } from "../theme/tokens";
import { SafeFrame } from "../components/SafeFrame";
import { ProgressHeader } from "../components/ProgressHeader";
import { SubtitleBar } from "../components/SubtitleBar";
import { HookCard } from "./HookCard";
import { FlowDiagram } from "./FlowDiagram";
import { TradeOffSplit } from "./TradeOffSplit";
import { ConceptCard } from "./ConceptCard";
import { TakeawayCard } from "./TakeawayCard";
import { ExamTrapCard } from "./ExamTrapCard";
import { SlideFigureCard } from "./SlideFigureCard";

const hasPlayableAudio = (audioSrc: string | null | undefined): boolean => {
  if (!audioSrc) {
    return false;
  }
  const normalized = audioSrc.trim().toLowerCase();
  return normalized.length > 0 && normalized !== "none" && !normalized.startsWith("silent://");
};

const resolveSceneAccent = (scene: TimelineScene): AccentColor => {
  if (scene.template === "HookCard") {
    return scene.props.accent;
  }
  return BEAT_META[scene.beat].accent;
};

const resolveActiveStep = (
  cues: TimelineCue[],
  sceneFrame: number
): { stepIndex: number; stepProgress: number } => {
  let latestStep = 0;
  let stepProgress = 0;

  for (const cue of cues) {
    if (typeof cue.highlight_step === "number" && sceneFrame >= cue.start_frame_in_scene) {
      latestStep = cue.highlight_step;
      const elapsed = sceneFrame - cue.start_frame_in_scene;
      stepProgress = Math.max(0, Math.min(1, elapsed / Math.max(1, cue.audio_duration_frames)));
    }
  }

  return { stepIndex: latestStep, stepProgress };
};

const resolveActiveFocusTarget = (
  cues: TimelineCue[],
  sceneFrame: number
): string | null => {
  let activeTarget: string | null = null;

  for (const cue of cues) {
    if (cue.focus_target && sceneFrame >= cue.start_frame_in_scene) {
      activeTarget = cue.focus_target;
    }
  }

  return activeTarget;
};

interface SingleSceneViewProps {
  scene: TimelineScene;
  timeline: Timeline;
}

const SingleSceneView: React.FC<SingleSceneViewProps> = ({ scene, timeline }) => {
  const sceneFrame = useCurrentFrame();
  const accent = resolveSceneAccent(scene);
  const globalFrame = scene.start_frame + sceneFrame;
  const activeFocusTarget = resolveActiveFocusTarget(scene.cues, sceneFrame);

  const renderTemplate = () => {
    switch (scene.template) {
      case "HookCard":
        return <HookCard props={scene.props} />;
      case "FlowDiagram": {
        const { stepIndex, stepProgress } = resolveActiveStep(scene.cues, sceneFrame);
        return (
          <FlowDiagram
            props={scene.props}
            activeStepIndex={stepIndex}
            stepProgress={stepProgress}
          />
        );
      }
      case "TradeOffSplit":
        return (
          <TradeOffSplit
            props={scene.props}
            durationFrames={scene.duration_frames}
            activeFocusTarget={activeFocusTarget}
          />
        );
      case "ConceptCard":
        return (
          <ConceptCard
            props={scene.props}
            activeFocusTarget={activeFocusTarget}
          />
        );
      case "TakeawayCard":
        return (
          <TakeawayCard
            props={scene.props}
            activeFocusTarget={activeFocusTarget}
          />
        );
      case "ExamTrapCard":
        return (
          <ExamTrapCard
            props={scene.props}
            activeFocusTarget={activeFocusTarget}
            durationFrames={scene.duration_frames}
          />
        );
      case "SlideFigureCard":
        return (
          <SlideFigureCard
            props={scene.props}
            cues={scene.cues}
            accent={accent}
          />
        );
    }
  };

  return (
    <AbsoluteFill>
      <SafeFrame accent={accent}>
        <ProgressHeader
          course={timeline.course}
          moduleName={timeline.module}
          beat={scene.beat}
          globalFrame={globalFrame}
          totalFrames={timeline.total_duration_frames}
          accentOverride={accent}
        />

        {renderTemplate()}
      </SafeFrame>

      <SubtitleBar cues={scene.cues} accent={accent} />

      {scene.cues.map((cue) =>
        hasPlayableAudio(cue.audio_src) ? (
          <Sequence
            key={cue.cue_id}
            from={cue.start_frame_in_scene}
            durationInFrames={cue.audio_duration_frames}
          >
            <Audio src={staticFile(cue.audio_src)} />
          </Sequence>
        ) : null
      )}
    </AbsoluteFill>
  );
};

export const StudyTokComposition: React.FC<Timeline> = (timeline) => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0B1120" }}>
      <TransitionSeries>
        {timeline.scenes.map((scene, index) => {
          const isLastScene = index === timeline.scenes.length - 1;
          const transitionFrames = !isLastScene ? scene.transition_out_frames : 0;
          const showTransition =
            !isLastScene && scene.transition_out !== "none" && transitionFrames > 0;

          return (
            <React.Fragment key={scene.id}>
              <TransitionSeries.Sequence durationInFrames={scene.duration_frames}>
                <SingleSceneView scene={scene} timeline={timeline} />
              </TransitionSeries.Sequence>

              {showTransition ? (
                <TransitionSeries.Transition
                  presentation={
                    scene.transition_out === "slide_left"
                      ? slide({ direction: "from-right" })
                      : fade()
                  }
                  timing={linearTiming({ durationInFrames: transitionFrames })}
                />
              ) : null}
            </React.Fragment>
          );
        })}
      </TransitionSeries>
    </AbsoluteFill>
  );
};
