/* V1.2 research workspace (A). Read-only pages never start an analysis:
 * this file never calls the synchronous analyze endpoint and holds no API key or token. */
(() => {
  "use strict";

  const CFG = window.RESEARCH_UI || {};
  const TZ = "Asia/Taipei";
  const FAV_KEY = "fintech-agent.favorites.v1";
  const FAV_MAX = 5;
  const FAV_ALLOWED = ["2330", "2317", "2454", "2379", "3034"];
  const POLL_MS = 2000;
  const TERMINAL = ["succeeded", "insufficient_evidence", "timed_out", "failed", "cancelled"];

  const $ = sel => document.querySelector(sel);
  const pageStatus = $("#pageStatus");

  const STATUS_TEXT = {
    queued: ["排隊中", "b-neutral"],
    running: ["執行中", "b-run"],
    paused_quota: ["暫停：配額", "b-warn"],
    succeeded: ["研究完成・待人工核准", "b-ok"],
    insufficient_evidence: ["資料不足", "b-warn"],
    timed_out: ["逾時停止", "b-bad"],
    failed: ["失敗", "b-bad"],
    cancelled: ["已取消", "b-neutral"]
  };
  const STAGE_TEXT = { research: "研究", tools: "工具", review: "覆核", revision: "修正", finished: "結束" };
  const ROLE_TEXT = { researcher: "Researcher", reviewer: "Reviewer", system: "系統" };
  const RISK_CLS = { high: "b-bad", medium: "b-warn", low: "b-ok", unassessed: "b-neutral" };
  const VAL_CLS = { below_model: "b-run", above_model: "b-run", near_model: "b-neutral", undeterminable: "b-neutral" };
  const DECISION = { pass: ["通過", "b-ok"], revise: ["退回修正", "b-warn"], insufficient: ["資料不足", "b-bad"] };
  const SEVERITY = { critical: ["critical", "b-bad"], minor: ["minor", "b-warn"] };
  const ISSUE_SOURCE = { rules: "確定性規則", model: "Reviewer 模型", both: "模型＋規則", recorded: "紀錄檔", unknown: "—" };
  const RISK_NOTE = "資料品質風險只代表既定資料檢查的結果；「低」不代表股價風險低。";

  function pct(v) { return (v * 100).toFixed(1) + "%"; }
  function riskBadge(dq) { return dq ? badge(dq.label, RISK_CLS[dq.level] || "b-neutral") : badge("資料品質風險：未評估", "b-neutral"); }
  function valuationText(v) {
    if (!v) return "未提供";
    return v.gap !== null && v.gap !== undefined ? `${v.label}（差距 ${pct(v.gap)}）` : `${v.label}${v.reason ? `：${v.reason}` : ""}`;
  }
  const PDF_TEXT = { not_available: "線上 PDF 尚未提供", published: "可預覽／下載", pdf_failed: "PDF 產製失敗" };
  // A FIXTURE row is test data for the interface: say so in words, not only with a badge (W10 CR, W11-A).
  const FIXTURE_NOTE = "測試資料（FIXTURE）：用來測介面，不是 Agent 的研究結果，也沒有 PDF。";
  function labelBadge(r) {
    if (r.synthetic_fixture) return badge("FIXTURE", "b-fixture");
    return r.run_label === "MOCK" ? badge("MOCK 測試報告", "b-fixture") : badge("LIVE", "b-run");
  }
  function pdfLinks(r) {
    if (!r.pdf_url) return "";
    return `<a class="btn-link" href="${esc(r.pdf_url)}" target="_blank" rel="noopener">預覽 PDF</a>
      <a class="btn-link" href="${esc(r.download_url)}" download>下載 PDF</a>`;
  }
  // JSON responses come back with sorted keys ("10.0%" before "8.0%"); order WACC / g numerically.
  function numKeys(o) { return Object.keys(o).sort((a, b) => parseFloat(a) - parseFloat(b)); }
  function num(v, nd = 2) { return v === null || v === undefined ? "NA" : Number(v).toLocaleString("zh-TW", { minimumFractionDigits: nd, maximumFractionDigits: nd }); }
  const OUTCOME_TEXT = { succeeded: null, insufficient_evidence: ["研究結果：資料不足", "b-warn"] };

  function esc(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }
  function fmtTime(iso, withSeconds = false) {
    if (!iso) return "—";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return esc(iso);
    const opts = { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hour12: false };
    if (withSeconds) opts.second = "2-digit";
    return new Intl.DateTimeFormat("zh-TW", opts).format(d);
  }
  function badge(text, cls) { return `<span class="badge ${cls}">${esc(text)}</span>`; }
  function setStatus(text) { pageStatus.textContent = text; }

  /* W08-A: the server has one sync worker (Render Free). While it renders a PDF (about 30 s there) or wakes up
   * after idling (about 50 s), requests wait. Say so after 5 s instead of looking frozen, and give up after
   * TIMEOUT_MS so callers can retry. Model requests are never made from here. */
  const SLOW_MS = 5000;
  const TIMEOUT_MS = 25000;
  const PUBLISH_TIMEOUT_MS = 180000;
  let slowCount = 0, statusBeforeSlow = null;
  function markSlow(on) {
    if (on) {
      if (slowCount++ === 0) statusBeforeSlow = pageStatus.textContent;
      setStatus("伺服器回應較慢（剛喚醒或正在產生 PDF），請稍候…");
    } else if (--slowCount === 0 && statusBeforeSlow !== null) {
      setStatus(statusBeforeSlow); statusBeforeSlow = null;
    }
  }

  async function getJson(url, options = {}, timeoutMs = TIMEOUT_MS) {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), timeoutMs);
    let slow = false;
    const slowTimer = setTimeout(() => { slow = true; markSlow(true); }, SLOW_MS);
    let res;
    try {
      res = await fetch(url, { ...options, signal: ctrl.signal });
    } catch (err) {
      throw Object.assign(new Error(err.name === "AbortError" ? `伺服器 ${Math.round(timeoutMs / 1000)} 秒內沒有回應` : "網路連線失敗"),
        { status: 0, timeout: err.name === "AbortError" });
    } finally {
      clearTimeout(timer); clearTimeout(slowTimer);
      if (slow) markSlow(false);
    }
    const type = res.headers.get("content-type") || "";
    const body = type.includes("application/json") ? await res.json() : null;
    if (!body) throw Object.assign(new Error(`伺服器回應非 JSON（HTTP ${res.status}）`), { status: res.status });
    if (!res.ok || body.ok === false) {
      throw Object.assign(new Error(body.message || body.error || `HTTP ${res.status}`), { status: res.status, body });
    }
    return body;
  }

  /* ---------------- favourites (localStorage, ≤5 codes, nothing else) ---------------- */
  const Favorites = {
    read() {
      try {
        const raw = JSON.parse(localStorage.getItem(FAV_KEY) || "[]");
        return Array.isArray(raw) ? raw.filter(c => FAV_ALLOWED.includes(c)).slice(0, FAV_MAX) : [];
      } catch { return []; }
    },
    write(list) {
      try { localStorage.setItem(FAV_KEY, JSON.stringify(list.slice(0, FAV_MAX))); return true; } catch { return false; }
    },
    add(code) {
      const list = this.read();
      if (!FAV_ALLOWED.includes(code) || list.includes(code)) return list;
      if (list.length >= FAV_MAX) { setStatus(`收藏最多 ${FAV_MAX} 檔，請先移除一檔`); return list; }
      list.push(code); this.write(list); return list;
    },
    remove(code) { const list = this.read().filter(c => c !== code); this.write(list); return list; }
  };

  function renderFavorites() {
    const list = Favorites.read();
    $("#favList").innerHTML = list.length
      ? list.map(code => `<span class="fav">★ ${esc(code)}${CFG.comparisonOnly.includes(code) ? "（比較）" : ""}
          <button type="button" data-unfav="${esc(code)}" aria-label="移除收藏 ${esc(code)}">×</button></span>`).join("")
      : `<span class="hint" style="margin:0">尚無收藏。收藏只影響清單篩選，不會啟動研究。</span>`;
    const selected = currentTicker();
    const on = list.includes(selected);
    const btn = $("#favToggle");
    btn.textContent = on ? `★ 已收藏 ${selected}` : `☆ 收藏 ${selected}`;
    btn.setAttribute("aria-pressed", String(on));
    renderReports();
  }

  /* ---------------- published reports (server metadata, read-only) ---------------- */
  let published = null;
  let publishedError = null;

  // Transient failures (no answer, 5xx) retry automatically with backoff; the user can also retry at once.
  const transient = err => !err.status || err.status >= 500;
  function retryLater(fn, attempt) { const wait = Math.min(5000 * 2 ** attempt, 40000); setTimeout(() => fn(attempt + 1), wait); return wait; }
  let publishedRetry = null;

  async function loadPublished(attempt = 0) {
    try {
      published = await getJson("/api/ui/published");
      publishedError = null; publishedRetry = null;
    } catch (err) {
      published = null; publishedError = err;
      publishedRetry = transient(err) && attempt < 4 ? retryLater(loadPublished, attempt) : null;
    }
    renderReports();
  }

  function renderReports() {
    const box = $("#reportList");
    if (publishedError) {
      box.innerHTML = `<div class="empty error-box">已發布清單讀取失敗：${esc(publishedError.message)}${publishedRetry ? `；${Math.round(publishedRetry / 1000)} 秒後自動重試` : ""}
        <div class="actions" style="justify-content:center;margin-top:8px"><button type="button" class="ghost" data-retry="published">立即重試</button></div></div>`;
      return;
    }
    if (!published) return;
    // The fixture rows still render when the report store is down; say that the real reports are missing for now,
    // so the list never reads as if they were withdrawn (W12-A, Render 12/02).
    const storeNote = published.store_error ? `<div class="empty error-box" style="margin-bottom:10px">已發布的 LIVE 報告暫時讀不到：報告版本庫連線失敗，報告沒有被撤下。下面只剩測試資料（FIXTURE）。
        <div class="hint" style="margin:6px 0 0">${esc(published.store_error)}</div>
        <div class="actions" style="justify-content:center;margin-top:8px"><button type="button" class="ghost" data-retry="published">重新讀取</button></div></div>` : "";
    const favs = Favorites.read();
    let rows = published.reports.slice();
    if ($("#onlyFav").checked) rows = rows.filter(r => favs.includes(r.ticker));
    const dir = $("#sortOrder").value === "asc" ? 1 : -1;
    rows.sort((a, b) => dir * (Date.parse(a.published_at || 0) - Date.parse(b.published_at || 0)));
    if (!rows.length) {
      box.innerHTML = storeNote + `<div class="empty">${$("#onlyFav").checked ? "收藏中的股票還沒有已發布研究。" : "目前沒有已發布研究。"}</div>`;
      return;
    }
    box.innerHTML = storeNote + rows.map(r => {
      const outcome = OUTCOME_TEXT[r.research_outcome];
      const dq = r.data_quality;
      return `<article class="report-card" data-report="${esc(r.report_version_id)}">
        <header>
          <b>${esc(r.ticker)} ${esc(r.company)}</b>
          <span class="tags">${labelBadge(r)}${badge("已發布", "b-ok")}${favs.includes(r.ticker) ? badge("★ 收藏", "b-run") : ""}</span>
        </header>
        <div class="meta">
          <span>版本 <b class="mono">${esc(r.report_version_id)}</b>${r.version_no ? `（第 ${esc(r.version_no)} 版${r.versions_published > 1 ? `，最新；另有 ${r.versions_published - 1} 個舊版在報告詳情` : ""}）` : ""}</span>
          <span>發布 <b>${fmtTime(r.published_at)}</b></span>
          <span>資料截止 <b>${fmtTime(r.cutoff_at)}</b></span>
          <span>財報期 <b>${esc(r.financial_period || "NA（無可用財報）")}</b></span>
          <span>來源更新 <b>${fmtTime(r.data_updated_at)}</b></span>
          <span>估值狀態 <b>${esc(valuationText(r.valuation))}</b></span>
          <span>PDF <b>${esc(PDF_TEXT[r.pdf_status] || "未提供")}</b></span>
        </div>
        <div class="tags">
          ${riskBadge(dq)}
          ${outcome ? badge(outcome[0], outcome[1]) : ""}
          ${r.snapshot_stale ? badge("快照過期", "b-warn") : ""}
        </div>
        ${dq && dq.level !== "low" && dq.reasons && dq.reasons.length ? `<div class="hint" style="margin:0">${esc(dq.reasons.join("；"))}</div>` : ""}
        ${r.synthetic_fixture ? `<div class="hint fixture-note" style="margin:0">${FIXTURE_NOTE}</div>` : ""}
        <div class="actions"><button type="button" class="ghost" data-open-report="${esc(r.report_version_id)}">開啟報告</button>${pdfLinks(r)}</div>
      </article>`;
    }).join("");
  }

  /* ---------------- research entry (MOCK only) ---------------- */
  function currentTicker() {
    const el = document.querySelector('input[name="ticker"]:checked');
    return el ? el.value : CFG.researchTickers[0];
  }

  function sessionNonce() {
    try {
      let n = sessionStorage.getItem("fintech-agent.ui-nonce");
      if (!n) { n = Math.random().toString(36).slice(2, 10); sessionStorage.setItem("fintech-agent.ui-nonce", n); }
      return n;
    } catch { return "nostorage"; }
  }

  function cutoffIso() {
    const v = $("#cutoff").value; // local wall time, interpreted as Asia/Taipei
    return v ? `${v}:00+08:00` : "";
  }

  let inFlight = false;
  async function submitJob(event) {
    event.preventDefault();
    if (!CFG.mockEnabled || inFlight) return;
    const ticker = currentTicker();
    if (!CFG.researchTickers.includes(ticker)) { setStatus(`${ticker} 不能建立研究 job`); return; }
    const cutoff = cutoffIso();
    if (!cutoff) { setStatus("請填資料截止時間"); return; }
    const mode = $("#mode").value;
    const scenario = $("#scenario") ? $("#scenario").value : "succeeded";
    const key = `ui-${ticker}-${cutoff}-${mode}-${scenario}-${sessionNonce()}`;
    inFlight = true;
    $("#submitJob").disabled = true;
    setStatus("送出研究中…");
    try {
      const body = await getJson("/api/ui/mock/jobs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ticker, cutoff_at: cutoff, mode, scenario, idempotency_key: key })
      });
      setStatus(body.created ? "已建立 MOCK job" : "相同條件已有 job，沿用原 job");
      openJob(body.job.job_id);
    } catch (err) {
      renderJobError(err);
      setStatus("送出失敗");
    } finally {
      inFlight = false;
      $("#submitJob").disabled = !CFG.mockEnabled;
    }
  }

  /* ---------------- job status + trace (from the job DB) ---------------- */
  let pollTimer = null;
  let currentJobId = null;
  let pollFailures = 0;
  let lastJob = null;

  function openJob(jobId) {
    currentJobId = jobId;
    currentReplayId = null;
    pollFailures = 0;
    lastJob = null;
    const url = new URL(location.href);
    url.searchParams.set("job", jobId);
    url.searchParams.delete("replay");
    history.replaceState(null, "", url);
    $("#jobPanel").innerHTML = `<div class="empty">讀取 job 狀態中…</div>`;
    poll();
  }

  async function poll() {
    clearTimeout(pollTimer);
    if (!currentJobId) return;
    const jobId = currentJobId;
    try {
      const body = await getJson(`/api/ui/jobs/${encodeURIComponent(jobId)}`);
      if (jobId !== currentJobId) return;
      if (pollFailures) setStatus("已重新連線，狀態從資料庫重新讀取");
      pollFailures = 0;
      lastJob = body.job;
      renderJob(body.job, body.events);
      renderTrace(body.events);
      renderReview(body.job.review_view, { live: true });
      if (!TERMINAL.includes(body.job.status)) pollTimer = setTimeout(poll, POLL_MS);
      else setStatus(`job ${STATUS_TEXT[body.job.status][0]}`);
    } catch (err) {
      if (err.status >= 500 || !err.status) {
        // Transient: keep the last good state on screen and retry with backoff.
        pollFailures += 1;
        const wait = Math.min(POLL_MS * 2 ** pollFailures, 30000);
        if (lastJob) renderJob(lastJob, null, `連線中斷（${esc(err.message)}），${Math.round(wait / 1000)} 秒後重試，第 ${pollFailures} 次。畫面保留最後一次讀到的狀態；job 仍在伺服器，重新整理也不會遺失。`);
        else renderJobError(err);
        setStatus("連線中斷，稍後自動重試");
        pollTimer = setTimeout(poll, wait);
      } else {
        renderJobError(err);
      }
    }
  }

  function meter(label, used, max, unit = "") {
    const value = Number(used) || 0;
    const pct = Math.min(100, Math.round((value / max) * 100));
    return `<div class="meter"><span>${esc(label)}</span><span class="bar"><i class="${pct >= 100 ? "full" : ""}" style="width:${pct}%"></i></span><span>${esc(value)}${unit}/${max}${unit}</span></div>`;
  }

  function syncEntry(job) {
    const radio = document.getElementById(`t${job.ticker}`);
    if (radio && !radio.checked) { radio.checked = true; renderFavorites(); }
  }

  function renderJob(job, events, connNote) {
    syncEntry(job);
    // a REPLAY is a record: it is never waiting for anyone's approval
    const [text, cls] = job.replay && job.status === "succeeded" ? ["覆核通過（回放紀錄，不發布）", "b-ok"]
      : STATUS_TEXT[job.status] || [job.status, "b-neutral"];
    let note = "";
    if (job.status === "queued") note = `<p class="hint">一次只執行 1 個 job，前面還有 ${esc(job.queue_ahead ?? 0)} 個。</p>`;
    const NOTES = {
      insufficient_evidence: "資料不足時不產生買賣評級；具體缺口見停止原因與軌跡。",
      paused_quota: "已暫停：額度用盡時保存檢查點。恢復後沿用累計請求數，不會歸零；不會自動狂重試。",
      failed: "執行失敗：已完成的步驟保留在軌跡中；失敗不會被標成完成。",
      timed_out: "主動執行時間達 180 秒上限，已停止並保存檢查點，不冒充成功。",
      cancelled: "已由操作者取消；已花費的預算與已完成步驟保留。",
      succeeded: "研究流程完成，但尚未經人工核准，所以不會出現在已發布清單。"
    };
    if (NOTES[job.status]) note = `<p class="hint">${esc(NOTES[job.status])}</p>`;
    const recovered = (events || []).some(e => e.event_type === "lease_recovered");
    $("#jobPanel").innerHTML = `
      ${connNote ? `<div class="conn" role="status">${connNote}</div>` : ""}
      <div class="actions">${badge(text, cls)}${badge(`階段：${STAGE_TEXT[job.stage] || job.stage}`, "b-neutral")}${job.mock ? badge("MOCK", "b-fixture") : ""}${job.replay ? badge("REPLAY", "b-fixture") : ""}${job.replay && job.replay.agent_version ? badge(job.replay.agent_version, "b-neutral") : ""}${job.replay && job.replay.demo_path ? badge(job.replay.demo_path, "b-neutral") : ""}</div>
      ${note}
      ${recovered ? `<p class="hint">worker 中途中斷，已由檢查點接手繼續；已用的請求與工具次數延續，沒有歸零。</p>` : ""}
      <dl class="kv">
        <dt>標的</dt><dd>${esc(job.ticker)}・${esc(job.mode)}</dd>
        <dt>資料截止</dt><dd>${fmtTime(job.cutoff_at)}</dd>
        <dt>快照</dt><dd class="mono">${esc(job.source_snapshot_id)}</dd>
        <dt>模型</dt><dd>${esc(job.model_id || "未設定（MOCK 不呼叫模型）")}・prompt ${esc(job.prompt_version)}</dd>
        <dt>停止原因</dt><dd>${esc(job.stop_reason || "—")}</dd>
        <dt>job_id</dt><dd class="mono">${esc(job.job_id)}</dd>
        ${job.replay ? `<dt>紀錄來源</dt><dd class="mono">${esc(job.replay.file)}・commit ${esc(job.replay.commit)}・${fmtTime(job.replay.generated_at)}</dd><dt>案例</dt><dd>${job.replay.superseded ? `${badge(job.replay.superseded.label, "b-bad")} ` : ""}${job.replay.record_note ? `${badge(job.replay.record_note.label, "b-warn")} ` : ""}${esc(job.replay.case_id)}・${esc(job.replay.category)}・${esc(job.replay.title)}</dd>` : ""}
      </dl>
      <div class="meters">
        ${meter("模型請求", job.calls_used, 8)}
        ${meter("工具呼叫", job.tool_calls_used, 10)}
        ${meter("補查輪數", job.supplement_rounds, 2)}
        ${meter("主動時間", Math.round(job.active_seconds || 0), 180, "s")}
      </div>
      ${job.mock && job.status === "running" ? `<div class="actions" style="margin-top:12px"><button type="button" class="danger" id="cancelJob">取消這個 job</button></div>` : ""}`;
    const cancel = $("#cancelJob");
    if (cancel) cancel.addEventListener("click", cancelJob);
  }

  function renderJobError(err) {
    const msg = err.status === 403 ? "研究入口未啟用（只開放 MOCK 測試環境）。"
      : err.status === 404 ? "找不到這個 job，可能不是 MOCK job 或已被清除。"
      : err.message;
    $("#jobPanel").innerHTML = `<div class="empty error-box">${esc(msg)}</div>`;
  }

  const TOOL_STATUS = { ok: ["ok", "b-ok"], no_data: ["no_data", "b-warn"], invalid_input: ["invalid_input", "b-bad"] };

  function renderTrace(events) {
    if (!events || !events.length) {
      $("#tracePanel").innerHTML = `<div class="empty">job 尚未開始，還沒有動作紀錄。</div>`;
      return;
    }
    $("#tracePanel").innerHTML = `<ol class="trace">${events.map(e => {
      const d = e.detail || {};
      const ts = d.tool_status ? (TOOL_STATUS[d.tool_status] || [d.tool_status, "b-neutral"]) : null;
      const refs = Array.isArray(d.evidence_refs) && d.evidence_refs.length
        ? `<div class="line2">來源 ID：${d.evidence_refs.map(r => `<button type="button" class="ref" data-evidence="${esc(r)}">${esc(r)}</button>`).join(" ")}</div>`
        : (e.tool_name ? `<div class="line2">來源 ID：無</div>` : "");
      const args = d.args_redacted ? `<div class="line2 mono">參數 ${esc(JSON.stringify(d.args_redacted))}</div>` : "";
      const meta = [d.latency_ms != null ? `耗時 ${esc(d.latency_ms)} ms` : "", d.output_hash ? `輸出 hash ${esc(d.output_hash)}` : ""].filter(Boolean).join("・");
      return `<li class="r-${esc(e.role || "system")}">
        <span class="seq">#${esc(e.event_seq)}</span>
        <div>
          <div class="line1">${badge(ROLE_TEXT[e.role] || e.role || "系統", "b-neutral")}<b>${esc(e.event_type)}</b>${e.tool_name ? badge(e.tool_name, "b-run") : ""}${ts ? badge(ts[0], ts[1]) : ""}${d.mock ? badge("MOCK", "b-fixture") : ""}${e.created_at ? `<span class="hint" style="margin:0">${fmtTime(e.created_at, true)}</span>` : ""}</div>
          ${d.summary ? `<div class="line2">${esc(d.summary)}</div>` : ""}
          ${d.decision_summary ? `<div class="line2">決策摘要：${esc(d.decision_summary)}</div>` : ""}
          ${args}${refs}
          ${meta ? `<div class="line2">${meta}</div>` : ""}
        </div>
      </li>`;
    }).join("")}</ol>`;
  }

  async function cancelJob() {
    if (!currentJobId) return;
    const btn = $("#cancelJob");
    if (btn) btn.disabled = true;
    try {
      await getJson(`/api/ui/mock/jobs/${encodeURIComponent(currentJobId)}/cancel`, { method: "POST" });
      setStatus("已取消 job");
    } catch (err) {
      setStatus(`取消失敗：${err.message}`);
    }
    poll();
  }

  /* ---------------- W05: review rounds, draft versions, approval ---------------- */
  const CHANGE = { added: ["新增", "b-ok"], removed: ["刪除", "b-bad"], changed: ["修改", "b-warn"], unchanged: ["未變", "b-neutral"] };
  const FIELD_TEXT = { kind: "種類", text: "內容", evidence_refs: "來源", limitations: "限制" };
  let reviewState = { view: null, version: null };

  function renderReview(view, opts = {}) {
    const panel = $("#reviewPanel");
    if (!view) { panel.innerHTML = `<div class="empty">選擇 job 或回放後，這裡顯示 Reviewer 每一輪的決定、退件項目與草稿版本。</div>`; return; }
    reviewState.view = view;
    if (!reviewState.version || reviewState.version > view.drafts.length) reviewState.version = view.drafts.length || null;
    const rounds = view.rounds.length ? view.rounds.map(r => {
      const fd = DECISION[r.final_decision] || [r.final_decision || "—", "b-neutral"];
      return `<div class="round">
        <div class="actions"><b>第 ${esc(r.round)} 輪</b>${badge(`最終：${fd[0]}`, fd[1])}
          <span class="hint" style="margin:0">模型 ${esc(r.model_decision || "—")}・規則 ${esc(r.rules_decision || "—")}（較嚴者為準）</span></div>
        ${r.decision_summary ? `<p class="hint">${esc(r.decision_summary)}</p>` : ""}
        ${r.issues.length ? `<table class="issues"><thead><tr><th>主張</th><th>嚴重度</th><th>問題</th><th>要補的證據</th><th>提出者</th></tr></thead><tbody>${r.issues.map(i => {
          const sv = SEVERITY[i.severity] || [i.severity, "b-neutral"];
          return `<tr class="sev-${esc(i.severity)}"><td><button type="button" class="claim-link" data-claim="${esc(i.claim_id)}">${esc(i.claim_id)}</button></td><td>${badge(sv[0], sv[1])}</td><td>${esc(i.reason)}</td><td>${esc(i.required_evidence || "—")}</td><td class="hint">${esc(ISSUE_SOURCE[i.source] || i.source)}</td></tr>`;
        }).join("")}</tbody></table>` : `<p class="hint">本輪沒有問題項目。</p>`}
      </div>`;
    }).join("") : `<div class="empty">${esc(view.empty_reason || "沒有覆核紀錄。")}</div>`;

    const drafts = view.drafts;
    const tabs = drafts.length > 1 ? `<div class="vtabs" role="tablist" aria-label="草稿版本">${drafts.map(d =>
      `<button type="button" role="tab" class="vtab" data-version="${d.version}" aria-selected="${d.version === reviewState.version}">v${d.version}</button>`).join("")}</div>` : "";
    const d = drafts.find(x => x.version === reviewState.version);
    const diffBy = {};
    (d && d.diff || []).forEach(x => { diffBy[x.claim_id] = x; });
    // Round n reviews draft version n, so the issues of round n belong to version n.
    const roundFor = d ? view.rounds.find(r => r.round === d.version) : null;
    const flagged = new Set(roundFor ? roundFor.issues.filter(i => i.severity === "critical").map(i => i.claim_id) : []);
    const draftHtml = d ? `
      <div class="actions"><b>草稿 v${d.version}</b>${badge(d.status === "insufficient" ? "insufficient" : "draft", d.status === "insufficient" ? "b-warn" : "b-neutral")}
        ${d.version > 1 ? `<span class="hint" style="margin:0">與 v${d.version - 1} 比較</span>` : ""}</div>
      <div class="claims">${d.claims.map(c => {
        const k = KIND[c.kind] || [c.kind, "b-neutral"];
        const df = diffBy[c.claim_id];
        const ch = df ? CHANGE[df.change] : null;
        const before = df && df.change === "changed" && df.before && df.before.text ? `<p class="before"><span class="hint">修改前：</span>${esc(df.before.text)}</p>` : "";
        return `<div class="claim" id="draft-${esc(c.claim_id)}">
          <div class="head"><span class="mono">${esc(c.claim_id)}</span>${badge(k[0], k[1])}${ch ? badge(ch[0], ch[1]) : ""}${df && df.fields.length ? `<span class="hint" style="margin:0">改了：${df.fields.map(f => FIELD_TEXT[f] || f).join("、")}</span>` : ""}${flagged.has(c.claim_id) ? badge(`第 ${roundFor.round} 輪退件`, "b-bad") : ""}</div>
          ${before}<p>${esc(c.text)}</p>
          <div class="refs">來源：${(c.evidence_refs || []).length ? c.evidence_refs.map(r => `<span class="mono">${esc(r)}</span>`).join(" ") : "無"}</div>
        </div>`;
      }).join("")}
      ${(d.diff || []).filter(x => x.change === "removed").map(x => `<div class="claim removed"><div class="head"><span class="mono">${esc(x.claim_id)}</span>${badge("刪除", "b-bad")}</div><p>${esc(x.before.text)}</p></div>`).join("")}
      </div>
      ${d.unknowns && d.unknowns.length ? `<p class="hint">未知：${esc(d.unknowns.join("；"))}</p>` : ""}` : `<div class="empty">還沒有草稿。</div>`;

    const canApprove = view.rounds.length && view.rounds[view.rounds.length - 1].final_decision === "pass";
    panel.innerHTML = `
      <div class="actions">${badge(`補查 ${view.supplement_rounds || 0}/2 輪`, "b-neutral")}${badge(`發布狀態：${view.publication_status === "published" ? "已發布" : "未發布（draft）"}`, "b-neutral")}</div>
      <div class="sub">覆核紀錄</div>${rounds}
      <div class="sub">草稿版本（舊版保留，不覆蓋）</div>${tabs}${draftHtml}
      ${view.drafts_complete ? "" : `<p class="footnote">這份紀錄只保存最後一版草稿，較早版本無法比較（已向組長提出 CR-A04：每一版草稿都存進 checkpoint）。</p>`}
      <div class="approve">
        <button type="button" id="approveBtn" ${canApprove ? "" : "disabled"}>核准發布</button>
        <span class="hint" id="approveNote">${canApprove ? "覆核通過不等於發布；發布需要登入的組長：先建立版本、確認 hash，再核准發布。" : "覆核尚未通過，不能核准。"}</span>
      </div>`;
    const btn = $("#approveBtn");
    if (btn) btn.addEventListener("click", approve);
    panel.querySelectorAll(".vtab").forEach(t => t.addEventListener("click", () => { reviewState.version = Number(t.dataset.version); renderReview(reviewState.view); }));
  }

  /* W07: the lead freezes the job into a report version, checks its hash, then approves + publishes. */
  let pendingVersion = null;
  async function approve() {
    const note = $("#approveNote");
    const btn = $("#approveBtn");
    const jobId = currentJobId || currentReplayId || "none";
    note.className = "hint";
    try {
      if (!pendingVersion || pendingVersion.jobId !== jobId) {
        const body = await getJson(`/api/ui/jobs/${encodeURIComponent(jobId)}/report`, { method: "POST" });
        pendingVersion = { jobId, ...body.version, run_label: body.run_label };
        note.innerHTML = `已建立報告版本 <span class="mono">${esc(pendingVersion.report_version_id)}</span>（第 ${esc(pendingVersion.version_no)} 版，${esc(body.run_label)}），
          hash <span class="mono">${esc(pendingVersion.report_hash.slice(0, 16))}…</span>。確認內容後再按一次即核准並發布（未核准前不公開）。`;
        btn.textContent = "確認此 hash 並發布";
        return;
      }
      btn.disabled = true;
      note.textContent = "核准並產生 PDF 中…";
      const body = await getJson(`/api/ui/jobs/${encodeURIComponent(jobId)}/approve`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ report_version_id: pendingVersion.report_version_id, report_hash: pendingVersion.report_hash })
      }, PUBLISH_TIMEOUT_MS);
      pendingVersion = null;
      note.innerHTML = `已發布第 ${esc(body.version.version_no)} 版。${pdfLinks(body.version)}
        <button type="button" class="ghost" data-open-report="${esc(body.version.report_version_id)}">開啟報告</button>`;
      btn.textContent = "已發布";
      loadPublished();
    } catch (err) {
      if (btn) btn.disabled = false;
      note.textContent = err.status === 403 ? `沒有權限：${err.message}` : err.status === 409 ? err.message : `核准失敗：${err.message}`;
      note.className = "hint error";
    }
  }

  /* ---------------- W05: REPLAY of recorded live runs ---------------- */
  let currentReplayId = null;

  async function loadReplayList() {
    const sel = $("#replaySelect");
    try {
      const body = await getJson("/api/ui/replays");
      // One <optgroup> per Agent version and question condition (task vs variant): runs of different
      // versions or conditions are never listed as one set.
      const groups = [];
      body.replays.forEach(r => {
        const key = r.group || r.agent_version || "未標版本";
        let g = groups.find(x => x.key === key);
        if (!g) { g = { key, rows: [] }; groups.push(g); }
        g.rows.push(r);
      });
      const opt = r => {
        const flag = r.superseded || r.record_note;
        return `<option value="${esc(r.replay_id)}">${r.demo_path ? `★${esc(r.demo_path)}・` : ""}${flag ? `【${esc(flag.label)}】` : ""}${esc(r.case_id)}・${esc(r.ticker)}・${esc(r.category)}・${esc(r.stop_reason)}${r.review_rounds ? `・覆核 ${r.review_rounds} 輪` : ""}（${esc((r.generated_at || "").slice(0, 10))}・${esc((r.prompt_versions || {}).researcher || "")}）</option>`;
      };
      sel.innerHTML = `<option value="">選擇一次真實執行紀錄…</option>` + groups.map(g =>
        `<optgroup label="${esc(g.key)}">${g.rows.map(opt).join("")}</optgroup>`).join("");
    } catch (err) {
      sel.innerHTML = `<option value="">紀錄讀取失敗：${esc(err.message)}</option>`;
    }
  }

  async function openReplay(id) {
    clearTimeout(pollTimer);
    currentJobId = null;
    currentReplayId = id;
    reviewState = { view: null, version: null };
    const url = new URL(location.href);
    url.searchParams.set("replay", id);
    url.searchParams.delete("job");
    history.replaceState(null, "", url);
    $("#jobPanel").innerHTML = `<div class="empty">讀取回放中…</div>`;
    try {
      const r = await getJson(`/api/ui/replays/${encodeURIComponent(id)}`);
      if (id !== currentReplayId) return;
      const job = { ...r.job, source_snapshot_id: r.job.source_snapshot_id || `${r.case.case_id}（紀錄未存快照編號）`,
                    replay: { ...r.source, ...r.case } };
      renderJob(job, r.events);
      const pv = r.source.prompt_versions || {};
      const notice = r.case.superseded || r.case.record_note;
      $("#jobPanel").insertAdjacentHTML("afterbegin", `<div class="conn replay">REPLAY：${esc(fmtTime(r.source.generated_at))} 的真實執行紀錄（Gemini ${esc(r.source.model_id)} 自己選每一步），不是現場運算。<b>${esc(r.source.agent_version || "未標版本")}</b>・${esc(pv.researcher || "")}／${esc(pv.reviewer || "")}・${esc(r.source.condition || "")}。${esc(r.limits_of_record)}</div>${notice ? `<div class="conn warn-line"><b>${esc(notice.label)}：</b>${esc(notice.note)}</div>` : ""}`);
      renderTrace(r.events);
      renderReview(r.review_view, { replay: true });
      setStatus(`回放 ${r.case.case_id}`);
    } catch (err) {
      $("#jobPanel").innerHTML = `<div class="empty error-box">${err.status === 404 ? "找不到這筆回放紀錄。" : esc(err.message)}</div>`;
    }
  }

  /* ---------------- W04: report detail ---------------- */
  const KIND = { fact: ["事實", "k-fact"], inference: ["推論", "k-inference"], unknown: ["未知", "k-unknown"] };
  let currentReportId = null;

  function refButtons(list, reportId) {
    if (!list || !list.length) return "";
    return list.map(r => `<button type="button" class="ref${r.exists ? "" : " missing"}" data-evidence="${esc(r.id)}"${reportId ? ` data-report="${esc(reportId)}"` : ""} title="${r.exists ? (String(r.id).startsWith("obs-") ? "開啟工具觀察與它對應的來源" : "開啟精確來源版本") : (String(r.id).startsWith("obs-") ? "這個工具觀察對不到來源" : "快照中沒有這個來源片段")}">${esc(r.id)}</button>`).join(" ");
  }

  async function openReport(rvId) {
    currentReportId = rvId;
    const url = new URL(location.href);
    url.searchParams.set("report", rvId);
    history.replaceState(null, "", url);
    const panel = $("#reportPanel");
    panel.innerHTML = `<div class="empty">讀取報告中…</div>`;
    try {
      const body = await getJson(`/api/ui/reports/${encodeURIComponent(rvId)}`);
      if (rvId !== currentReportId) return;
      renderReport(body.report);
      $("#reportSection").scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (err) {
      panel.innerHTML = `<div class="empty error-box">${err.status === 404 ? "找不到這份已發布報告（未核准版本不公開）。" : esc(err.message)}
        ${transient(err) ? `<div class="actions" style="justify-content:center;margin-top:8px"><button type="button" class="ghost" data-open-report="${esc(rvId)}">重試</button></div>` : ""}</div>`;
    }
  }

  function renderReport(r) {
    const outcome = OUTCOME_TEXT[r.research_outcome];
    const v = r.valuation || {};
    const dq = r.data_quality || {};
    const counts = { fact: 0, inference: 0, unknown: 0 };
    r.claims.forEach(c => { counts[c.kind] = (counts[c.kind] || 0) + 1; });
    const list = items => items && items.length ? `<ul class="plain">${items.map(i => `<li>${esc(i)}</li>`).join("")}</ul>` : `<p class="hint" style="margin:0">無</p>`;
    $("#reportPanel").innerHTML = `
      <div class="actions">
        <b style="font-size:16px">${esc(r.ticker)} ${esc(r.company)}</b>
        ${labelBadge(r)}${badge("已發布", "b-ok")}${r.is_latest === false ? badge(`舊版・第 ${r.version_no} 版`, "b-bad") : ""}${riskBadge(dq)}
        ${outcome ? badge(outcome[0], outcome[1]) : ""}${r.snapshot_stale ? badge("快照過期", "b-warn") : ""}
      </div>
      ${r.is_latest === false ? `<div class="hint warn-line">這是舊版（第 ${esc(r.version_no)} 版），已有第 ${esc(r.latest_version_no)} 版。舊版照規則保留供追溯，閱讀請以新版為準。
        <button type="button" class="ghost" data-open-report="${esc(r.latest_version_id)}">開啟第 ${esc(r.latest_version_no)} 版</button></div>` : ""}
      ${r.synthetic_fixture ? `<div class="hint warn-line fixture-note">${FIXTURE_NOTE}</div>` : ""}
      <p class="hint">${esc(r.question)}</p>
      <dl class="kv">
        <dt>版本</dt><dd class="mono">${esc(r.report_version_id)}${r.version_no ? `（第 ${esc(r.version_no)} 版${r.is_latest ? "，最新" : ""}）` : ""}</dd>
        <dt>資料截止</dt><dd>${fmtTime(r.cutoff_at)}</dd>
        <dt>財報期</dt><dd>${esc(r.financial_period || "NA（無可用財報）")}</dd>
        <dt>來源更新</dt><dd>${fmtTime(r.data_updated_at)}${r.snapshot_stale ? "（快照過期，可能非最新）" : ""}</dd>
        <dt>快照</dt><dd class="mono">${esc(r.source_snapshot_id)}</dd>
        <dt>模型／prompt</dt><dd>${esc(r.model_id || (r.synthetic_fixture ? "無（FIXTURE，非 Agent 產出）" : "無（MOCK 不呼叫模型）"))}・${esc(r.prompt_version)}</dd>
        <dt>PDF</dt><dd>${esc(PDF_TEXT[r.pdf_status] || "未提供")} ${pdfLinks(r)}</dd>
        ${r.report_hash ? `<dt>報告 hash</dt><dd class="mono">${esc(r.report_hash.slice(0, 16))}…</dd>` : ""}
      </dl>
      ${r.run_label === "MOCK" ? `<p class="hint warn-line">MOCK 測試報告：模型決策為預錄腳本，工具結果為真實快照輸出；不是研究結論。</p>` : ""}
      ${r.pdf_url ? `<details class="pdf-preview"><summary class="hint" style="cursor:pointer">在頁面內預覽 PDF（手機請用「預覽 PDF」或「下載 PDF」）</summary>
        <iframe title="PDF 預覽" data-src="${esc(r.pdf_url)}" loading="lazy"></iframe></details>` : ""}
      <div class="status-pair">
        <div><div class="sub" style="margin-top:0">估值狀態</div>${badge(v.label || "無法判定", VAL_CLS[v.status] || "b-neutral")}
          <p class="hint">${v.gap !== null && v.gap !== undefined ? `DCF 每股 ${esc(v.dcf_per_share)} 元，與同日收盤價差距 ${pct(v.gap)}。` : (v.reason ? `${esc(v.reason)}。` : "")}${r.tables && r.tables.price && r.tables.price.value != null ? `基準收盤價：${esc(r.tables.price.trade_date)} 收盤 ${num(r.tables.price.value)} 元（未還原）。` : ""}</p>
          <p class="footnote">±15% 是本專題的顯示門檻，不是經驗證的投資規則；DCF 取決於 WACC、g 與 FCF 假設。</p></div>
        <div><div class="sub" style="margin-top:0">資料品質</div>${riskBadge(dq)}
          <p class="hint">${esc((dq.reasons || []).join("；"))}</p>
          <p class="footnote">${RISK_NOTE}</p></div>
      </div>
      <div class="sub">主張（事實 ${counts.fact}・推論 ${counts.inference}・未知 ${counts.unknown}）</div>
      <div class="claims">${r.claims.map(c => {
        const k = KIND[c.kind] || [c.kind, "b-neutral"];
        return `<div class="claim">
          <div class="head"><span class="mono">${esc(c.claim_id)}</span>${badge(k[0], k[1])}${c.unsourced ? badge("無來源", "b-bad") : ""}${c.limitations && c.limitations.length ? badge("有限制", "b-warn") : ""}</div>
          <p>${esc(c.text)}</p>
          <div class="refs">來源：${c.evidence.length ? refButtons(c.evidence, r.report_version_id) : "無"}</div>
          ${c.limitations && c.limitations.length ? `<div class="refs">限制：${c.limitations.map(esc).join("；")}</div>` : ""}
        </div>`;
      }).join("")}</div>
      ${r.sections ? sectionsHtml(r.sections, list) : `<div class="sub">反向證據</div>${list(r.counter_evidence)}
      <div class="sub">下一個確認訊號</div>${list(r.next_signals)}`}
      ${r.tables ? reportTables(r) : ""}
      ${r.tables && r.tables.sources ? sourcesHtml(r.tables.sources, r.report_version_id) : ""}
      <div class="sub">方法與資料限制</div>${list(r.limitations)}
      ${r.history && r.history.length ? `<div class="sub">歷史版本（只列已發布）</div><ul class="plain">${r.history.map(h =>
        `<li><b>第 ${esc(h.version_no)} 版</b>・${fmtTime(h.published_at)}・<span class="mono">${esc(h.report_hash.slice(0, 12))}…</span>
          ${h.report_version_id === r.latest_version_id ? badge("最新", "b-ok") : badge("舊版", "b-neutral")}${h.report_version_id === r.report_version_id ? badge("正在看", "b-run") : `<button type="button" class="ghost" data-open-report="${esc(h.report_version_id)}">開啟</button>`}
          <a class="btn-link" href="${esc(h.download_url)}" download>下載</a></li>`).join("")}</ul>` : ""}
      ${r.disclaimer ? `<p class="footnote"><b>${esc(r.disclaimer)}</b></p>` : ""}
      <p class="footnote">「無來源」的主張不能當作事實；刪除線的來源 ID 表示快照中找不到該片段。${r.tables ? "網頁與 PDF 由同一份核准 JSON 產生。" : ""}</p>`;
    const det = $("#reportPanel .pdf-preview");
    if (det) det.addEventListener("toggle", () => { const f = det.querySelector("iframe"); if (det.open && !f.src) f.src = f.dataset.src; });
  }

  const EPS_SRC = { mops_direct: "MOPS", finmind_quarterly: "FinMind", unverified: "未驗證" };
  function reportTables(r) {
    const t = r.tables;
    const q = t.quarters && t.quarters.length ? `<div class="sens-wrap"><table class="cmp-table sens-table data-table"><thead><tr><th>財報期</th><th>營收</th><th>營業利益</th><th>淨利</th><th>EPS（來源）</th><th>FCF</th><th>可得時間</th></tr></thead>
      <tbody>${t.quarters.map(x => `<tr><th>${esc(x.period)}</th><td>${num(x.revenue)}</td><td>${num(x.operating_income)}</td><td>${num(x.net_income)}</td><td>${num(x.eps)}（${esc(EPS_SRC[x.eps_source] || x.eps_source || "—")}）</td><td>${num(x.free_cash_flow)}</td><td>${fmtTime(x.available_at)}</td></tr>`).join("")}</tbody></table></div>
      <p class="footnote">單位：億元；EPS 元。TTM（${esc((t.ttm && t.ttm.periods || []).join("、"))}）：EPS ${num(t.ttm && t.ttm.eps_ttm)} 元；FCF ${num(t.ttm && t.ttm.fcf_ttm)} 億元。單季數字不是年度數字。</p>`
      : `<p class="hint">NA：${esc(t.quarters_na_reason || "無季度資料")}</p>`;
    const a = t.dcf_assumptions || {};
    const d = t.dcf_detail;
    const sens = t.sensitivity ? (() => {
      const ws = numKeys(t.sensitivity), gs = numKeys(t.sensitivity[ws[0]]);
      return `<div class="sens-wrap"><table class="cmp-table sens-table"><thead><tr><th>WACC＼g</th>${gs.map(g => `<th>${esc(g)}</th>`).join("")}</tr></thead>
        <tbody>${ws.map(w => `<tr><th>${esc(w)}</th>${gs.map(g => `<td>${num(t.sensitivity[w][g])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
    })() : "";
    const peer = t.peer_comparison ? `<div class="sens-wrap"><table class="cmp-table sens-table data-table"><thead><tr><th>公司</th><th>財報期／收盤</th><th>P/E</th><th>P/B</th><th>單季營收 YoY</th><th>FCF TTM</th><th>DCF 差距</th><th>估值狀態</th></tr></thead>
      <tbody>${t.peer_comparison.rows.map(x => { const m = x.metrics; const role = ROLE[x.role] || [x.role, "b-neutral"]; return `<tr class="${x.role === "industry_reference" ? "ref-row" : ""}"><th>${esc(x.ticker)} ${esc(x.name)}<br>${badge(role[0], role[1])}</th><td>${esc(x.financial_period)}<br>${num(x.price && x.price.value)}</td><td>${num(m.pe_ttm.value)}</td><td>${num(m.pb.value)}</td><td>${m.revenue_yoy_quarter.value === null ? "NA" : pct(m.revenue_yoy_quarter.value)}</td><td>${num(m.fcf_ttm.value, 1)}</td><td>${m.dcf_gap.value === null ? "NA" : pct(m.dcf_gap.value)}</td><td>${esc(x.valuation.label)}</td></tr>`; }).join("")}</tbody></table></div>`
      : `<p class="hint">同業比較不適用：${esc(t.peer_na_reason || "—")}</p>`;
    const peerNote = t.peer_comparison ? `<p class="footnote">同業數字來自同業快照 <span class="mono">${esc(t.peer_comparison.peer_snapshot_version || "NA")}</span>（${esc(t.peer_comparison.peer_snapshot_file || "NA")}），與本報告主快照 <span class="mono">${esc(r.source_snapshot_id)}</span> 是兩份不同的檔案。${(t.peer_comparison.peer_stats || {}).period_note ? `<b>${esc(t.peer_comparison.peer_stats.period_note)}</b>，各列財報期見上表。` : ""}</p>` : "";
    return `${t.scope_note ? `<p class="hint warn-line">${esc(t.scope_note)}</p>` : ""}
      <div class="sub">季度資料</div>${q}
      <div class="sub">DCF 假設與敏感度</div>
      <p class="hint">WACC ${a.wacc != null ? pct(a.wacc) : "NA"}、g ${a.terminal_growth != null ? pct(a.terminal_growth) : "NA"}、${esc(a.fcf_basis || "")}。${d ? `5 年 FCF 現值 ${num(d.pv_fcf_total)}；終端價值現值 ${num(d.pv_terminal)}；企業價值 ${num(d.enterprise_value)}；淨負債 ${num(d.net_debt)}；股東權益 ${num(d.equity_value)}（億元）。` : ""}</p>${sens}
      <div class="sub">同業比較</div>${peer}${peerNote}`;
  }

  /* ---------------- W04: peer comparison ---------------- */
  const METRICS = [
    ["pe_ttm", "P/E (TTM)", v => v.toFixed(2) + " 倍"],
    ["pb", "P/B", v => v.toFixed(2) + " 倍"],
    ["revenue_yoy_quarter", "單季營收 YoY", v => (v * 100).toFixed(1) + "%"],
    ["fcf_ttm", "FCF (TTM)", v => v.toLocaleString("zh-TW", { maximumFractionDigits: 1 }) + " 億元"],
    ["dcf_gap", "DCF 差距", v => (v * 100).toFixed(1) + "%"]
  ];
  function statLine(name, st, fmt, snap) {
    return `<b>${name}：</b>${st.value !== null ? `${esc(fmt(st.value))}（n=${esc(st.n)}）` : `NA・${esc(st.na_reason)}`}${snap != null ? `・B 快照 ${esc(fmt(snap))}` : ""}`;
  }
  const ROLE = { subject: ["主體", "b-run"], peer: ["同業", "b-neutral"], industry_reference: ["產業參照・不入平均", "b-warn"] };

  function cell(m, fmt) {
    if (m.value !== null && m.value !== undefined) {
      const mismatch = m.consistent === false ? `<div class="cell-na">與 B 快照 ${esc(m.snapshot_value)} 不一致</div>` : "";
      return `<span class="cell-val">${esc(fmt(m.value))}</span>${mismatch}`;
    }
    const snap = m.snapshot_value !== null && m.snapshot_value !== undefined
      ? `<div class="cell-snap">B 快照值 ${esc(fmt(Number(m.snapshot_value)))}・工具未能重現</div>` : "";
    return `<span class="cell-val">NA</span><div class="cell-na">${esc(m.na_reason)}</div>${snap}`;
  }

  function sensitivity(d) {
    const s = d.rows.find(r => r.role === "subject");
    const m = s && s.valuation && s.valuation.sensitivity;
    if (!m) return "";
    const ws = numKeys(m), gs = numKeys(m[ws[0]]);
    return `<details class="sens"><summary class="hint" style="cursor:pointer">2454 DCF 敏感度（每股元；WACC × g）</summary>
      <div class="sens-wrap"><table class="cmp-table sens-table"><thead><tr><th>WACC＼g</th>${gs.map(g => `<th>${esc(g)}</th>`).join("")}</tr></thead>
      <tbody>${ws.map(w => `<tr><th>${esc(w)}</th>${gs.map(g => `<td>${m[w][g] === null ? "NA" : esc(m[w][g])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
      <p class="footnote">同日收盤價 ${esc(s.price && s.price.value)} 元。基準情境 FCF 不成長，所以模型值偏保守；這張表用來看假設變動的影響，不是目標價。</p></details>`;
  }

  async function loadComparison(attempt = 0) {
    const panel = $("#comparisonPanel");
    try {
      const d = await getJson("/api/ui/comparison/2454");
      const ps = d.peer_stats;
      panel.innerHTML = `
        <div class="cmp-head">
          ${d.synthetic_fixture ? badge("FIXTURE／待 B、D 確認", "b-fixture") : badge("B 真實快照・待 D 覆核", "b-run")}
          <span>報價基準日 ${esc(d.price_as_of)}</span>・<span>資料截止 ${fmtTime(d.cutoff_at)}</span>・<span class="mono">${esc(d.method_version)}</span>
          ${d.periods_consistent ? "" : badge("財報期不一致", "b-warn")}
        </div>
        <table class="cmp-table">
          <thead><tr><th>公司（角色）</th><th>財報期／收盤</th>${METRICS.map(m => `<th>${m[1]}</th>`).join("")}<th>估值狀態／資料品質</th><th>來源</th></tr></thead>
          <tbody>${d.rows.map(r => {
            const role = ROLE[r.role] || [r.role, "b-neutral"];
            return `<tr class="${r.role === "industry_reference" ? "ref-row" : ""}">
              <td class="name-cell"><b>${esc(r.ticker)} ${esc(r.name)}</b><br>${badge(role[0], role[1])}</td>
              <td><span class="lbl-m">財報期／收盤</span><span>${esc(r.financial_period || "NA")}（${esc(r.quarters_available)} 季可得）<br>${r.price ? `${esc(r.price.value)} 元・${esc(r.price.trade_date)}` : `<span class="cell-na">無同日收盤價</span>`}</span></td>
              ${METRICS.map(m => `<td><span class="lbl-m">${m[1]}</span><span>${cell(r.metrics[m[0]], m[2])}</span></td>`).join("")}
              <td><span class="lbl-m">估值／資料</span><span>${badge(r.valuation.label, VAL_CLS[r.valuation.status] || "b-neutral")}<br>${riskBadge(r.data_quality)}</span></td>
              <td><span class="lbl-m">來源</span><span>${refButtons(r.evidence) || "無"}</span></td>
            </tr>`;
          }).join("")}</tbody>
        </table>
        <p class="hint">同業平均　${statLine("P/E", ps.pe_ttm, v => v.toFixed(2) + " 倍", ps.snapshot_values.pe_ttm)}　${statLine("P/B", ps.pb, v => v.toFixed(2) + " 倍", ps.snapshot_values.pb)}　${statLine("單季營收 YoY", ps.revenue_yoy_quarter, pct, ps.snapshot_values.revenue_yoy_quarter)}<br>${esc(ps.basis)}；排除：${esc(ps.excluded.join("、"))}${ps.period_note ? `；<b>${esc(ps.period_note)}</b>，各列財報期見上表` : ""}</p>
        ${sensitivity(d)}
        <p class="footnote">${esc(d.data_status)}。DCF 假設：WACC ${pct(d.dcf_assumptions.wacc)}、g ${pct(d.dcf_assumptions.terminal_growth)}、${esc(d.dcf_assumptions.fcf_basis)}（${esc(d.dcf_assumptions.source)}）。${esc(d.valuation_footnote)}</p>
        ${d.checks.length ? `<details><summary class="hint" style="cursor:pointer">待 B、D 處理的 ${d.checks.length} 項資料問題</summary><ul class="checks">${d.checks.map(c => `<li>${esc(c.ticker)}・${esc(c.metric)}：${esc(c.issue)}</li>`).join("")}</ul></details>` : ""}
        <p class="footnote">主值只顯示工具可由快照重現的數字；缺值一律 NA＋原因，不以 0 補。P/E、P/B 不使用營收或獲利比代替。</p>`;
    } catch (err) {
      const wait = transient(err) && attempt < 4 ? retryLater(loadComparison, attempt) : null;
      panel.innerHTML = `<div class="empty error-box">比較資料讀取失敗：${esc(err.message)}${wait ? `；${Math.round(wait / 1000)} 秒後自動重試` : ""}
        <div class="actions" style="justify-content:center;margin-top:8px"><button type="button" class="ghost" data-retry="comparison">立即重試</button></div></div>`;
    }
  }

  /* ---------------- W04: source drawer ---------------- */
  let lastFocus = null;
  // Draft sections in the PDF's order and titles (report_pdf.SECTION_TITLES): the same report_version_id reads
  // the same on the page and in the PDF (W10-A). Empty sections are left out, as in the PDF, except the two the
  // page always showed (counter-evidence, next signal), which say 無.
  const SECTION_TITLES = [["總經觀察", "macro_observations"], ["基本面觀察", "fundamental_observations"],
    ["估值情境", "valuation_scenarios"], ["反向證據與矛盾", "conflicts"], ["負面因素", "negative_channels"],
    ["正面因素", "positive_channels"], ["未知事項", "unknowns"], ["下一個確認訊號", "next_signals"]];
  function sectionsHtml(sections, list) {
    const text = x => typeof x === "string" ? x : JSON.stringify(x);
    return SECTION_TITLES.map(([title, key]) => {
      const items = (sections[key] || []).map(text);
      if (!items.length && key !== "conflicts" && key !== "next_signals") return "";
      return `<div class="sub">${title}</div>${list(items)}`;
    }).join("");
  }
  // Every source the approved JSON lists (claims' references plus fragments the data checks used), as in the PDF.
  function sourcesHtml(sources, reportId) {
    if (!sources.length) return "";
    return `<div class="sub">來源清單（${sources.length}）</div><ul class="plain source-list">${sources.map(s =>
      `<li>${refButtons([{ id: s.id, exists: !!s.resolved }], reportId)}
        ${s.resolved ? badge(s.kind === "observation" ? "已對應到來源" : "已解析", "b-ok") : badge("未解析", "b-bad")}
        ${s.resolved ? "" : `<span class="hint">${esc(s.reason || "快照中找不到該片段")}</span>`}</li>`).join("")}</ul>`;
  }

  // A cited tool observation (obs-*), traced through the job's own tool record (B, 11/15).
  const TOOL_TEXT = { read_evidence: "讀取來源片段", search_evidence: "搜尋來源", get_financial_snapshot: "財報快照",
    get_price_window: "股價視窗", get_macro_snapshot: "總經資料", calculate_metrics: "計算指標" };
  function targetHtml(t, reportId) {
    const cut = t.cutoff_ok === undefined ? "" : badge(t.cutoff_ok ? "cutoff 前可得" : "cutoff 後才可得", t.cutoff_ok ? "b-ok" : "b-bad");
    if (t.kind === "evidence") {
      const ok = t.exists && t.hash_match !== false;
      return `<li><button type="button" class="ref${ok ? "" : " missing"}" data-evidence="${esc(t.id)}"${reportId ? ` data-report="${esc(reportId)}"` : ""}>${esc(t.id)}</button>
        ${badge(t.seen, t.seen === "只看到摘要" ? "b-warn" : "b-neutral")}${!t.exists ? badge("不在快照中", "b-bad") : t.hash_match ? badge("hash 吻合", "b-ok") : badge("hash 不符", "b-bad")}${cut}</li>`;
    }
    if (t.kind === "financial_snapshot")
      return `<li>財報快照 <span class="mono">${esc(t.source_id)}</span>：${esc(t.latest_period)}（${esc((t.periods || []).join("、"))}）${cut}<br><span class="mono small">sha256 ${esc(String(t.content_hash || "").slice(0, 16))}…</span></li>`;
    if (t.kind === "price")
      return `<li>股價 <span class="mono">${esc(t.source_id)}</span>：${esc((t.trade_dates || []).join("、"))}${cut}</li>`;
    if (t.kind === "macro")
      return `<li>總經：${(t.rows || []).map(r => `${esc(r.series_id)} ${esc(r.observation_date)}`).join("、")}</li>`;
    return `<li>${esc(JSON.stringify(t))}</li>`;
  }
  // calculate_metrics: each input, where it was found (obs, field, row date) — B, 11/16
  function inputsHtml(inputs) {
    if (!inputs || !inputs.length) return "";
    const rows = inputs.map(i => {
      const m = i.match;
      const where = m ? `<span class="mono">${esc(m.obs_id)}</span> ${esc(TOOL_TEXT[m.tool] || m.tool || "")}<br><span class="mono small">${esc(m.field)}</span>${m.in_text ? "（文字中的數字）" : ""}` : badge("找不到", "b-bad");
      const DATE_TEXT = { trade_date: "交易日", observation_date: "資料日", period: "季別", latest_period: "季別",
        date: "日期", available_at: "可得時間" };
      const notes = [m && m.date ? `${DATE_TEXT[m.date_key] || "日期"} ${esc(m.date_key === "available_at" ? fmtTime(m.date) : String(m.date).slice(0, 10))}` : "",
        i.other_matches ? `另有 ${i.other_matches} 處相同數值` : "",
        i.weak ? "小整數或年份，可能湊巧相同" : ""].filter(Boolean).join("；");
      return `<tr><td class="mono">${esc(i.name)}</td><td class="num">${esc(Number(i.value).toLocaleString("zh-TW", { maximumFractionDigits: 6 }))}</td><td>${where}</td><td>${notes || "—"}</td></tr>`;
    }).join("");
    return `<p><b>計算輸入對到哪裡</b></p><div class="sens-wrap"><table class="obs-inputs"><thead><tr><th>輸入</th><th>數值</th><th>對到</th><th>備註</th></tr></thead><tbody>${rows}</tbody></table></div>`;
  }
  function observationHtml(e, reportId) {
    const targets = e.targets || [];
    return `
      <div class="actions">${badge("工具觀察", "b-run")}${e.resolved ? badge("已對應到來源", "b-ok") : badge("對不到來源", "b-bad")}</div>
      <dl class="kv">
        <dt>觀察編號</dt><dd class="mono">${esc(e.evidence_version_id)}</dd>
        <dt>工具</dt><dd>${esc(TOOL_TEXT[e.tool] || e.tool || "—")} <span class="mono">${esc(e.tool || "")}</span>（${esc(e.tool_status || "—")}）</dd>
        ${e.via && e.via.length ? `<dt>計算輸入來自</dt><dd class="mono">${e.via.map(esc).join("、")}</dd>` : ""}
        ${e.output_hash ? `<dt>結果 hash</dt><dd class="mono">${esc(e.output_hash)}</dd>` : ""}
      </dl>
      ${inputsHtml(e.inputs)}
      ${targets.length ? `<p><b>${esc(e.evidence_version_id)} → 實際查到的來源</b></p><ul class="obs-targets">${targets.map(t => targetHtml(t, reportId)).join("")}</ul>` : ""}
      ${e.note || e.reason ? `<div class="conn warn-line">${esc(e.note || e.reason)}</div>` : ""}
      <p class="footnote">對應依這個 job 自己的工具紀錄（工具、參數、回傳結果），不重跑工具、不採用模型自己的說法；對到的片段再用「在快照中、hash 相符」的規則檢查。「只看到摘要」表示模型只看過搜尋結果的摘要，沒有讀全文。</p>`;
  }

  function closeDrawer() {
    $("#drawer").hidden = true; $("#drawerBackdrop").hidden = true;
    if (lastFocus) lastFocus.focus();
  }
  async function openEvidence(id, reportId, trigger) {
    lastFocus = trigger || null;
    $("#drawer").hidden = false; $("#drawerBackdrop").hidden = false;
    $("#drawerTitle").textContent = "來源";
    $("#drawerBody").innerHTML = `<div class="empty">讀取 ${esc(id)}…</div>`;
    $("#drawerClose").focus();
    try {
      const q = reportId ? `?report=${encodeURIComponent(reportId)}` : "";
      const { evidence: e } = await getJson(`/api/ui/evidence/${encodeURIComponent(id)}${q}`);
      if (e.kind === "observation") { $("#drawerBody").innerHTML = observationHtml(e, reportId); return; }
      const isSnap = e.kind === "financial_snapshot";
      $("#drawerBody").innerHTML = `
        <div class="actions">${e.synthetic_fixture ? badge("FIXTURE", "b-fixture") : ""}${isSnap ? badge("財報快照・工具結果", "b-run") : e.hash_match ? badge("hash 吻合", "b-ok") : badge("hash 不符・待 B 核對", "b-bad")}${e.cutoff_check ? badge(e.cutoff_check, e.cutoff_check.startsWith("cutoff 前") ? "b-ok" : "b-bad") : ""}</div>
        <dl class="kv">
          <dt>來源版本</dt><dd class="mono">${esc(e.evidence_version_id)}</dd>
          <dt>可得時間</dt><dd>${fmtTime(e.available_at)}</dd>
          <dt>原始來源</dt><dd>${isSnap ? `財報檔 <span class="mono">${esc(e.source_id)}</span>` : `<a href="${esc(e.source_url)}" target="_blank" rel="noopener noreferrer">${esc(e.source_url)}</a>`}</dd>
        </dl>
        <div class="quote">${esc(e.paragraph)}</div>
        <dl class="kv">
          <dt>記錄 hash</dt><dd class="mono">${esc(e.content_hash)}</dd>
          ${isSnap ? "" : `<dt>重算 hash</dt><dd class="mono">${esc(e.computed_hash)}</dd>`}
          <dt>算法</dt><dd>${esc(e.hash_algorithm)}</dd>
        </dl>
        <p class="footnote">${isSnap ? "這是財報快照工具（get_financial_snapshot）在資料截止時的結果，凍結在核准報告裡；TTM 等數字由工具計算，不在公告原文中。"
          : "片段取自不可變快照（read_evidence），不是即時網頁。原始網址可能已移動或失效，內容一律以這裡保存的段落與 hash 為準；MOPS 連結多為查詢頁，不是單一公告的固定網址。"}</p>`;
    } catch (err) {
      const msg = err.body && err.body.error === "no_data" ? "快照中沒有這個來源片段 → 「無來源」。引用它的主張不能當作事實。"
        : err.body && err.body.error === "not_referenced" ? "這個 ID 不是已發布報告或比較面板引用的來源（例如搜尋結果的 source_id），所以不開放。"
        : err.message;
      $("#drawerBody").innerHTML = `<p class="mono">${esc(id)}</p><div class="empty error-box">${esc(msg)}</div>`;
    }
  }

  /* ---------------- wiring ---------------- */
  $("#entryForm").addEventListener("submit", submitJob);
  document.querySelectorAll('input[name="ticker"]').forEach(el => el.addEventListener("change", renderFavorites));
  $("#favToggle").addEventListener("click", () => {
    const code = currentTicker();
    Favorites.read().includes(code) ? Favorites.remove(code) : Favorites.add(code);
    renderFavorites();
  });
  $("#favAdd").addEventListener("change", e => { if (e.target.value) Favorites.add(e.target.value); e.target.value = ""; renderFavorites(); });
  $("#favList").addEventListener("click", e => { const c = e.target.dataset.unfav; if (c) { Favorites.remove(c); renderFavorites(); } });
  $("#onlyFav").addEventListener("change", renderReports);
  $("#sortOrder").addEventListener("change", renderReports);

  document.addEventListener("click", e => {
    const retry = e.target.closest("[data-retry]");
    if (retry) { if (retry.dataset.retry === "published") loadPublished(); else loadComparison(); return; }
  });
  document.addEventListener("click", e => {
    const ref = e.target.closest("[data-evidence]");
    if (ref) { openEvidence(ref.dataset.evidence, ref.dataset.report || currentReportId, ref); return; }
    const rep = e.target.closest("[data-open-report]");
    if (rep) openReport(rep.dataset.openReport);
  });
  $("#drawerClose").addEventListener("click", closeDrawer);
  $("#drawerBackdrop").addEventListener("click", closeDrawer);
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !$("#drawer").hidden) closeDrawer(); });

  $("#replayOpen").addEventListener("click", () => { const id = $("#replaySelect").value; if (id) openReplay(id); });
  document.addEventListener("click", e => {
    const link = e.target.closest("[data-claim]");
    if (!link) return;
    const el = document.getElementById(`draft-${link.dataset.claim}`);
    if (el) { el.scrollIntoView({ behavior: "smooth", block: "center" }); el.classList.add("flash"); setTimeout(() => el.classList.remove("flash"), 1600); }
  });

  renderFavorites();
  renderReview(null);
  loadPublished();
  loadComparison();
  loadReplayList();
  const replayParam = new URL(location.href).searchParams.get("replay");
  if (replayParam) openReplay(replayParam);
  const reportParam = new URL(location.href).searchParams.get("report");
  if (reportParam) openReport(reportParam);
  const jobParam = new URL(location.href).searchParams.get("job");
  if (jobParam) openJob(jobParam);
})();
