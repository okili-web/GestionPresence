import { useEffect, useRef, useState } from "react";
import { startCamera, stopCamera, capture, recognize } from "./api";
import "./Kiosk.css";

const SCAN_EVERY_MS = 1500;
const MAX_SCAN_MS = 15000;
const WARMUP_MS = 1200;
const SHOW_RESULT_MS = 4000;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function describe(r) {
  if (r.detail) return { tone: "error", title: "Borne non autorisée", sub: r.detail };
  if (!r.recognized) {
    return r.reason === "unknown"
      ? { tone: "error", title: "Visage non reconnu", sub: "Veuillez contacter l'administration" }
      : null; // pas de visage : on continue d'essayer
  }
  if (r.duplicate) return { tone: "info", title: r.member, sub: "Pointage déjà enregistré" };

  const out = r.direction === "out";
  const title = `${out ? "Au revoir" : "Bienvenue"}, ${r.member}`;
  if (r.status === "late") return { tone: "warn", title, sub: "Arrivée en retard" };
  if (r.status === "early_leave") return { tone: "warn", title, sub: "Départ anticipé" };
  return { tone: "ok", title, sub: out ? "Sortie enregistrée" : "Entrée enregistrée" };
}

export default function Kiosk() {
  const videoRef = useRef(null);
  const busyRef = useRef(false);
  const [key, setKey] = useState(localStorage.getItem("kioskKey") || "");
  const [draft, setDraft] = useState("");
  const [phase, setPhase] = useState("idle"); // idle | scanning | result
  const [view, setView] = useState(null);
  const [clock, setClock] = useState(new Date());

  useEffect(() => {
    const t = setInterval(() => setClock(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  // Éteint la caméra si la page est quittée
  useEffect(() => () => stopCamera(videoRef.current), []);

  async function pointer() {
    if (busyRef.current) return;
    busyRef.current = true;
    setPhase("scanning");
    setView({ tone: "info", title: "Regardez la caméra", sub: "" });

    try {
      await startCamera(videoRef.current);
      await sleep(WARMUP_MS);
      const t0 = Date.now();
      let final = null;
      while (Date.now() - t0 < MAX_SCAN_MS && !final) {
        const blob = await capture(videoRef.current);
        final = describe(await recognize(blob, key));
        if (!final) await sleep(SCAN_EVERY_MS);
      }
      setView(final || { tone: "error", title: "Aucun visage détecté", sub: "Veuillez réessayer" });
    } catch {
      setView({ tone: "error", title: "Caméra ou serveur indisponible", sub: "Veuillez réessayer" });
    }

    stopCamera(videoRef.current);
    setPhase("result");
    await sleep(SHOW_RESULT_MS);
    setPhase("idle");
    busyRef.current = false;
  }

  if (!key) {
    return (
      <div className="setup">
        <h1>PointFace</h1>
        <p>Configuration de la borne</p>
        <input value={draft} onChange={(e) => setDraft(e.target.value.trim())} placeholder="Clé de la borne" />
        <button
          disabled={!draft}
          onClick={() => { localStorage.setItem("kioskKey", draft); setKey(draft); }}
        >
          Activer
        </button>
      </div>
    );
  }

  return (
    <div className={`kiosk ${phase}`}>
      <video ref={videoRef} muted playsInline />
      <div className="topbar">
        <span className="brand">PointFace</span>
        <span className="clock">
          {clock.toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" })}
          <small>{clock.toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" })}</small>
        </span>
      </div>

      {phase === "idle" && (
        <div className="start">
          <button onClick={pointer}>Touchez pour pointer</button>
        </div>
      )}
      {phase !== "idle" && view && (
        <div className={`panel ${view.tone}`}>
          <h2>{view.title}</h2>
          {view.sub && <p>{view.sub}</p>}
        </div>
      )}
    </div>
  );
}