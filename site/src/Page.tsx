import { useEffect, useRef, useState } from "react";
import { InstrumentDial } from "@/components/react-bits/instrument-dial";
import { ScrollPortal } from "@/components/react-bits/scroll-portal";
import { TerminalReplay } from "@/components/react-bits/terminal-replay";
import { Hero } from "./Hero";
import { text, type Lang, type Text } from "./text";

const REPO = "https://github.com/netsvetoch/giga-dictate";
const BASE = import.meta.env.BASE_URL;
const START = `systemctl --user daemon-reload
systemctl --user enable --now giga-dictate.service`;

// The colors of the app icon, from its edge to its face
const DEPTHS = ["#17124f", "#4a45d6", "#4db4f2", "#49e2e3"];

function Rich({ children }: { children: string }) {
  return children.split(/(`[^`]+`|\*\*[^*]+\*\*|\[\^\d\])/).map((part, index) => {
    if (part.startsWith("`")) return <code key={index}>{part.slice(1, -1)}</code>;
    if (part.startsWith("**")) return <b key={index}>{part.slice(2, -2)}</b>;
    if (part.startsWith("[^")) {
      const number = part.slice(2, -1);
      return <sup key={index}><a id={`ref-${number}`} href={`#note-${number}`} aria-describedby="notes">{number}</a></sup>;
    }
    return part;
  });
}

function Points({ items }: { items: string[][] }) {
  return items.map(([title, body]) => (
    <div className="point" key={title}>
      <h3>{title}</h3>
      <p><Rich>{body}</Rich></p>
    </div>
  ));
}

function Commands({ code, label, t }: { code: string; label: string; t: Text["install"] }) {
  const [tip, setTip] = useState("");
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  useEffect(() => () => clearTimeout(timer.current), []);

  const copy = async () => {
    clearTimeout(timer.current);
    let message = t.copied;
    try {
      await navigator.clipboard.writeText(code);
    } catch {
      message = t.failed;
    }
    setTip(message);
    timer.current = setTimeout(() => setTip(""), 2500);
  };

  return (
    <div className="cmd">
      <pre><code>{code.split(/(\s+)/).map((word, index) => {
        if (!word.trim()) return word;
        const kind = /^(sudo|apt|pacman|systemctl)$/.test(word) ? "command"
          : word.startsWith("-") ? "option"
          : word.startsWith("./") || word.endsWith(".service") ? "target"
          : undefined;
        return kind ? <span className={kind} key={index}>{word}</span> : word;
      })}</code></pre>
      <div className="copy">
        <button type="button" onClick={copy} aria-label={label} title={label}>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
            <rect x="9" y="9" width="12" height="12" rx="2" />
            <path d="M6 15H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v1" />
          </svg>
        </button>
      </div>
      <span role="status">{tip}</span>
    </div>
  );
}

function Privacy({ t }: { t: Text["privacy"] }) {
  return (
    <section className="privacy" aria-labelledby="privacy">
      <div className="wrap">
        <h2 id="privacy">{t.title}</h2>
        <p className="lead">{t.lead}</p>
      </div>
      <ScrollPortal
        label={t.scenesLabel}
        theme="dark"
        frameRadius={28}
        frameBorder={0}
        hold={0.15}
        dim={0}
        originY={66}
        scrollLength={0.8}
        scenes={t.scenes.map(([title, body], index) => ({
          id: title,
          background: DEPTHS[index],
          content: (
            <div className={index > 1 ? "scene ink" : "scene"}>
              <h3>{title}</h3>
              <p>{body}</p>
              {index === DEPTHS.length - 1 && <p className="landed" lang="ru">Давай перенесём созвон на четверг</p>}
            </div>
          ),
        }))}
      />
      <div className="wrap split">
        <div><Points items={t.points} /></div>
        <img src={`${BASE}assets/translation.webp`} width="860" height="360" loading="lazy" alt={t.alt} />
      </div>
    </section>
  );
}

// Measured on 2026-12-28, Core Ultra 5 225H, 4 threads: the idle service used 4 ticks of CPU in 30 s and
// 1286 MB resident memory; a loaded model took 0.38 s (median of 5) for 10 s of speech. Dial scales: one core, 10 s, 16 GB.
function Server({ t }: { t: Text["server"] }) {
  const [cpu, speed, memory] = t.dials;
  return (
    <section className="server" aria-labelledby="server">
      <div className="wrap">
        <h2 id="server">{t.title}</h2>
        <p className="lead"><Rich>{t.lead}</Rich></p>
        <div className="terminal">
          <TerminalReplay
            title={t.terminal}
            theme="dark"
            frame="solid"
            windowColor="#0e0b2e"
            textColor="#e8f9fb"
            accentColor="#49e2e3"
            fontSize={15}
            height="var(--terminal)"
            typingSpeed={55}
            loop={false}
            script={[
              { type: "command", text: "curl http://127.0.0.1:8765/v1/audio/transcriptions -F model=gigaam-v4 -F file=@note.ogg" },
              { type: "spinner", text: t.recognizing, duration: 1400, done: t.recognized },
              { type: "output", lines: ["", '{"text":"[accent]Давай перенесём созвон на четверг[/]"}'] },
            ]}
          />
        </div>
        <div className="split">
          <div><Points items={t.points} /></div>
          <img src={`${BASE}assets/server.webp`} width="860" height="500" loading="lazy" alt={t.alt} />
        </div>
        <div className="dials">
          <InstrumentDial
            locale={t.locale}
            theme="dark"
            size={260}
            accentColor="#49e2e3"
            trackColor="#5a55a8"
            textColor="#e8f9fb"
            stats={[
              { label: cpu, value: 0.1, max: 100, unit: "%", decimals: 1 },
              { label: speed, value: 0.4, max: 10, unit: t.second, decimals: 1 },
              { label: memory, value: 1.3, max: 16, unit: t.gigabyte, decimals: 1 },
            ]}
          />
        </div>
      </div>
    </section>
  );
}

export function Page({ lang }: { lang: Lang }) {
  const t = text[lang];
  const distros = [
    { name: "Pop!_OS 26.04, amd64", file: ".deb", label: t.install.copyDeb, code: `sudo apt install ./giga-dictate_*_amd64.deb\n${START}` },
    { name: "Arch Linux, x86_64", file: ".pkg.tar.zst", label: t.install.copyArch, code: `sudo pacman -U ./giga-dictate-bin-*.pkg.tar.zst\n${START}` },
  ];

  return (
    <>
      <header className="bar">
        <div className="wrap top">
          <span className="brand"><img src={`${BASE}assets/icon.svg`} alt="" width="32" height="32" />Giga Dictate</span>
          <a href={`${BASE}${lang === "ru" ? "ru/" : ""}installation/`}>{lang === "ru" ? "Инструкции" : "Docs"}</a>
          <a href={`${BASE}${lang === "ru" ? "ru/" : ""}faq/`}>FAQ</a>
          <a href={BASE + t.switchTo.path} lang={t.switchTo.lang} hrefLang={t.switchTo.lang}>{t.switchTo.label}</a>
          <a href={REPO} title="GitHub">
            <img src={`${BASE}assets/github.svg`} alt="GitHub" width="28" height="28" />
          </a>
        </div>
      </header>

      <main>
        <Hero t={t} />

        <section aria-labelledby="ways">
          <div className="wrap">
            <h2 id="ways">{t.ways.title}</h2>
            <p className="lead">{t.ways.lead}</p>
            <table>
              <thead>
                <tr><td />{t.ways.columns.map((name) => <th scope="col" key={name}>{name}</th>)}</tr>
              </thead>
              <tbody>
                {t.ways.rows.map(([name, shortcut, server]) => (
                  <tr key={name}>
                    <th scope="row">{name}</th>
                    <td><Rich>{shortcut}</Rich></td>
                    <td><Rich>{server}</Rich></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <Privacy t={t.privacy} />
        <Server t={t.server} />

        <section aria-labelledby="install">
          <div className="wrap">
            <h2 id="install">{t.install.title}</h2>
            <p className="lead">{t.install.lead}</p>
            <div className="distros">
              {distros.map(({ name, file, label, code }) => (
                <div key={name}>
                  <h3>{name}</h3>
                  <p>
                    {t.install.before}<code>{file}</code>{t.install.from}
                    <a href={`${REPO}/releases/latest`}>{t.install.release}</a>{t.install.after}
                  </p>
                  <Commands code={code} label={label} t={t.install} />
                </div>
              ))}
            </div>
            <div className="after">
              <h3>{t.install.nextTitle}</h3>
              <ul>{t.install.next.map((step) => <li key={step}><Rich>{step}</Rich></li>)}</ul>
            </div>
          </div>
        </section>
      </main>

      <footer>
        <div className="wrap notes">
          <h2 id="notes">{t.footer.notesTitle}</h2>
          <ol>
            {t.footer.notes.map((note, index) => (
              <li id={`note-${index + 1}`} key={note}>{note} <a href={`#ref-${index + 1}`} aria-label={t.footer.back}>↩</a></li>
            ))}
          </ol>
        </div>
        <div className="wrap links">
          <p>{t.footer.license}</p>
          <a href={REPO}>{t.footer.source}</a>
          <a href={`${REPO}/blob/main/CHANGELOG.md`}>{t.footer.changelog}</a>
          <a href={`${REPO}/issues`}>{t.footer.issues}</a>
        </div>
      </footer>
    </>
  );
}
