// SPDX-License-Identifier: MIT
// Data contracts for the JSON the pipeline publishes next to the dashboard.

export interface Group {
  loan_count: number;
  ead: number;
  expected_loss: number;
  [key: string]: string | number;
}

export interface Report {
  generated_at: string;
  version: string;
  summary: {
    loan_count: number;
    total_balance: number;
    total_ead: number;
    total_expected_loss: number;
    el_rate: number;
    over_limit_count: number;
  };
  by_rating: Group[];
  by_borrower_type: Group[];
  by_province: Group[];
  top_exposures: {
    loan_id: string;
    borrower_id: string;
    borrower_type: string;
    risk_rating: string;
    collateral: string;
    ead: number;
    expected_loss: number;
    risk_band: string;
  }[];
  concentration: { borrower_id: string; loan_count: number; ead: number; share: number; breach: boolean }[];
  rejections: { reasons: string; occurrences: number }[];
}

export interface Narrative { source: string; model?: string; text: string; note?: string }

export interface Evals {
  passed: number;
  total: number;
  llm_used: boolean;
  cases: { question: string; source: string; tools: string[]; tool_selection_ok: boolean; grounded: boolean; answer: string }[];
}

export interface Batch {
  report_lines: number;
  rejects: { record: string; reason: string }[];
  high_risk_watchlist: string[];
  reconciliation: {
    by_rating: { rating: string; cobol: Record<string, string>; online: Record<string, number>; match: boolean }[];
    total_match: boolean;
    cobol_total_el: string;
    online_total_el: number;
    cobol_rejects: number;
    online_rejects: number;
    breaks: number;
  };
}

export type JobLog = Record<string, { state: string; rc: number | null; seconds?: number }>;

export interface Resilience {
  generated_at: string;
  drills: { name: string; kind: string; rto_target_s: number; rto_measured_s: number; rpo_target_s: number; rpo_measured_s: number; passed: boolean; detail: string }[];
  chaos?: { requests: number; failures: number; availability: number; pods_killed: number; target: number; passed: boolean };
  bia?: { service: string; tier: string; rto: string; rpo: string; depends_on: string[] }[];
}

export interface Status {
  checked_at: string;
  overall: string;
  probes: { name: string; ok: boolean; latency_ms: number; detail: string }[];
  slo: { probes: number; availability: number; slo: number; error_budget_remaining: number };
}

export interface Capability { id: string; area: string; capability: string; evidence: string[]; verified: boolean }

export interface Bundle {
  report: Report;
  narrative?: Narrative;
  evals?: Evals;
  batch?: Batch;
  jobs?: JobLog;
  resilience?: Resilience;
  status?: Status;
  capabilities?: Capability[];
}

async function get<T>(path: string): Promise<T | undefined> {
  try {
    const r = await fetch(`./data/${path}`, { cache: "no-cache" });
    return r.ok ? ((await r.json()) as T) : undefined;
  } catch {
    return undefined;
  }
}

export async function loadAll(): Promise<Bundle> {
  const [report, narrative, evals, batch, jobs, resilience, status, capabilities] = await Promise.all([
    get<Report>("risk_report.json"),
    get<Narrative>("narrative.json"),
    get<Evals>("ai_evals.json"),
    get<Batch>("mainframe/batch_summary.json"),
    get<JobLog>("mainframe/CA7.LOG.json"),
    get<Resilience>("resilience.json"),
    get<Status>("status.json"),
    get<Capability[]>("capabilities.json"),
  ]);
  if (!report) throw new Error("risk_report.json is missing - run the pipeline first");
  return { report, narrative, evals, batch, jobs, resilience, status, capabilities };
}

export const money = (v: number, digits = 0) =>
  v.toLocaleString("en-CA", { style: "currency", currency: "CAD", maximumFractionDigits: digits, minimumFractionDigits: digits }).replace("CA", "");

export const compact = (v: number) =>
  "$" + Intl.NumberFormat("en-CA", { notation: "compact", maximumFractionDigits: 1 }).format(v);

export const pct = (v: number, digits = 2) => `${(v * 100).toFixed(digits)}%`;
