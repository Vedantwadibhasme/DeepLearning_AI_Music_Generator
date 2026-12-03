
import { useRef, useState } from "react";
import {
  AudioWaveform,
  BrainCircuit,
  CircleHelp,
  Clock3,
  Disc3,
  Download,
  Home,
  Library,
  Music2,
  Pause,
  Play,
  Settings2,
  Sparkles,
  WandSparkles,
  Volume2,
} from "lucide-react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

type Genre = "classical" | "lofi" | "cinematic";

function App() {
  const [genre, setGenre] = useState<Genre>("classical");
  const [mood, setMood] = useState("Peaceful");
  const [duration, setDuration] = useState(60);

  const [loading, setLoading] = useState(false);
  const [generated, setGenerated] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [error, setError] = useState("");
  const [currentTime, setCurrentTime] = useState(0);
  const [trackDuration, setTrackDuration] = useState(0);

  const audioRef = useRef<HTMLAudioElement>(null);

  const genreLabel = (value: Genre) => {
    switch (value) {
      case "classical":
        return "Classical Piano";
      case "lofi":
        return "Lo-Fi";
      case "cinematic":
        return "Cinematic";
    }
  };

  const generateMusic = async () => {
    setLoading(true);
    setGenerated(false);
    setPlaying(false);
    setError("");
    setCurrentTime(0);
    setTrackDuration(0);

    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.removeAttribute("src");
      audioRef.current.load();
    }

    try {
      const response = await fetch(`${API_URL}/api/generate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          genre: genre,
        }),
      });

      if (!response.ok) {
        let errorMessage = `Backend error: ${response.status}`;

        try {
          const errorData = await response.json();
          errorMessage =
            typeof errorData.detail === "string"
              ? errorData.detail
              : JSON.stringify(errorData.detail ?? errorData);
        } catch {
          // Keep the default error message if response isn't JSON.
        }

        throw new Error(errorMessage);
      }

      const data = await response.json();

      if (data.success === false) {
        throw new Error(data.message || "Music generation failed.");
      }

      if (audioRef.current) {
        audioRef.current.src = `${API_URL}/api/audio?t=${Date.now()}`;
        audioRef.current.load();
      }

      setGenerated(true);
    } catch (err) {
      console.error("Music generation error:", err);

      setError(
        err instanceof Error
          ? err.message
          : "Could not connect to the AI music backend."
      );
    } finally {
      setLoading(false);
    }
  };

  const togglePlayback = async () => {
    const audio = audioRef.current;

    if (!audio || !generated) return;

    try {
      if (audio.paused) {
        await audio.play();
        setPlaying(true);
      } else {
        audio.pause();
        setPlaying(false);
      }
    } catch (err) {
      console.error("Playback error:", err);
      setError(
        "Unable to play audio. Check the backend audio endpoint and try again."
      );
    }
  };

  const formatTime = (seconds: number) => {
    if (!Number.isFinite(seconds)) return "00:00";

    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.floor(seconds % 60);

    return `${String(minutes).padStart(2, "0")}:${String(
      remainingSeconds
    ).padStart(2, "0")}`;
  };

  return (
    <div className="studio">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <AudioWaveform />
          </div>
          <div>
            <h2>
              Melody<span>AI</span>
            </h2>
            <small>MUSIC INTELLIGENCE</small>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav>
          <a className="nav-item active">
            <Home /> Studio
          </a>
          <a className="nav-item">
            <Library /> My Library
          </a>
          <a className="nav-item">
            <BrainCircuit /> AI Model
          </a>
        </nav>

        <div className="sidebar-model">
          <div className="model-symbol">
            <BrainCircuit />
          </div>
          <div>
            <strong>LSTM Engine</strong>
            <small>
              <span className="green-dot" /> Model available
            </small>
          </div>
        </div>

        <div className="sidebar-footer">
          <a className="nav-item">
            <Settings2 /> Settings
          </a>
          <a className="nav-item">
            <CircleHelp /> Help & Support
          </a>
          <div className="version">MELODY AI STUDIO · v1.0</div>
        </div>
      </aside>

      <main className="workspace">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace / </span>
            <strong>Music Studio</strong>
          </div>
          <div className="top-right">
            <span className="engine-status">
              <span className="green-dot" /> AI Engine Online
            </span>
            <div className="avatar">AI</div>
          </div>
        </header>

        <section className="welcome">
          <div>
            <div className="overline">
              <Sparkles size={15} /> YOUR AI COMPOSITION SPACE
            </div>
            <h1>
              Make something
              <br />
              <span>beautiful.</span>
            </h1>
            <p>
              Compose original piano melodies with the power of deep learning.
            </p>
          </div>

          <div className="welcome-art">
            <div className="art-circle">
              <Music2 size={62} />
            </div>
            <div className="art-wave">
              {Array.from({ length: 36 }, (_, i) => (
                <span
                  key={i}
                  style={{
                    height: `${12 + Math.abs(Math.sin(i * 0.58)) * 60}px`,
                  }}
                />
              ))}
            </div>
            <span className="art-note note-one">♪</span>
            <span className="art-note note-two">♫</span>
          </div>
        </section>

        <div className="section-title">
          <div>
            <h2>Composition Studio</h2>
            <p>Shape the sound you want to create.</p>
          </div>
          <span className="step-label">01 — CONFIGURE</span>
        </div>

        <section className="generator-card">
          <div className="card-heading">
            <div className="card-heading-icon">
              <WandSparkles />
            </div>
            <div>
              <h3>New Composition</h3>
              <p>Customize your music generation</p>
            </div>
          </div>

          <div className="controls">
            <div className="control">
              <label>GENRE</label>
              <div className="select-wrap">
                <Disc3 size={18} />
                <select
                  value={genre}
                  onChange={(e) => setGenre(e.target.value as Genre)}
                >
                  <option value="classical">Classical Piano</option>
                  <option value="lofi">Lo-Fi</option>
                  <option value="cinematic">Cinematic</option>
                </select>
              </div>
            </div>

            <div className="control">
              <label>MOOD</label>
              <div className="select-wrap">
                <Sparkles size={18} />
                <select value={mood} onChange={(e) => setMood(e.target.value)}>
                  <option>Peaceful</option>
                  <option>Dreamy</option>
                  <option>Happy</option>
                  <option>Melancholic</option>
                  <option>Dramatic</option>
                </select>
              </div>
            </div>

            <div className="control duration-control">
              <label>
                <Clock3 size={14} /> COMPOSITION LENGTH
              </label>
              <div className="duration-value">
                {duration}
                <span> seconds</span>
              </div>
              <input
                type="range"
                min="30"
                max="180"
                step="30"
                value={duration}
                onChange={(e) => setDuration(Number(e.target.value))}
              />
              <div className="range-labels">
                <span>30 sec</span>
                <span>180 sec</span>
              </div>
            </div>
          </div>

          <div className="generate-row">
            <div className="generate-info">
              <BrainCircuit size={17} />
              <span>Generated using your trained LSTM network</span>
            </div>

            <button
              className="generate-btn"
              onClick={generateMusic}
              disabled={loading}
            >
              {loading ? (
                <AudioWaveform className="spin" />
              ) : (
                <WandSparkles />
              )}
              {loading ? "Creating composition..." : "Generate Music"}
            </button>
          </div>

          {error && (
            <p style={{ color: "#ff7777", marginTop: 16 }}>
              ⚠ {error}
            </p>
          )}
        </section>

        <div className="section-title output-title">
          <div>
            <h2>Your Creations</h2>
            <p>Listen to your generated music and manage your tracks.</p>
          </div>
          <span className="step-label">02 — OUTPUT</span>
        </div>

        <section className="track-card">
          <div className="track-cover">
            <AudioWaveform size={38} />
            <div className="cover-small">AI ORIGINAL</div>
          </div>

          <div className="track-details">
            <div className="track-tag">
              {generated ? "NEW COMPOSITION" : "YOUR MUSIC PLAYER"}
            </div>

            <h3>
              {generated ? `${mood} Piano No. 01` : "Your next composition"}
            </h3>

            <p>
              {generated
                ? `${genreLabel(genre)} · AI generated`
                : "Your generated track will appear here."}
            </p>

            <div className="player">
              <button
                className="play-btn"
                onClick={togglePlayback}
                disabled={!generated}
                title={playing ? "Pause" : "Play"}
              >
                {playing ? <Pause size={18} /> : <Play size={18} />}
              </button>

              <div className="track-timeline">
                <div className={`timeline-wave ${playing ? "animated" : ""}`}>
                  {Array.from({ length: 55 }, (_, i) => (
                    <span
                      key={i}
                      style={{
                        height: `${5 + Math.abs(Math.sin(i * 0.65)) * 27}px`,
                      }}
                    />
                  ))}
                </div>

                <div className="time-labels">
                  <span>{formatTime(currentTime)}</span>
                  <span>{formatTime(trackDuration)}</span>
                </div>
              </div>

              <Volume2 size={19} className="volume-icon" />
            </div>

            <audio
              ref={audioRef}
              onTimeUpdate={(e) =>
                setCurrentTime(e.currentTarget.currentTime)
              }
              onLoadedMetadata={(e) =>
                setTrackDuration(e.currentTarget.duration)
              }
              onEnded={() => setPlaying(false)}
              onPause={() => setPlaying(false)}
              onPlay={() => setPlaying(true)}
              style={{ display: "none" }}
            />
          </div>

          <a
            className="download-btn"
            href={generated ? `${API_URL}/api/midi` : undefined}
            download="MelodyAI_Generated.mid"
            title="Download MIDI"
            onClick={(e) => {
              if (!generated) e.preventDefault();
            }}
            style={{
              opacity: generated ? 1 : 0.5,
              pointerEvents: generated ? "auto" : "none",
            }}
          >
            <Download size={18} />
          </a>
        </section>

        <section className="bottom-section">
          <div className="info-card">
            <div className="info-icon purple">
              <BrainCircuit />
            </div>
            <div>
              <span className="info-label">MODEL ARCHITECTURE</span>
              <h3>2-Layer LSTM</h3>
              <p>Hidden dimension 256 · Dropout 0.2</p>
            </div>
          </div>

          <div className="info-card">
            <div className="info-icon green">
              <AudioWaveform />
            </div>
            <div>
              <span className="info-label">TRAINING STATUS</span>
              <h3>Trained & Ready</h3>
              <p>20 epochs completed · CUDA</p>
            </div>
          </div>
        </section>

        <footer>
          <span>
            MelodyAI <span className="footer-dot">●</span> Deep Learning Music
            Generator
          </span>
          <span>Built with PyTorch & React</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
