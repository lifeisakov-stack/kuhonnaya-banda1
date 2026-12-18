import { Composition } from "remotion";
import { EPISODE1_DURATION, Episode1 } from "./Episode1";

export const MyComposition = () => {
  return (
    <Composition
      id="Seria1"
      component={Episode1}
      durationInFrames={EPISODE1_DURATION}
      fps={30}
      width={1920}
      height={1080}
    />
  );
};
