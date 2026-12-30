import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from "recharts";
import { apiGet, logout } from "./api";
import "./Dashboard.css";

const STATUS = {
  on_time: ["À l'heure", "ok"],
  late: ["En retard", "warn"],
  early_leave: ["Départ anticipé", "warn"],
  none: ["—", "muted"],
};

export default function Dashboard() {
  const nav = useNavigate();
  const [me, setMe] = useState(null);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  async function load() {
    try {
      const [m, d] = await Promise.all([apiGet("/me/"), apiGet("/dashboard/")]);
      setMe(m);
      setData(d);
      setError("");
    } catch (e) {
      if (e.message === "Session expirée") nav("/login");
      else setError(e.message);
    }
  }

  useEffect(() => {
    load();
    const t = setInterval(load, 15000);
    return () => clearInterval(t);
  }, []);

  const chart = data?.days.map((d) => ({
    jour: new Date(d.date).toLocaleDateString("fr-FR", { weekday: "short", day: "numeric" }),
    Présents: d.present,
    Retards: d.late,
  }));

  return (
    <div className="dash">
      <header>
        <div>
          <strong>PointFace</strong>
          <span>{me?.organization?.name}</span>
        </div>
        <button className="link" onClick={() => { logout(); nav("/login"); }}>Déconnexion</button>
      </header>

      <main>
        {error && <div className="form-error">{error}</div>}
        {data && (
          <>
            <div className="cards">
              <Card label="Effectif" value={data.total} />
              <Card label="Présents aujourd'hui" value={data.present} tone="ok" />
              <Card label="En retard" value={data.late} tone="warn" />
              <Card label="Absents" value={data.absent} tone="error" />
            </div>

            <section>
              <h2>7 derniers jours</h2>
              <ResponsiveContainer width="100%" height={260}>
                <BarChart data={chart}>
                  <XAxis dataKey="jour" />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="Présents" fill="#4f46e5" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="Retards" fill="#d97706" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </section>

            <section>
              <h2>Derniers pointages</h2>
              <table>
                <thead>
                  <tr><th>Heure</th><th>Employé</th><th>Sens</th><th>Statut</th></tr>
                </thead>
                <tbody>
                  {data.recent.map((a) => {
                    const [label, tone] = STATUS[a.status] || STATUS.none;
                    return (
                      <tr key={a.id}>
                        <td>{new Date(a.time).toLocaleString("fr-FR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })}</td>
                        <td>{a.member}</td>
                        <td>{a.direction === "in" ? "Entrée" : "Sortie"}</td>
                        <td><span className={`badge ${tone}`}>{label}</span></td>
                      </tr>
                    );
                  })}
                  {data.recent.length === 0 && <tr><td colSpan="4">Aucun pointage pour le moment.</td></tr>}
                </tbody>
              </table>
            </section>
          </>
        )}
      </main>
    </div>
  );
}

function Card({ label, value, tone = "" }) {
  return (
    <div className={`card ${tone}`}>
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}