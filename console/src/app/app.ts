// SPDX-License-Identifier: MIT
import { ChangeDetectionStrategy, Component, computed, signal } from "@angular/core";

interface Probe { name: string; ok: boolean; latency_ms: number; detail: string }
interface Status {
  checked_at: string; overall: string; probes: Probe[];
  slo: { availability: number; slo: number; error_budget_remaining: number; probes: number };
  incident?: { short_description: string; priority: string; response_sla_minutes: number };
}
type JobLog = Record<string, { state: string; rc: number | null; seconds?: number }>;
interface Drill { name: string; kind: string; rto_measured_s: number; rto_target_s: number; passed: boolean }

async function get<T>(path: string): Promise<T | null> {
  try {
    const r = await fetch(`../data/${path}`, { cache: "no-cache" });
    return r.ok ? ((await r.json()) as T) : null;
  } catch {
    return null;
  }
}

/** Operator's single pane: service health, error budget, batch network and DR readiness. */
@Component({
  selector: "ops-console",
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <header>
      <div class="title"><span class="logo">▮▮▮</span> Ops Console <small>Loan Risk Reporter</small></div>
      <nav><a href="../">Dashboard</a><a href="../docs/runbooks/">Runbooks</a><a href="../api/">API</a></nav>
    </header>
    <main>
      <section class="banner" [class.bad]="status()?.overall !== 'operational'">
        @if (status(); as s) {
          <strong>{{ s.overall === 'operational' ? 'All systems operational' : 'Service degraded' }}</strong>
          <span>Last check {{ s.checked_at }}</span>
        } @else {
          <strong>Waiting for the first health check</strong>
        }
      </section>

      <div class="cards">
        <div class="card"><label>Availability</label><b>{{ pct(status()?.slo?.availability) }}</b><small>SLO {{ pct(status()?.slo?.slo) }}</small></div>
        <div class="card"><label>Error budget left</label><b>{{ pct(budget()) }}</b><small>{{ status()?.slo?.probes ?? 0 }} probes</small></div>
        <div class="card"><label>Batch jobs complete</label><b>{{ jobsDone() }} / {{ jobNames().length }}</b><small>Network LRRNIGHT</small></div>
        <div class="card"><label>DR drills passed</label><b>{{ drillsPassed() }} / {{ drills().length }}</b><small>Measured each run</small></div>
      </div>

      @if (status()?.incident; as inc) {
        <section class="panel incident">
          <h2>Open incident</h2>
          <p><b>{{ inc.priority }}</b> · {{ inc.short_description }} · respond within {{ inc.response_sla_minutes }} min</p>
        </section>
      }

      <div class="split">
        <section class="panel">
          <h2>Synthetic probes</h2>
          <table>
            <tr><th>Probe</th><th>Latency</th><th>Detail</th><th></th></tr>
            @for (p of status()?.probes ?? []; track p.name) {
              <tr><td>{{ p.name }}</td><td>{{ p.latency_ms }} ms</td><td>{{ p.detail }}</td>
                <td><span class="tag" [class.ok]="p.ok">{{ p.ok ? '✓ Up' : '✕ Down' }}</span></td></tr>
            } @empty { <tr><td colspan="4" class="muted">No probe data yet.</td></tr> }
          </table>
        </section>
        <section class="panel">
          <h2>Batch network</h2>
          <table>
            <tr><th>Job</th><th>RC</th><th>Seconds</th><th></th></tr>
            @for (name of jobNames(); track name) {
              <tr><td class="mono">{{ name }}</td><td class="mono">{{ jobs()![name].rc ?? '----' }}</td><td>{{ jobs()![name].seconds ?? '-' }}</td>
                <td><span class="tag" [class.ok]="jobs()![name].state === 'COMPLETE'">{{ jobs()![name].state }}</span></td></tr>
            } @empty { <tr><td colspan="4" class="muted">No batch run published yet.</td></tr> }
          </table>
        </section>
        <section class="panel">
          <h2>Disaster recovery</h2>
          <table>
            <tr><th>Drill</th><th>RTO</th><th></th></tr>
            @for (d of drills(); track d.name) {
              <tr><td>{{ d.name }}</td><td>{{ d.rto_measured_s }}s / {{ d.rto_target_s }}s</td>
                <td><span class="tag" [class.ok]="d.passed">{{ d.passed ? '✓ Passed' : '✕ Failed' }}</span></td></tr>
            } @empty { <tr><td colspan="3" class="muted">No drill results yet.</td></tr> }
          </table>
        </section>
      </div>
    </main>
  `,
  styles: `
    header { display:flex; justify-content:space-between; align-items:center; padding:16px 28px; border-bottom:1px solid var(--line); }
    .title { font-weight:700; font-size:17px; } .title small { color:var(--muted); font-weight:500; margin-left:8px; }
    .logo { color:var(--accent); letter-spacing:-3px; margin-right:6px; }
    nav a { color:var(--muted); margin-left:18px; text-decoration:none; } nav a:hover { color:var(--text); }
    main { max-width:1200px; margin:0 auto; padding:24px 28px 60px; }
    .banner { display:flex; justify-content:space-between; padding:14px 18px; border-radius:12px; background:rgba(10,172,35,.12); border:1px solid rgba(10,172,35,.4); }
    .banner.bad { background:rgba(220,60,61,.12); border-color:rgba(220,60,61,.45); }
    .banner span { color:var(--muted); }
    .cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:14px; margin:18px 0; }
    .card, .panel { background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:16px 18px; }
    .card label { color:var(--muted); font-size:12.5px; display:block; } .card b { font-size:26px; display:block; margin:4px 0; }
    .card small { color:var(--muted); }
    .split { display:grid; grid-template-columns:repeat(auto-fit,minmax(340px,1fr)); gap:14px; }
    h2 { font-size:14px; margin:0 0 10px; }
    table { width:100%; border-collapse:collapse; font-size:13px; }
    th { text-align:left; color:var(--muted); font-weight:600; padding:6px 8px; border-bottom:1px solid var(--line); }
    td { padding:7px 8px; border-bottom:1px solid #222; }
    .tag { font-size:12px; padding:2px 8px; border-radius:999px; border:1px solid var(--line); background:rgba(220,60,61,.15); }
    .tag.ok { background:rgba(10,172,35,.15); }
    .mono { font-family: ui-monospace, Menlo, monospace; } .muted { color:var(--muted); }
    .incident { border-color: rgba(220,60,61,.5); margin-bottom:14px; }
  `,
})
export class OpsConsole {
  readonly status = signal<Status | null>(null);
  readonly jobs = signal<JobLog | null>(null);
  readonly drills = signal<Drill[]>([]);
  readonly jobNames = computed(() => Object.keys(this.jobs() ?? {}));
  readonly jobsDone = computed(() => Object.values(this.jobs() ?? {}).filter((j) => j.state === "COMPLETE").length);
  readonly drillsPassed = computed(() => this.drills().filter((d) => d.passed).length);
  readonly budget = computed(() => Math.max(0, this.status()?.slo?.error_budget_remaining ?? 0));

  constructor() {
    get<Status>("status.json").then((s) => this.status.set(s));
    get<JobLog>("mainframe/CA7.LOG.json").then((j) => this.jobs.set(j));
    get<{ drills: Drill[] }>("resilience.json").then((r) => this.drills.set(r?.drills ?? []));
  }

  pct(v: number | undefined | null): string {
    return v == null ? "–" : `${(v * 100).toFixed(2)}%`;
  }
}
