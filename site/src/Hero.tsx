import { useEffect, useRef, useState, type RefObject } from "react";
import { Keycaps, type KeycapsHandle } from "@/components/react-bits/keycaps";
import { WaveLettering, type WaveLetteringHandle } from "@/components/react-bits/wave-lettering";
import type { Text } from "./text";
import { LOUDNESS } from "./wave";

const SAMPLE =
  "Привет! Давай перенесём созвон на четверг, на одиннадцать утра. Я как раз успею собрать заметки по релизу и проверить сборку для Arch. Если время не подходит, напиши, и мы найдём другое.";
const WORDS = SAMPLE.split(" ");
// End of each word as a share of the recording, matching LOUDNESS
const ENDS = [.033, .075, .124, .16, .178, .218, .241, .299, .325, .35, .372, .394, .425, .466, .506, .524, .559, .572, .622, .657, .679, .706, .744, .775, .793, .838, .878, .896, .914, .95, .986];
const LIMIT = 28;
const SPEED = 3.5;
const KEYS = [{ label: "Super", width: 1.7 }, { label: "D", accent: true }];

type Phase = "idle" | "recording" | "busy" | "ready" | "empty";

// The spoken words are the water: loudness raises the swell, and each new word plucks it.
function Sea({ share, recording, paused }: { share: RefObject<number>; recording: boolean; paused: boolean }) {
  const [level, setLevel] = useState(0);
  const [narrow, setNarrow] = useState(false);
  const current = useRef(0);
  const sea = useRef<WaveLetteringHandle>(null);

  useEffect(() => {
    const media = matchMedia("(max-width: 48rem)");
    const update = () => setNarrow(media.matches);
    update();
    media.addEventListener("change", update);
    return () => media.removeEventListener("change", update);
  }, []);

  useEffect(() => {
    if (paused || matchMedia("(prefers-reduced-motion: reduce)").matches) {
      current.current = 0;
      setLevel(0);
      return;
    }
    let frame = 0;
    let last = performance.now();
    let heard = 0;
    const tick = (now: number) => {
      const target = recording ? LOUDNESS[Math.min(LOUDNESS.length - 1, Math.floor(share.current * LOUDNESS.length))] : 0;
      current.current += (target - current.current) * (1 - Math.exp((last - now) / 260));
      last = now;
      if (recording) {
        const words = ENDS.filter((end) => end <= share.current).length;
        if (words > heard) sea.current?.strum(0.08 + share.current * 0.84, 0.72);
        heard = words;
      } else if (current.current < 0.004) current.current = 0;
      setLevel(current.current);
      if (recording || current.current) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [recording, paused, share]);

  return (
    <div className="sea" aria-hidden="true">
      <WaveLettering
        ref={sea}
        text={`${SAMPLE} `}
        theme="light"
        mode="ink"
        colors={["#17124f", "#1479ab"]}
        backgroundColor="#49e2e3"
        fontWeight={700}
        letterSpacing={0}
        glyphSize={narrow ? 17 : 24}
        rows={narrow ? 24 : 30}
        perspective={0.62}
        tilt={26}
        horizon={0.16}
        amplitude={1.9 + level * 2.8}
        wavelength={narrow ? 1.1 : 0.55}
        envelope={0.3}
        fog={0.5}
        focusDepth={0.2}
        depthOfField={0.4}
        paused={paused}
        quality={narrow ? 0.75 : 1}
      />
    </div>
  );
}

export function Hero({ t }: { t: Text }) {
  const [phase, setPhase] = useState<Phase>("idle");
  const [typed, setTyped] = useState(SAMPLE);
  const [paused, setPaused] = useState(false);
  const note = useRef<HTMLDivElement>(null);
  const keys = useRef<KeycapsHandle>(null);
  const share = useRef(1);
  const recording = phase === "recording";

  useEffect(() => {
    if (phase === "recording") {
      let frame = 0;
      const started = performance.now();
      const tick = (now: number) => {
        share.current = Math.min((Math.max(0, now - started) / 1000) * (SPEED / LIMIT), 1);
        note.current?.style.setProperty("--p", String(share.current));
        if (share.current >= 1) setPhase("busy");
        else frame = requestAnimationFrame(tick);
      };
      frame = requestAnimationFrame(tick);
      return () => cancelAnimationFrame(frame);
    }
    if (phase === "busy") {
      const timer = setTimeout(() => {
        const heard = WORDS.slice(0, ENDS.filter((end) => end <= share.current).length).join(" ");
        setTyped(heard);
        setPhase(heard ? "ready" : "empty");
      }, 700);
      return () => clearTimeout(timer);
    }
  }, [phase]);

  const toggle = () => {
    if (recording) return setPhase("busy");
    share.current = 0;
    setTyped("");
    setPhase("recording");
  };

  const pressButton = () => {
    KEYS.forEach((_, index) => keys.current?.press(index));
    toggle();
  };

  return (
    <div className="hero">
      <div className="wrap intro">
        <h1>{t.title}</h1>
        <p>{t.intro}</p>
        <div className="actions">
          <a className="button" href="#install">{t.installCta}</a>
          <a href="#privacy">{t.privacyCta}</a>
        </div>
      </div>

      <div className="stage">
        <Sea share={share} recording={recording} paused={paused} />
        <div className="wrap demo">
          <div className="shortcut">
            {/* A pointer shortcut for the button beside it, which keyboards and screen readers use */}
            <div className="keys" aria-hidden="true" onClick={toggle}>
              <Keycaps
                ref={keys}
                keys={KEYS}
                size={104}
                gap={10}
                radius={14}
                travel={8}
                autoplay={false}
                keyboard={false}
                theme="dark"
                keyColor="#2b2766"
                legendColor="#e8f9fb"
                accentColor="#4a45d6"
                style={{ background: "transparent" }}
              />
            </div>
          </div>
          <div className="note" ref={note}>
            <p className="field" lang="ru">{typed}</p>
            <div className="track" aria-hidden="true" />
            <div className="controls">
              <button className="button" type="button" onClick={pressButton}>{recording ? t.demo.stop : t.demo.start}</button>
              <span role="status">{phase === "idle" ? "" : t.demo[phase]}</span>
              <button className="quiet" type="button" onClick={() => setPaused(!paused)}>{paused ? t.demo.play : t.demo.pause}</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
