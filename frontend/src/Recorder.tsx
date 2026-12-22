import { useEffect, useRef, useState } from "react";

type Props = {
  onRecording: (file: File) => void;
  disabled?: boolean;
  maxSeconds?: number;
};

export default function Recorder({
  onRecording,
  disabled,
  maxSeconds = 30
}: Props) {

  const recorder = useRef<MediaRecorder | null>(null);
  const stream = useRef<MediaStream | null>(null);
  const timer = useRef<number | null>(null);
  const mounted = useRef(true);

  const [recording, setRecording] = useState(false);
  const [starting, setStarting] = useState(false);
  const [status, setStatus] = useState("");

  useEffect(() => {
    mounted.current = true;

    return () => {
      mounted.current = false;
      if (timer.current !== null) clearTimeout(timer.current);

      if (recorder.current?.state === "recording") {
        recorder.current.onstop = null;
        recorder.current.stop();
      }

      stream.current?.getTracks().forEach(t => t.stop());
    };
  }, []);

  async function start() {
    setStarting(true);

    try {
      const input = await navigator.mediaDevices.getUserMedia({
        audio: true
      });

      if (!mounted.current) {
        input.getTracks().forEach(t => t.stop());
        return;
      }

      stream.current = input;

      const mimeType = ["audio/mp4", "audio/webm", "audio/ogg"]
        .find(type => MediaRecorder.isTypeSupported(type));

      const media = mimeType
        ? new MediaRecorder(input, { mimeType })
        : new MediaRecorder(input);

      recorder.current = media;

      const chunks: Blob[] = [];

      media.ondataavailable = event => {
        if (event.data.size) chunks.push(event.data);
      };

      media.onstop = () => {
        input.getTracks().forEach(t => t.stop());

        if (timer.current !== null) clearTimeout(timer.current);
        if (!mounted.current) return;

        const type = media.mimeType;
        const ext = type.includes("mp4") ? "m4a"
          : type.includes("ogg") ? "ogg" : "webm";

        const file = new File(
          chunks,
          `voiceshift_recording.${ext}`,
          { type }
        );

        setRecording(false);

        if (!file.size) {
          setStatus("No audio captured. Try again.");
          return;
        }

        onRecording(file);
        setStatus("Recording captured and ready to use.");
      };

      media.start();
      setRecording(true);
      setStatus("Recording your voice...");

      timer.current = window.setTimeout(() => {
        if (media.state === "recording") media.stop();
      }, maxSeconds * 1000);

    } catch {
      stream.current?.getTracks().forEach(t => t.stop());
      setStatus("Microphone unavailable. Check Safari permissions.");
    } finally {
      if (mounted.current) setStarting(false);
    }
  }

  return (
    <div className="recorder">
      <button
        type="button"
        className="record"
        disabled={starting || (disabled && !recording)}
        onClick={() => {
          if (recording) recorder.current?.stop();
          else void start();
        }}
      >
        {recording ? "Stop recording" : "Record microphone"}
      </button>
      <small aria-live="polite">{status}</small>
    </div>
  );
}
