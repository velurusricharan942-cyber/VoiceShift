import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";
import Recorder from "./Recorder";

type Mode = "tts" | "clone" | "transform";
type Voice = { id: string; name: string };

const modes = {
  tts: {
    title: "Text to Speech",
    description: "Turn written text into natural speech."
  },
  clone: {
    title: "Voice Cloning",
    description: "Generate speech with an authorized reference voice."
  },
  transform: {
    title: "Voice Transformation",
    description: "Regenerate recorded speech in a different voice."
  }
};

function App() {
  const [mode, setMode] = useState<Mode>("tts");
  const [voices, setVoices] = useState<Voice[]>([]);
  const [voice, setVoice] = useState("af_heart");
  const [text, setText] = useState("");
  const [speed, setSpeed] = useState(1);
  const [reference, setReference] = useState<File | null>(null);
  const [source, setSource] = useState<File | null>(null);
  const [transcript, setTranscript] = useState("");
  const [custom, setCustom] = useState(false);
  const [consent, setConsent] = useState(false);
  const [online, setOnline] = useState(false);
  const [busy, setBusy] = useState(false);
  const [output, setOutput] = useState("");
  const [error, setError] = useState("");

  const needsReference =
    mode === "clone" || (mode === "transform" && custom);

  useEffect(() => {
    fetch("/api/health")
      .then(r => { if (r.ok) setOnline(true); })
      .catch(() => setOnline(false));

    fetch("/api/voices")
      .then(r => {
        if (!r.ok) throw new Error("Backend unavailable");
        return r.json();
      })
      .then(setVoices)
      .catch(() => setVoices([]));
  }, []);

  useEffect(() => {
    return () => {
      if (output) URL.revokeObjectURL(output);
    };
  }, [output]);

  async function generate(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setOutput("");

    try {
      let response: Response;

      if (mode === "tts") {
        response = await fetch("/api/tts", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text, voice, speed })
        });
      } else {
        const form = new FormData();

        if (needsReference) {
          if (!reference || !consent)
            throw new Error("Reference audio and consent are required.");

          form.append("reference", reference);
          form.append("reference_text", transcript);
          form.append("consent", "true");
        }

        if (mode === "clone") {
          form.append("text", text);
        } else {
          if (!source)
            throw new Error("Upload a source recording.");

          form.append("audio", source);
          form.append("voice", voice);
          form.append("speed", String(speed));

          if (!needsReference)
            form.append("consent", "false");
        }

        response = await fetch("/api/" + mode, {
          method: "POST",
          body: form
        });
      }

      if (!response.ok) {
        const details = await response.json().catch(() => ({}));
        throw new Error(
          typeof details.detail === "string"
            ? details.detail
            : "Audio generation failed."
        );
      }

      const audio = await response.blob();
      setOutput(URL.createObjectURL(audio));
      setOnline(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="shell">
      <aside>
        <div className="brand">
          <div className="logo">V</div>
          <h1>Voice<span>Shift</span></h1>
        </div>

        <nav>
          {(Object.keys(modes) as Mode[]).map(item => (
            <button
              key={item}
              disabled={busy}
              className={mode === item ? "nav active" : "nav"}
              onClick={() => {
                setMode(item);
                setError("");
                setOutput("");
              }}
            >
              {modes[item].title}
            </button>
          ))}
        </nav>

        <div className="system">
          <span className={online ? "dot online" : "dot"} />
          {online ? "Backend connected" : "Backend disconnected"}
        </div>
      </aside>

      <main>
        <header>
          <div>
            <h2>{modes[mode].title}</h2>
            <p>{modes[mode].description}</p>
          </div>
          <span className="local">Local AI Studio</span>
        </header>

        <div className="workspace">
          <form className="panel" onSubmit={generate}>

            {mode !== "transform" && (
              <label>
                Script
                <textarea
                  required
                  maxLength={1000}
                  value={text}
                  onChange={e => setText(e.target.value)}
                  placeholder="Enter the text you want to generate..."
                />
                <small>{text.length}/1000 characters</small>
              </label>
            )}

            {mode === "transform" && (
              <>
                <label>
                  Source audio
                  <input type="file" accept="audio/*"
                    required={!source}
                    onChange={e => setSource(e.target.files?.[0] || null)}
                  />
                </label>
<Recorder onRecording={setSource} disabled={busy} maxSeconds={60} />
<small>{source?.name}</small>


                <label className="check">
                  <input type="checkbox" checked={custom}
                    onChange={e => setCustom(e.target.checked)} />
                  Use a custom target voice
                </label>
              </>
            )}

            {needsReference && (
              <>
                <label>
                  Reference voice recording
                  <input type="file" accept="audio/*"
                    required={!reference}
                    onChange={e => setReference(e.target.files?.[0] || null)}
                  />
                </label>
<Recorder onRecording={setReference} disabled={busy} maxSeconds={30} />
<small>{reference?.name}</small>


                <label>
                  Reference transcript
                  <textarea required maxLength={1000}
                    value={transcript}
                    onChange={e => setTranscript(e.target.value)}
                    placeholder="Exact words spoken in the recording"
                  />
                </label>

                <label className="check">
                  <input type="checkbox" required checked={consent}
                    onChange={e => setConsent(e.target.checked)} />
                  I own this voice or have permission to use it.
                </label>
              </>
            )}

            {!needsReference && (
              <>
                <label>
                  Voice
                  <select value={voice}
                    onChange={e => setVoice(e.target.value)}>
                    {voices.map(v => (
                      <option key={v.id} value={v.id}>{v.name}</option>
                    ))}
                  </select>
                </label>

                <label>
                  Speech speed — {speed.toFixed(1)}×
                  <input type="range" min="0.5" max="2"
                    step="0.1" value={speed}
                    onChange={e => setSpeed(Number(e.target.value))}
                  />
                </label>
              </>
            )}

            <button className="primary" disabled={busy}>
              {busy ? "Generating audio..." : "Generate audio"}
            </button>

            {error && <p className="error" role="alert">{error}</p>}
          </form>

          <section className="panel output">
            <h3>Audio output</h3>

            <div className="wave">
              {Array.from({ length: 36 }, (_, i) => (
                <i key={i} style={{
                  height: `${16 + Math.abs(Math.sin(i * 1.7)) * 64}px`
                }} />
              ))}
            </div>

            {output ? (
              <>
                <audio controls src={output} />
                <a className="download" href={output}
                  download={`voiceshift_${mode}.wav`}>
                  Download WAV
                </a>
              </>
            ) : (
              <p aria-live="polite">
                {busy ? "Processing with the local AI engine..." :
                  "Your generated audio will appear here."}
              </p>
            )}
          </section>
        </div>
      </main>
    </div>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
