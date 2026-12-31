// SPDX-License-Identifier: MIT
import { useEffect, useMemo, useState, type ReactNode } from "react";
import {
  Bar, BarChart, CartesianGrid, Cell, LabelList, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { compact, loadAll, money, pct, type Bundle, type Group } from "./data";

const REPO = "https://github.com/jamierowe15/loan-risk-reporter";
const TABS = ["Overview", "Controls", "Mainframe batch", "Resilience", "AI analyst", "Capabilities"] as const;
type Tab = (typeof TABS)[number];
const SEQ = ["var(--seq-1)", "var(--seq-2)", "var(--seq-3)", "var(--seq-4)", "var(--seq-5)"];

function Logo() {
  return (
    <svg viewBox="0 0 64 64" aria-hidden="true">
      <rect width="64" height="64" rx="14" fill="rgba(255,255,255,0.12)" />
      <rect x="14" y="34" width="8" height="16" rx="2" fill="#84b9f3" />
      <rect x="28" y="24" width="8" height="26" rx="2" fill="#338ced" />
      <rect x="42" y="14" width="8" height="36" rx="2" fill="#f2a600" />
    </svg>
  );
}

function Card({ title, sub, children }: { title: string; sub?: ReactNode; children: ReactNode }) {
  return (
    <section className="card">
      <h2>{title}</h2>
      {sub && <p className="sub">{sub}</p>}
      {children}
    </section>
  );
}

function Pill({ ok, label, tone }: { ok?: boolean; label: string; tone?: "good" | "critical" | "warning" | "neutral" }) {
  const t = tone ?? (ok ? "good" : "critical");
  return (
    <span className={`pill ${t}`}>
      <span className="dot" aria-hidden="true" />
      {t === "good" ? "✓ " : t === "critical" ? "✕ " : ""}
      {label}
    </span>
  );
}

function Kpi({ label, value, foot }: { label: string; value: string; foot?: string }) {
  return (
    <div className="card kpi">
      <div className="label">{label}</div>
      <div className="value">{value}</div>
      {foot && <div className="foot">{foot}</div>}
    </div>
  );
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
function Tip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null;
  const d = payload[0].payload as Group;
  return (
    <div className="tip">
      <div className="t">{label}</div>
      <div className="r">Expected loss <b>{money(d.expected_loss)}</b></div>
      <div className="r">EAD <b>{money(d.ead)}</b></div>
      <div className="r">Loans <b>{d.loan_count}</b></div>
    </div>
  );
}

function GroupBars({ data, keyName, horizontal, colors }: { data: Group[]; keyName: string; horizontal?: boolean; colors?: string[] }) {
  const height = horizontal ? Math.max(180, data.length * 34 + 30) : 260;
  return (
    <ResponsiveContainer width="100%" height={height}>
      {horizontal ? (
        <BarChart data={data} layout="vertical" margin={{ left: 8, right: 64, top: 4, bottom: 4 }}>
          <CartesianGrid horizontal={false} />
          <XAxis type="number" tickFormatter={compact} axisLine={false} tickLine={false} />
          <YAxis type="category" dataKey={keyName} width={110} axisLine={false} tickLine={false} />
          <Tooltip content={<Tip />} cursor={{ fill: "var(--surface-2)" }} />
          <Bar dataKey="expected_loss" fill="var(--series-1)" radius={[0, 4, 4, 0]} barSize={18}>
            <LabelList dataKey="expected_loss" position="right" formatter={(v) => compact(Number(v))} style={{ fill: "var(--text-secondary)", fontSize: 12 }} />
          </Bar>
        </BarChart>
      ) : (
        <BarChart data={data} margin={{ left: 4, right: 8, top: 18, bottom: 4 }}>
          <CartesianGrid vertical={false} />
          <XAxis dataKey={keyName} axisLine={false} tickLine={false} tickFormatter={(v) => `Rating ${v}`} />
          <YAxis tickFormatter={compact} axisLine={false} tickLine={false} width={64} />
          <Tooltip content={<Tip />} cursor={{ fill: "var(--surface-2)" }} />
          <Bar dataKey="expected_loss" radius={[4, 4, 0, 0]} barSize={44}>
            {data.map((_, i) => <Cell key={i} fill={(colors ?? SEQ)[i % 5]} />)}
            <LabelList dataKey="expected_loss" position="top" formatter={(v) => compact(Number(v))} style={{ fill: "var(--text-secondary)", fontSize: 12 }} />
          </Bar>
        </BarChart>
      )}
    </ResponsiveContainer>
  );
}

function Overview({ b }: { b: Bundle }) {
  const { report: r, narrative } = b;
  const s = r.summary;
  const breaches = r.concentration.filter((c) => c.breach).length;
  return (
    <>
      <div className="grid kpis">
        <Kpi label="Expected loss" value={compact(s.total_expected_loss)} foot={money(s.total_expected_loss)} />
        <Kpi label="Exposure at default" value={compact(s.total_ead)} foot={`${s.loan_count} loans`} />
        <Kpi label="EL rate" value={pct(s.el_rate)} foot="Expected loss / EAD" />
        <Kpi label="Over-limit loans" value={String(s.over_limit_count)} foot="Drawn above approved limit" />
        <Kpi label="Concentration breaches" value={String(breaches)} foot="Borrowers above 5% of EAD" />
      </div>

      <div className="section-title">Where the loss sits</div>
      <div className="grid two">
        <Card title="Expected loss by risk rating" sub="Riskier grades carry far more loss per dollar: PD rises from 0.5% (A) to 25% (E).">
          <GroupBars data={r.by_rating} keyName="risk_rating" />
        </Card>
        <Card title="Committee summary" sub={narrative?.source === "llm" ? `Written by ${narrative.model}, verified by guardrails` : "Rules-based summary (LLM output is only shown when every figure checks out)"}>
          <div className="narrative">
            <ul>
              {(narrative?.text ?? "").split("\n").filter(Boolean).map((line, i) => (
                <li key={i} dangerouslySetInnerHTML={{ __html: line.replace(/^[-*]\s*/, "").replace(/\*\*(.+?)\*\*/g, "<b>$1</b>") }} />
              ))}
            </ul>
          </div>
          <div className="source-tag">Generated {new Date(r.generated_at).toLocaleString("en-CA")}</div>
        </Card>
        <Card title="Expected loss by segment">
          <GroupBars data={r.by_borrower_type} keyName="borrower_type" horizontal />
        </Card>
        <Card title="Expected loss by province">
          <GroupBars data={[...r.by_province].sort((a, c) => c.expected_loss - a.expected_loss)} keyName="province" horizontal />
        </Card>
      </div>

      <div className="section-title">Largest expected losses</div>
      <Card title="Top 10 exposures" sub="Ranked by expected loss. Bands: Low < 0.5% · Moderate < 2% · Elevated < 5% · High ≥ 5% of EAD.">
        <div className="scroll">
          <table>
            <thead><tr><th>Loan</th><th>Borrower</th><th>Segment</th><th>Rating</th><th>Collateral</th><th className="num">EAD</th><th className="num">Expected loss</th><th>Band</th></tr></thead>
            <tbody>
              {r.top_exposures.map((t) => (
                <tr key={t.loan_id}>
                  <td className="mono">{t.loan_id}</td><td className="mono">{t.borrower_id}</td><td>{t.borrower_type}</td>
                  <td>{t.risk_rating}</td><td>{t.collateral}</td><td className="num">{money(t.ead)}</td>
                  <td className="num">{money(t.expected_loss)}</td>
                  <td><Pill label={t.risk_band} tone={t.risk_band === "High" ? "critical" : t.risk_band === "Elevated" ? "warning" : "neutral"} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </>
  );
}

function Controls({ b }: { b: Bundle }) {
  const r = b.report;
  const conc = r.concentration.map((c) => ({ ...c, pct: +(c.share * 100).toFixed(2) }));
  return (
    <div className="grid two">
      <Card title="Single-borrower concentration" sub="Share of total EAD for the ten largest borrowers. Policy limit: 5%.">
        <ResponsiveContainer width="100%" height={340}>
          <BarChart data={conc} layout="vertical" margin={{ left: 8, right: 56, top: 4, bottom: 4 }}>
            <CartesianGrid horizontal={false} />
            <XAxis type="number" unit="%" axisLine={false} tickLine={false} domain={[0, (max: number) => Math.max(6, Math.ceil(max))]} />
            <YAxis type="category" dataKey="borrower_id" width={70} axisLine={false} tickLine={false} className="mono" />
            <Tooltip cursor={{ fill: "var(--surface-2)" }} content={({ active, payload }) => active && payload?.length ? (
              <div className="tip"><div className="t">{payload[0].payload.borrower_id}</div>
                <div className="r">Share <b>{payload[0].payload.pct}%</b></div>
                <div className="r">EAD <b>{money(payload[0].payload.ead)}</b></div>
                <div className="r">Status <b>{payload[0].payload.breach ? "Breach" : "Within limit"}</b></div></div>) : null} />
            <ReferenceLine x={5} stroke="var(--critical)" strokeDasharray="4 4" label={{ value: "5% limit", position: "top", className: "recharts-text" }} />
            <Bar dataKey="pct" radius={[0, 4, 4, 0]} barSize={16}>
              {conc.map((c) => <Cell key={c.borrower_id} fill={c.breach ? "var(--critical)" : "var(--series-1)"} />)}
              <LabelList dataKey="pct" position="right" formatter={(v) => `${v}%`} style={{ fill: "var(--text-secondary)", fontSize: 12 }} />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </Card>
      <Card title="Control exceptions" sub="Every exception is logged with a reason and surfaced here, in the API and in the batch report.">
        <table>
          <thead><tr><th>Control</th><th className="num">Count</th><th>Status</th></tr></thead>
          <tbody>
            <tr><td>Concentration above 5% of EAD</td><td className="num">{r.concentration.filter((c) => c.breach).length}</td><td><Pill ok={false} label="Escalated" /></td></tr>
            <tr><td>Balance above approved limit</td><td className="num">{r.summary.over_limit_count}</td><td><Pill tone="warning" label="Review" /></td></tr>
            <tr><td>Records failing validation</td><td className="num">{r.rejections.reduce((a, x) => a + x.occurrences, 0)}</td><td><Pill tone="neutral" label="Held back" /></td></tr>
          </tbody>
        </table>
        <div className="section-title">Rejected records</div>
        <table>
          <thead><tr><th>Reason</th><th className="num">Records</th></tr></thead>
          <tbody>{r.rejections.map((x) => <tr key={x.reasons}><td>{x.reasons}</td><td className="num">{x.occurrences}</td></tr>)}</tbody>
        </table>
      </Card>
    </div>
  );
}

function Mainframe({ b }: { b: Bundle }) {
  const [rpt, setRpt] = useState("");
  useEffect(() => { fetch("./data/mainframe/LNRISK.RPT.txt").then((r) => (r.ok ? r.text() : "")).then(setRpt).catch(() => setRpt("")); }, []);
  if (!b.batch) return <div className="empty">Batch artefacts are published by the mainframe workflow.</div>;
  const rec = b.batch.reconciliation;
  return (
    <>
      <div className="grid kpis">
        <Kpi label="Reconciliation" value={rec.breaks === 0 ? "0 breaks" : `${rec.breaks} breaks`} foot="COBOL vs online engine, to the cent" />
        <Kpi label="COBOL expected loss" value={compact(Number(rec.cobol_total_el))} foot={`$${Number(rec.cobol_total_el).toLocaleString("en-CA", { minimumFractionDigits: 2 })}`} />
        <Kpi label="Rejected by LNRISK" value={String(rec.cobol_rejects)} foot={`Online engine: ${rec.online_rejects}`} />
        <Kpi label="Watch-list (D/E)" value={String(b.batch.high_risk_watchlist.length)} foot="DFSORT INCLUDE extract" />
      </div>
      <div className="section-title">Nightly network LRRNIGHT</div>
      <div className="grid two">
        <Card title="Job flow" sub="CA-7 style network: RC 0–4 completes, anything higher holds the successors.">
          <div className="timeline">
            {Object.entries(b.jobs ?? {}).map(([name, j]) => (
              <div className="job" key={name}>
                <b>{name}</b>
                <span>{j.state === "COMPLETE" ? "Completed" : j.state}</span>
                <span className="mono">RC={String(j.rc ?? "----").padStart(4, "0")}</span>
                <Pill ok={j.state === "COMPLETE"} label={j.state === "COMPLETE" ? "OK" : "Held"} />
              </div>
            ))}
          </div>
        </Card>
        <Card title="Reconciliation by rating" sub="Batch totals from SUMOUT compared with the online database.">
          <table>
            <thead><tr><th>Rating</th><th className="num">COBOL EL</th><th className="num">Online EL</th><th>Match</th></tr></thead>
            <tbody>
              {rec.by_rating.map((x) => (
                <tr key={x.rating}><td>{x.rating}</td><td className="num">{money(Number(x.cobol.el), 2)}</td>
                  <td className="num">{money(x.online.expected_loss, 2)}</td><td><Pill ok={x.match} label={x.match ? "Match" : "Break"} /></td></tr>
              ))}
            </tbody>
          </table>
        </Card>
      </div>
      <div className="section-title">LNRISK print report (RPTOUT)</div>
      <Card title="Spool output" sub="Fixed 133-byte print records produced by the COBOL program.">
        <pre className="report">{rpt || "Report not published yet."}</pre>
      </Card>
    </>
  );
}

function Resilience({ b }: { b: Bundle }) {
  const res = b.resilience;
  const st = b.status;
  return (
    <>
      {st && (
        <div className="grid kpis">
          <Kpi label="Service status" value={st.overall === "operational" ? "Operational" : "Degraded"} foot={`Checked ${new Date(st.checked_at).toLocaleString("en-CA")}`} />
          <Kpi label="Availability (SLO 99.5%)" value={pct(st.slo.availability, 2)} foot={`${st.slo.probes} probes`} />
          <Kpi label="Error budget left" value={pct(Math.max(0, st.slo.error_budget_remaining), 0)} foot="Resets as old probes age out" />
          {res?.chaos && <Kpi label="Chaos test availability" value={pct(res.chaos.availability, 2)} foot={`${res.chaos.pods_killed} pods killed, ${res.chaos.requests} requests`} />}
        </div>
      )}
      <div className="section-title">Recovery drills</div>
      <Card title="Measured recovery against objectives" sub="Every pipeline run executes the drills and records the real recovery time (RTO) and data loss window (RPO).">
        {res ? (
          <div className="scroll">
            <table>
              <thead><tr><th>Drill</th><th>Type</th><th className="num">RTO target</th><th className="num">RTO measured</th><th className="num">RPO target</th><th className="num">RPO measured</th><th>Result</th></tr></thead>
              <tbody>
                {res.drills.map((d) => (
                  <tr key={d.name}><td>{d.name}<div className="sub" style={{ margin: 0 }}>{d.detail}</div></td><td>{d.kind}</td>
                    <td className="num">{d.rto_target_s}s</td><td className="num">{d.rto_measured_s}s</td>
                    <td className="num">{d.rpo_target_s}s</td><td className="num">{d.rpo_measured_s}s</td>
                    <td><Pill ok={d.passed} label={d.passed ? "Passed" : "Failed"} /></td></tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : <div className="empty">Drill results are published by the resilience workflow.</div>}
      </Card>
      {res?.bia && (
        <>
          <div className="section-title">Business impact analysis</div>
          <Card title="Critical service map" sub="Recovery objectives by tier, with the dependencies each service needs first.">
            <table>
              <thead><tr><th>Service</th><th>Tier</th><th>RTO</th><th>RPO</th><th>Depends on</th></tr></thead>
              <tbody>{res.bia.map((x) => <tr key={x.service}><td>{x.service}</td><td>{x.tier}</td><td>{x.rto}</td><td>{x.rpo}</td><td>{x.depends_on.join(", ") || "-"}</td></tr>)}</tbody>
            </table>
          </Card>
        </>
      )}
      {st && (
        <>
          <div className="section-title">Synthetic probes</div>
          <Card title="Latest state-of-health check">
            <table>
              <thead><tr><th>Probe</th><th className="num">Latency</th><th>Detail</th><th>Status</th></tr></thead>
              <tbody>{st.probes.map((p) => <tr key={p.name}><td>{p.name}</td><td className="num">{p.latency_ms} ms</td><td>{p.detail}</td><td><Pill ok={p.ok} label={p.ok ? "Up" : "Down"} /></td></tr>)}</tbody>
            </table>
          </Card>
        </>
      )}
    </>
  );
}

function AI({ b }: { b: Bundle }) {
  const e = b.evals;
  return (
    <div className="grid two">
      <Card title="How the AI analyst stays honest" sub="The model may only answer from tool results. Every figure and ID in its answer is checked against the data before it is shown; anything unsupported falls back to a rules-based answer.">
        <table>
          <tbody>
            <tr><td>Model access</td><td>GitHub Models (OpenAI-compatible), via the workflow token</td></tr>
            <tr><td>Tools</td><td className="mono">get_portfolio_summary · get_breakdown · get_top_exposures · get_exceptions</td></tr>
            <tr><td>Guardrails</td><td>Figures within tolerance · IDs must exist · banned phrases · length limit</td></tr>
            <tr><td>Fallback</td><td>Deterministic planner + templates (no AI service required)</td></tr>
          </tbody>
        </table>
        {e && <p className="source-tag">Last evaluation: {e.passed}/{e.total} cases passed · LLM used: {e.llm_used ? "yes" : "no (rules fallback)"}</p>}
      </Card>
      <Card title="Evaluation suite" sub="Run on every change in CI. A case passes when the right tools were called and the answer is grounded.">
        {e ? (
          <table>
            <thead><tr><th>Question</th><th>Tools</th><th>Result</th></tr></thead>
            <tbody>{e.cases.map((c) => (
              <tr key={c.question} title={c.answer}><td>{c.question}<div className="sub" style={{ margin: "4px 0 0" }}>{c.answer}</div></td>
                <td className="mono">{c.tools.join(", ")}</td><td><Pill ok={c.tool_selection_ok && c.grounded} label={c.tool_selection_ok && c.grounded ? "Pass" : "Fail"} /></td></tr>
            ))}</tbody>
          </table>
        ) : <div className="empty">Evaluation results are published by the pipeline.</div>}
      </Card>
    </div>
  );
}

function Capabilities({ b }: { b: Bundle }) {
  const caps = b.capabilities ?? [];
  const areas = useMemo(() => [...new Set(caps.map((c) => c.area))], [caps]);
  const verified = caps.filter((c) => c.verified).length;
  return (
    <>
      <div className="grid kpis">
        <Kpi label="Capabilities" value={String(caps.length)} foot={`${areas.length} areas`} />
        <Kpi label="Verified by CI" value={`${verified}/${caps.length}`} foot="Evidence files exist and the pipeline passed" />
      </div>
      {areas.map((a) => (
        <div key={a}>
          <div className="section-title">{a}</div>
          <Card title={`${caps.filter((c) => c.area === a).length} capabilities`}>
            <div className="scroll"><table>
              <thead><tr><th>ID</th><th>Capability</th><th>Evidence</th><th>Status</th></tr></thead>
              <tbody>{caps.filter((c) => c.area === a).map((c) => (
                <tr key={c.id}><td className="mono">{c.id}</td><td>{c.capability}</td>
                  <td className="mono">{c.evidence.map((p) => <div key={p}><a href={`${REPO}/blob/main/${p}`}>{p}</a></div>)}</td>
                  <td><Pill ok={c.verified} label={c.verified ? "Verified" : "Missing"} /></td></tr>
              ))}</tbody>
            </table></div>
          </Card>
        </div>
      ))}
    </>
  );
}

export default function App() {
  const [bundle, setBundle] = useState<Bundle | null>(null);
  const [error, setError] = useState("");
  const [tab, setTab] = useState<Tab>(() => (TABS.find((t) => t.toLowerCase().replace(/\s/g, "-") === location.hash.slice(1)) ?? "Overview"));
  const [theme, setTheme] = useState<string>(() => { try { return localStorage.getItem("lrr-theme") ?? ""; } catch { return ""; } });

  useEffect(() => { loadAll().then(setBundle).catch((e: Error) => setError(e.message)); }, []);
  useEffect(() => {
    if (theme) document.documentElement.dataset.theme = theme; else delete document.documentElement.dataset.theme;
    try { if (theme) localStorage.setItem("lrr-theme", theme); } catch { /* storage unavailable */ }
  }, [theme]);
  const choose = (t: Tab) => { setTab(t); history.replaceState(null, "", `#${t.toLowerCase().replace(/\s/g, "-")}`); };
  const isDark = theme ? theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;

  return (
    <>
      <header className="hero">
        <div className="wrap">
          <div className="topbar">
            <div className="brand"><Logo /> Loan Risk Reporter</div>
            <nav className="top-links" aria-label="Project links">
              <a href="./docs/">Docs</a>
              <a href="./api/">API reference</a>
              <a href="./console/">Ops console</a>
              <a href={REPO}>GitHub</a>
              <button onClick={() => setTheme(isDark ? "light" : "dark")} aria-label="Toggle colour theme">{isDark ? "☀ Light" : "☾ Dark"}</button>
            </nav>
          </div>
          <h1>Credit risk, from loan book<br />to board report.</h1>
          <p className="lede">Expected-loss analytics with live control exceptions, a COBOL batch that reconciles to the cent, measured disaster-recovery drills and an AI analyst that can only quote real figures.</p>
          <div className="chips">
            {["Python 3.14", "FastAPI", "React", "Angular", "COBOL · JCL", "PostgreSQL", "Kubernetes", "Azure Bicep", "GitHub Models"].map((c) => <span className="chip" key={c}>{c}</span>)}
          </div>
        </div>
      </header>
      <div className="wrap">
        <div className="tabs" role="tablist">
          {TABS.map((t) => <button key={t} role="tab" aria-selected={t === tab} onClick={() => choose(t)}>{t}</button>)}
        </div>
        <main>
          {error && <div className="card">{error}</div>}
          {!bundle && !error && <div className="empty">Loading portfolio…</div>}
          {bundle && tab === "Overview" && <Overview b={bundle} />}
          {bundle && tab === "Controls" && <Controls b={bundle} />}
          {bundle && tab === "Mainframe batch" && <Mainframe b={bundle} />}
          {bundle && tab === "Resilience" && <Resilience b={bundle} />}
          {bundle && tab === "AI analyst" && <AI b={bundle} />}
          {bundle && tab === "Capabilities" && <Capabilities b={bundle} />}
        </main>
      </div>
      <footer>
        <div className="wrap">
          <span>Loan Risk Reporter v{bundle?.report.version ?? "2"} · MIT licensed · synthetic data only</span>
          <span><a href={REPO}>Source</a> · <a href="./docs/">Documentation</a> · <a href={`${REPO}/actions`}>Pipeline runs</a></span>
        </div>
      </footer>
    </>
  );
}
