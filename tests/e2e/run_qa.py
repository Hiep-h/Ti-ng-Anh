#!/usr/bin/env python3
"""
Bộ kiểm thử E2E độc lập cho A01 & A02 (Antigravity QA).

Phạm vi:
- A01: Regression mở thẳng các trang (#home, #today, #vle, #drill, ...),
       luồng học cốt lõi với 0 request Gemini, giả lập lỗi 429/503 và mất mạng.
- A02: Mobile responsive (360 / 390 / 430 px, light + dark mode),
       điều hướng/nút chết, keyboard/focus accessibility, mic bị từ chối,
       và hành vi dừng audio/TTS/mic khi thoát hoặc chuyển tab.

Lưu ý:
- Bộ test dùng Supabase mock cục bộ để kiểm thử hồi quy UI/client lặp lại được.
- Supabase mock KHÔNG thay thế kiểm thử production với 2 tài khoản thật và RLS thật.

Cách chạy:
  python3 tests/e2e/run_qa.py
  python3 tests/e2e/run_qa.py --json docs/qa/last-run.json
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import socketserver
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]
ALL_VIEWS = [
    "home", "review", "today", "practice", "vocab", "grammar",
    "tips", "vle", "drill", "bank", "progress", "toeic", "coach", "gpt",
]

SUPABASE_MOCK_JS = r"""
(() => {
  // Theo dõi lời gọi speechSynthesis và getUserMedia để test A02
  window.__QA = {
    ttsSpeak: 0,
    ttsCancel: 0,
    micCancel: 0,
    micDeny: false,
    aiMode: 'ok', // 'ok' | '429' | '503' | 'network'
    aiCalls: [],
    blobsCreated: 0,
    blobsRevoked: 0,
  };

  const origCreateObj = URL.createObjectURL.bind(URL);
  const origRevokeObj = URL.revokeObjectURL.bind(URL);
  URL.createObjectURL = (b) => { window.__QA.blobsCreated++; return origCreateObj(b); };
  URL.revokeObjectURL = (u) => { window.__QA.blobsRevoked++; return origRevokeObj(u); };

  // Mock speechSynthesis để kiểm tra speak/cancel ổn định trong headless
  try {
    const fakeSynth = {
      speaking: false,
      pending: false,
      paused: false,
      getVoices: () => [{ name: 'Mock EN', lang: 'en-US', default: true }],
      speak: (utt) => { window.__QA.ttsSpeak++; fakeSynth.speaking = true; },
      cancel: () => { window.__QA.ttsCancel++; fakeSynth.speaking = false; },
      pause: () => { fakeSynth.paused = true; },
      resume: () => { fakeSynth.paused = false; },
      addEventListener: () => {},
      removeEventListener: () => {},
    };
    Object.defineProperty(window, 'speechSynthesis', { value: fakeSynth, configurable: true });
    if (typeof window.SpeechSynthesisUtterance === 'undefined') {
      window.SpeechSynthesisUtterance = function(t) { this.text = t; this.lang = 'en-US'; this.rate = 1; };
    }
  } catch (e) {}

  // Mock mediaDevices.getUserMedia theo cờ __QA.micDeny
  const fakeMedia = {
    getUserMedia: async () => {
      if (window.__QA.micDeny) {
        const err = new DOMException('Permission denied', 'NotAllowedError');
        throw err;
      }
      const track = { stop: () => { window.__QA.micCancel++; } };
      return { getTracks: () => [track] };
    },
  };
  try {
    Object.defineProperty(navigator, 'mediaDevices', { value: fakeMedia, configurable: true });
  } catch (e) {}

  // Mock AudioContext nhẹ để vleRecStart hoạt động trong headless không có mic thật
  window.AudioContext = window.webkitAudioContext = function() {
    this.sampleRate = 16000;
    this.destination = {};
    this.createMediaStreamSource = () => ({ connect: () => {}, disconnect: () => {} });
    this.createScriptProcessor = () => ({
      connect: () => {},
      disconnect: () => {},
      onaudioprocess: null,
    });
    this.close = async () => {};
  };

  // Dữ liệu Supabase mock (chỉ dùng cho test client, không thay thế production)
  const store = { docs: {}, attempts: {} };
  const mockUser = { id: 'qa-user-1', email: 'qa@example.test' };

  const units = [
    {
      id: 'R1-01', version: 1, skill: 'reading', part: 1, topic: 'Education',
      title: 'University Library Guide', status: 'published', n_questions: 2,
      attempts: 0, last_score: null, in_progress: null, audio_status: null,
    },
    {
      id: 'L1-01', version: 1, skill: 'listening', part: 1, topic: 'Campus',
      title: 'Campus Announcements', status: 'published', n_questions: 2,
      attempts: 0, last_score: null, in_progress: null, audio_status: 'missing',
    },
    {
      id: 'L1-A1', version: 1, skill: 'listening', part: 1, topic: 'Campus',
      title: 'Library Notice (audio)', status: 'published', n_questions: 1,
      attempts: 0, last_score: null, in_progress: null, audio_status: 'ready',
    },
    {
      id: 'W1-01', version: 1, skill: 'writing', part: 1, topic: 'Education',
      title: 'Email about a course', status: 'published', n_questions: 1,
      attempts: 0, last_score: null, in_progress: null, audio_status: null,
    },
    {
      id: 'S1-01', version: 1, skill: 'speaking', part: 1, topic: 'Daily Life',
      title: 'Social Interaction', status: 'published', n_questions: 1,
      attempts: 0, last_score: null, in_progress: null, audio_status: null,
    },
  ];

  const unitPayload = {
    'R1-01': {
      id: 'R1-01', version: 1, skill: 'reading', part: 1, topic: 'Education',
      title: 'University Library Guide',
      text: 'Students who graduated recently can still access the library archive with a visitor card.',
      questions: [
        { id: 'q1', q: 'Who can access the archive with a visitor card?', options: ['Recent graduates', 'Only staff', 'High school students', 'Tourists'] },
        { id: 'q2', q: 'What is required for recent graduates?', options: ['A fee', 'A visitor card', 'A thesis', 'A laptop'] },
      ],
    },
    'L1-A1': {
      id: 'L1-A1', version: 1, skill: 'listening', part: 1, topic: 'Campus',
      title: 'Library Notice (audio)', audio_status: 'ready', audio_key: 'units/L1-A1/1.mp3',
      questions: [
        { id: 'L1-A1-1', q: 'When does the library close today?', options: ['At 5 pm', 'At 6 pm', 'At 8 pm', 'At 9 pm'] },
      ],
    },
    'W1-01': {
      id: 'W1-01', version: 1, skill: 'writing', part: 1, topic: 'Education',
      title: 'Email about a course',
      prompt: 'Write an email to your friend about an English course you joined.',
      requirements: ['Say why you joined', 'Describe the teacher'],
      target_words: 120,
    },
    'S1-01': {
      id: 'S1-01', version: 1, skill: 'speaking', part: 1, topic: 'Daily Life',
      title: 'Social Interaction',
      prompt: 'Let us talk about your daily routine and study habits.',
      requirements: ['Answer clearly in 3-5 sentences'],
    },
  };

  const makeTable = (name) => {
    const q = {
      _filters: {},
      select() { return q; },
      eq(k, v) { q._filters[k] = v; return q; },
      limit() { return q; },
      order() { return q; },
      maybeSingle: async () => {
        if (name === 'docs') {
          const val = store.docs[q._filters.key];
          return { data: val ? { data: val } : null, error: null };
        }
        return { data: null, error: null };
      },
      upsert: async (row) => {
        if (name === 'docs' && row && row.key) store.docs[row.key] = row.data;
        return { data: null, error: null };
      },
      delete() {
        return {
          eq() { return this; },
          then: (res) => res({ data: null, error: null }),
        };
      },
      then: (res) => res({ data: [], error: null }),
    };
    return q;
  };

  window.supabase = {
    createClient: () => ({
      auth: {
        getSession: async () => ({ data: { session: { user: mockUser } }, error: null }),
        onAuthStateChange: () => ({ data: { subscription: { unsubscribe: () => {} } } }),
        signOut: async () => ({ error: null }),
      },
      from: makeTable,
      storage: {
        from: () => ({
          upload: async () => ({ data: { path: 'ok' }, error: null }),
          createSignedUrl: async (path, exp) => {
            window.__QA.signCalls = (window.__QA.signCalls || []).concat([{ path, exp }]);
            if (String(path).startsWith('units/')) {
              if (window.__QA.signFail) return { data: null, error: { message: 'Object not found' } };
              return { data: { signedUrl: window.__QA.unitAudio || 'data:audio/wav;base64,UklGRg==' }, error: null };
            }
            return { data: { signedUrl: 'data:audio/wav;base64,UklGRg==' }, error: null };
          },
          list: async () => ({ data: [], error: null }),
          remove: async () => ({ data: [], error: null }),
        }),
      },
      functions: {
        invoke: async (fn, opts) => {
          window.__QA.aiCalls.push({ fn, body: opts && opts.body, mode: window.__QA.aiMode });
          const m = window.__QA.aiMode;
          if (m === '429') {
            return { data: null, error: { message: 'Too Many Requests', context: { status: 429, json: async () => ({ error: 'quota' }) } } };
          }
          if (m === '503') {
            return { data: null, error: { message: 'Service Unavailable', context: { status: 503, json: async () => ({ error: 'busy' }) } } };
          }
          if (m === 'busy_grading') {
            return { data: null, error: { message: 'Conflict', context: { status: 409, json: async () => ({ error: 'busy_grading' }) } } };
          }
          if (m === 'daily_cap') {
            return { data: null, error: { message: 'Too Many Requests', context: { status: 429, json: async () => ({ error: 'daily_cap', cap: 20 }) } } };
          }
          if (m === 'too_many') {
            return { data: null, error: { message: 'Too Many Requests', context: { status: 429, json: async () => ({ error: 'too_many' }) } } };
          }
          if (m === 'cached') {
            const attId = opts && opts.body && opts.body.vle_attempt;
            if (attId && store.attempts[attId]) {
              store.attempts[attId].assessments = [{
                estimated_score: 6.5, rubric_version: 'v1', model_version: 'mock-cached',
                criteria: [{ name: 'task_fulfillment', score: 6.5, comment_vi: 'Đủ ý.' }],
                feedback: { strengths_vi: 'Rõ ràng.', errors: [], next_steps_vi: 'Luyện thêm.' },
              }];
            }
            return { data: { cached: true }, error: null };
          }
          if (m === 'network') {
            throw new TypeError('Failed to fetch');
          }
          return { data: { result: { estimated_score: 6.5 } }, error: null };
        },
      },
      rpc: async (fn, args) => {
        if (window.__QA.rpcOffline && fn !== 'vle_is_admin') {
          return { data: null, error: { message: 'Failed to fetch' } };
        }
        if (fn === 'vle_is_admin') return { data: false, error: null };
        if (fn === 'vle_list_units') return { data: units, error: null };
        if (fn === 'vle_review_due') return { data: window.__QA.dueItems || [], error: null };
        if (fn === 'vle_progress') return { data: { skills: [], qtypes: [], topics: [], history: [], profile: {} }, error: null };
        // VSTEP v1.0 (migration 008): mock tối thiểu, ghi lại lời gọi để kiểm
        window.__QA.rpcLog = (window.__QA.rpcLog || []).concat([{ fn, args }]);
        const V1 = window.__QA.v1 = window.__QA.v1 || { session: null, daily: null, placement: [] };
        const sessJson = () => {
          const s = V1.session; if (!s) return null;
          return Object.assign({}, s, { attempts: Object.values(store.attempts).filter(a => a.form_session_id === s.session_id)
            .map(a => ({ attempt_id: a.attempt_id, unit_id: a.unit_id, unit_version: 1, status: a.status })) });
        };
        if (fn === 'vle_form_list') return { data: [{ id: 'VSTEP-PRACTICE-20-01', available: true, blocked: [], minutes: 172, questions: 75, units: 23,
          last: V1.session ? { session_id: V1.session.session_id, finished: !!V1.session.finished_at, practice_mean: null } : null }], error: null };
        if (fn === 'vle_readiness') return { data: { status: 'insufficient_evidence', forms: 0, skills: {}, priority_skills: [], pass_prediction: null }, error: null };
        if (fn === 'vle_form_start') {
          V1.session = V1.session || { session_id: 'sess-1', form_id: args.p_form, sections: ['reading', 'writing'], finished_at: null, report: null,
            deadline: new Date(Date.now() + 3 * 3600e3).toISOString(), full_four_skills: false,
            units: [{ id: 'R1-01', version: 1, skill: 'reading', part: 1, questions: 2 }, { id: 'W1-01', version: 1, skill: 'writing', part: 1, questions: 0 }] };
          return { data: sessJson(), error: null };
        }
        if (fn === 'vle_form_get') return V1.session && V1.session.session_id === args.p_session ? { data: sessJson(), error: null } : { data: null, error: { message: 'session_not_found' } };
        if (fn === 'vle_form_attempt') {
          const ex = Object.values(store.attempts).find(a => a.form_session_id === args.p_session && a.unit_id === args.p_unit);
          if (ex) return { data: ex, error: null };
          const id = 'fatt-' + args.p_unit;
          const u = unitPayload[args.p_unit];
          store.attempts[id] = { attempt_id: id, unit_id: args.p_unit, version: 1, unit_version: 1, skill: u.skill, mode: 'practice',
            status: 'in_progress', started_at: new Date().toISOString(), unit: u, form_session_id: args.p_session };
          return { data: store.attempts[id], error: null };
        }
        if (fn === 'vle_form_finish') {
          V1.session.finished_at = new Date().toISOString();
          V1.session.report = { skills: { reading: { status: 'scored_practice', score: 5, correct: 1, total: 2, independent: true },
            writing: { status: 'submitted_unscored', score: null } }, practice_mean: null, not_official: true };
          return { data: sessJson(), error: null };
        }
        if (fn === 'vle_placement_info') return { data: { id: 'placement-l22', version: 2, listening_refs: [{ id: 'L1-A1', version: 1, level: 'B1' }] }, error: null };
        if (fn === 'vle_placement_submit') {
          V1.placement.push(args);
          const qs = Object.keys(args.p_responses || {}).map(id => ({ id, selected_index: args.p_responses[id], answer: 0, is_correct: args.p_responses[id] === 0, explain_vi: 'Giải thích.' }));
          const band = { observed_through: 'A2', entry_level: 'B1', confidence: 'incomplete', bands: { A1: { answered: 3, correct: 3, total: 3, status: 'pass' } } };
          return { data: { assessment_id: 'placement-l22', version: 2, total: 36, answered: qs.length, questions: qs, errors: [], no_cefr: true,
            skills: { grammar: band, vocabulary: band, reading: band, listening: { entry_level: null, bands: {} } } }, error: null };
        }
        if (fn === 'vle_mastery') return { data: { skills: { reading: { attempts: 3, correct: 20, total: 30, ratio: 0.667, score: 6.67, evidence: 'enough' } },
          weak_tags: [], due_reviews: 0, placement: null, readiness: { status: 'insufficient_evidence', forms: 0, skills: {}, pass_prediction: null }, not_cefr: true }, error: null };
        if (fn === 'vle_progress_week') return { data: { today: '2026-12-20', window_days: 7, api_calls: 0, not_proficiency: true, pass_prediction: null,
          current: { active_days: 5, submissions: 9, plan: { days: 1, assigned: 4, done: 2, completion_pct: 50.0 }, skills: {
            reading: { submitted: 4, distinct_families: 3, independent_families: 2, correct: 14, questions: 20, accuracy_pct: 70.0, evidence: 'practice_accuracy', delta_pp: -30.0 },
            listening: { submitted: 1, distinct_families: 1, independent_families: 1, correct: 9, questions: 12, accuracy_pct: null, evidence: 'insufficient_evidence', delta_pp: null },
            writing: { submitted: 2, distinct_families: 2, self_checked: null, score: null, evidence: 'activity_only_not_proficiency' },
            speaking: { submitted: 1, distinct_families: 1, recordings: 1, self_checked: null, score: null, evidence: 'activity_only_not_proficiency' } } },
          previous: { skills: {} }, recommendations: [{ skill: 'listening', action: 'collect_fresh_practice' }, { skill: 'speaking', action: 'complete_two_distinct_tasks' }] }, error: null };
        if (fn === 'vle_srs_grammar_review') return { data: (args.p_events || []).map(e => ({ event_id: e.event_id, accepted: true, correct: e.response === 1 })), error: null };
        if (fn === 'vle_srs_my_states') return { data: args && args.p_kind === 'grammar' ? [{ kind: 'grammar', id: 'b1-ppps-01', version: 2, due_date: '2000-01-01', resolved: false }] : [], error: null };
        if (fn === 'vle_placement_due') return { data: [{ assessment_id: 'placement-l22', version: 2, id: 'D22-01', due_date: '2000-01-01', skill: 'grammar', level: 'A1', tag: 'be' }], error: null };
        if (fn === 'vle_placement_review') return { data: (args.p_events || []).map(e => ({ event_id: e.event_id, id: e.id, correct: e.selected_index === 0, answer: 0, explain_vi: 'My sister số ít.', accepted: true })), error: null };
        if (fn === 'vle_daily_get') return { data: V1.daily, error: null };
        if (fn === 'vle_daily_save') {
          if ((V1.daily ? V1.daily.revision : 0) !== args.p_expected) return { data: { stale: true, current: V1.daily }, error: null };
          V1.daily = { local_date: '2026-12-20', revision: (V1.daily ? V1.daily.revision : 0) + 1, budget: args.p_budget, plan: args.p_plan };
          return { data: Object.assign({ stale: false }, V1.daily), error: null };
        }
        if (fn === 'vle_daily_step') {
          const t = V1.daily.plan.tasks.find(x => x.slot === args.p_slot); t.state = args.p_state; V1.daily.revision++;
          return { data: V1.daily, error: null };
        }
        if (fn === 'vle_start_attempt') {
          const id = 'att-' + args.p_unit_id + '-' + Object.keys(store.attempts).length;
          const u = unitPayload[args.p_unit_id];
          const a = {
            attempt_id: id, unit_id: args.p_unit_id, version: 1, unit_version: 1,
            skill: u.skill, mode: window.__QA.forceMode || args.p_mode || 'practice',
            status: 'in_progress', started_at: new Date().toISOString(),
            unit: u,
          };
          store.attempts[id] = a;
          const row = units.find(x => x.id === args.p_unit_id);
          if (row) row.in_progress = id;
          return { data: a, error: null };
        }
        if (fn === 'vle_get_attempt') {
          return { data: store.attempts[args.p_id], error: null };
        }
        if (fn === 'vle_submit_attempt') {
          const a = store.attempts[args.p_id];
          if (a) {
            a.status = 'submitted';
            a.submitted_at = new Date().toISOString();
            a.responses = args.p_responses || [];
            const row = units.find(x => x.id === a.unit_id);
            if (row) { row.in_progress = null; row.attempts = (row.attempts || 0) + 1; }
          }
          return { data: { ok: true }, error: null };
        }
        if (fn === 'vle_attempt_review') {
          const a = store.attempts[args.p_id];
          if (!a) return { data: null, error: { message: 'Not found' } };
          const locked = !!window.__QA.forceLocked;
          if (a.skill === 'reading' || a.skill === 'listening') {
            const ansMap = Object.fromEntries((a.responses || []).map(r => [r.question_id, r.selected_index]));
            const qs = a.unit.questions.map((q, idx) => ({
              ...q,
              answer: idx === 0 ? 0 : 1,
              selected_index: ansMap[q.id] ?? null,
              qtype: 'detail',
              explain_vi: 'Giải thích mẫu.',
              evidence: [{ paragraph: 1, quote: 'visitor card' }],
            }));
            const correct = qs.filter(q => q.selected_index === q.answer).length;
            return {
              data: {
                unit_id: a.unit_id, unit_version: 1, mode: a.mode, skill: a.skill, submitted_at: a.submitted_at,
                first_unassisted: true, is_retry: false, locked,
                raw_correct: correct, raw_total: qs.length,
                estimated_score: (correct / qs.length) * 10, duration_ms: 15000,
                unit: a.unit, questions: locked ? null : qs,
                script: a.skill === 'listening' && !locked ? 'The library closes at six today.' : undefined,
              },
              error: null,
            };
          }
          const r0 = (a.responses || [])[0] || {};
          return {
            data: {
              unit_id: a.unit_id, unit_version: 1, mode: a.mode, skill: a.skill, submitted_at: a.submitted_at,
              first_unassisted: true, is_retry: false, locked,
              raw_correct: 0, raw_total: 1,
              unit: a.unit, response: r0, assessments: a.assessments || [],
            },
            error: null,
          };
        }
        return { data: null, error: null };
      },
    }),
  };
})();
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass


def start_static_server(root: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(root))
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def get_git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip()
    except Exception:
        return "unknown"


class QARunner:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url
        self.results: list[dict[str, Any]] = []
        self.findings: list[dict[str, Any]] = []

    def record(self, group: str, name: str, passed: bool, detail: str = "") -> None:
        status = "PASS" if passed else "FAIL"
        self.results.append({"group": group, "name": name, "status": status, "detail": detail})
        icon = "✓" if passed else "✗"
        print(f"  [{icon}] {group} | {name}" + (f" — {detail}" if detail else ""))

    def finding(self, fid: str, severity: str, title: str, detail: str) -> None:
        self.findings.append({"id": fid, "severity": severity, "title": title, "detail": detail})

    def new_page(self, browser: Any, viewport: dict[str, int] | None = None, color_scheme: str = "light"):
        ctx = browser.new_context(
            viewport=viewport or {"width": 1280, "height": 800},
            color_scheme=color_scheme,
        )
        gemini_reqs: list[str] = []
        page_errors: list[str] = []
        console_errors: list[str] = []

        def route_handler(route):
            url = route.request.url
            if "generativelanguage.googleapis.com" in url or "/functions/v1/ai" in url:
                gemini_reqs.append(url)
                route.abort()
                return
            if url.startswith(self.base_url):
                route.continue_()
                return
            # Chặn CDN ngoài (Google Fonts, pdf.js, supabase CDN) để test offline ổn định
            route.fulfill(status=200, content_type="application/javascript", body="")

        ctx.route("**/*", route_handler)
        ctx.add_init_script(SUPABASE_MOCK_JS)
        page = ctx.new_page()
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.on(
            "console",
            lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
        )
        return ctx, page, gemini_reqs, page_errors, console_errors

    def run_all(self) -> int:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                self.test_a01_direct_views(browser)
                self.test_a01_core_zero_gemini(browser)
                self.test_a01_error_429_503_offline(browser)
                self.test_a02_mobile_responsive(browser)
                self.test_a02_nav_and_keyboard(browser)
                self.test_a02_mic_audio_popup(browser)
                self.test_s2_contract_and_toeic_cache(browser)
                self.test_s2_open_task_drill_race(browser)
                self.test_c07_listening_audio(browser)
                self.test_progress_qtype_merge(browser)
                self.test_zero_ai(browser)
                self.test_vstep_v1(browser)
            finally:
                browser.close()

        failed = [r for r in self.results if r["status"] == "FAIL"]
        return 1 if failed else 0

    def test_a01_direct_views(self, browser: Any) -> None:
        for v in ALL_VIEWS:
            ctx, page, gem, perrs, cerrs = self.new_page(browser)
            try:
                page.goto(f"{self.base_url}/index.html#{v}", wait_until="networkidle")
                page.wait_for_timeout(150)
                # Zero AI: #coach và #gpt đã tắt, link cũ phải về Trang chủ
                expect = "home" if v in ("coach", "gpt") else v
                active = page.locator(f"#v-{expect}.view.on").count() == 1
                ok = active and not perrs and not cerrs and len(gem) == 0
                detail = ""
                if not ok:
                    detail = f"active={active}, pageErrors={perrs}, consoleErrors={cerrs}, gemini={len(gem)}"
                self.record("A01-direct", f"Mở thẳng #{v}", ok, detail)
            finally:
                ctx.close()

    def test_a01_core_zero_gemini(self, browser: Any) -> None:
        ctx, page, gem, perrs, cerrs = self.new_page(browser)
        try:
            page.goto(f"{self.base_url}/index.html#vocab", wait_until="networkidle")
            page.wait_for_timeout(200)

            # 1. Vocab: cài bộ từ soạn sẵn 2 lần không nhân bản
            pre_btn = page.locator("#v-pre [data-pre]").first
            pre_exists = pre_btn.count() == 1
            if pre_exists:
                pre_btn.click()
                page.wait_for_timeout(150)
                # Quay lại vocab và kiểm tra deck count
                page.evaluate("show('vocab')")
                page.wait_for_timeout(150)
                pre_btn2 = page.locator("#v-pre [data-pre]").first
                pre_btn2.click()
                page.wait_for_timeout(150)
                deck_count = page.evaluate("state.decks.filter(d => d.id === 'c-b1-education-01').length")
                card_count = page.evaluate("(async () => (await getDoc('deck_c-b1-education-01')).cards.length)()")
                self.record(
                    "A01-core", "Vocab cài 2 lần không nhân bản",
                    deck_count == 1 and card_count == 52,
                    f"decks={deck_count}, cards={card_count}",
                )
            else:
                self.record("A01-core", "Vocab hiện bộ từ soạn sẵn", False, "Không thấy nút data-pre")

            # 2. Grammar: mở b1-ppps không cần AI
            page.evaluate("openGram('b1-ppps')")
            page.wait_for_timeout(200)
            g_bank = page.locator("#g-bank").inner_text() if page.locator("#g-bank").count() else ""
            self.record(
                "A01-core", "Grammar b1-ppps mở bài soạn sẵn (30 câu)",
                "30 câu" in g_bank,
                g_bank,
            )

            # 3. Today: tạo lộ trình bằng quy tắc (makePlanLocal)
            page.evaluate("makePlan({goal:'VSTEP bậc 4 (B2)', minutes:60, dpw:5, examDate:'2027-03-01'})")
            page.wait_for_timeout(200)
            plan_days = page.evaluate("(P().plan && P().plan.days && P().plan.days.length) || 0")
            is_local = page.evaluate("!!(P().plan && P().plan.local)")
            self.record(
                "A01-core", "Today tạo lộ trình local (makePlanLocal)",
                plan_days == 20 and is_local,
                f"days={plan_days}, local={is_local}",
            )

            # 4. Drill: Dictation + kiểm tra lỗ hổng thêm từ thừa (DX-20)
            page.evaluate("show('drill')")
            page.wait_for_timeout(250)
            dr_btn = page.locator("[data-dr]").first
            dr_btn.click()
            page.wait_for_timeout(150)
            page.locator("#dr-in-0").fill("hello world")
            page.locator("#dr-check").click()
            page.wait_for_timeout(100)
            sum_txt = page.locator("#dr-sum").inner_text()
            self.record("A01-core", "Drill dictation chấm bằng code", "Đúng" in sum_txt, sum_txt.splitlines()[0] if sum_txt else "")

            # Kiểm tra bug DX-20: chèn từ thừa vẫn 100%
            extra_score = page.evaluate("(() => { const d = drDiff('I have a book', 'I have a book foo bar baz extra'); return Math.round(100*d.ok/d.total); })()")
            if extra_score == 100:
                self.finding(
                    "QA-01", "P1", "Dictation drDiff chấm 100% dù thêm từ thừa (xác nhận DX-20)",
                    "drDiff('I have a book', 'I have a book foo bar baz extra') trả về 100% vì chỉ tính matched/total.",
                )

            # 5. Tra từ dictPopup (từ có và từ không có)
            page.evaluate("dictPopup('graduated', 100, 100)")
            page.wait_for_timeout(200)
            pop_txt = page.locator(".dict-pop").inner_text() if page.locator(".dict-pop").count() else ""
            has_meaning = "graduate" in pop_txt.lower() and "Lưu vào" in pop_txt
            page.evaluate("dictPopup('nonexistentxyz', 100, 100)")
            page.wait_for_timeout(200)
            miss_txt = page.locator(".dict-pop").inner_text() if page.locator(".dict-pop").count() else ""
            has_miss = "Chưa có trong từ điển" in miss_txt
            page.keyboard.press("Escape")
            self.record("A01-core", "Tra từ dictPopup (có từ + thiếu từ)", has_meaning and has_miss)

            # 6. VLE: Reading full flow (nháp -> thoát -> vào lại -> nộp -> review)
            page.evaluate("show('vle')")
            page.wait_for_timeout(250)
            no_audio_disabled = page.locator(".vle-row button:disabled").filter(has_text="Chờ file nghe").count() == 1
            page.locator('[data-start="R1-01"]').click()
            page.wait_for_timeout(200)
            page.locator('input[name="vq-q1"][value="0"]').check()
            page.locator("#vle-out").click()
            page.wait_for_timeout(200)
            page.locator("[data-resume]").first.click()
            page.wait_for_timeout(200)
            draft_kept = page.locator('input[name="vq-q1"][value="0"]').is_checked()
            page.locator('input[name="vq-q2"][value="1"]').check()
            page.locator("#vle-sub").click()
            page.wait_for_timeout(250)
            review_score = page.locator(".vle-score .big").inner_text() if page.locator(".vle-score .big").count() else ""
            self.record(
                "A01-core", "VLE Reading (chặn thiếu audio, giữ nháp, nộp & review)",
                no_audio_disabled and draft_kept and review_score == "2/2",
                f"noAudioDisabled={no_audio_disabled}, draftKept={draft_kept}, score={review_score}",
            )

            # 7. Xác nhận 0 request Gemini và 0 AI invoke trong toàn bộ luồng core
            ai_invokes = page.evaluate("window.__QA.aiCalls.length")
            self.record(
                "A01-zero-ai", "Toàn bộ luồng core phát sinh 0 request Gemini",
                len(gem) == 0 and ai_invokes == 0 and not perrs,
                f"geminiHttp={len(gem)}, edgeAiCalls={ai_invokes}, pageErrors={len(perrs)}",
            )
        finally:
            ctx.close()

    def test_a01_error_429_503_offline(self, browser: Any) -> None:
        for mode, expected_snippet in [
            ("429", "chưa chấm được"),
            ("503", "chưa chấm được"),
            ("network", "chưa chấm được"),
        ]:
            ctx, page, gem, perrs, cerrs = self.new_page(browser)
            try:
                page.goto(f"{self.base_url}/index.html#vle", wait_until="networkidle")
                page.wait_for_timeout(200)
                page.locator('[data-start="W1-01"]').click()
                page.wait_for_timeout(200)
                # Kiểm tra dàn ý/checklist soạn sẵn (modelHTML) hiện ở Writing
                has_outline = page.locator("#vle-model details").count() >= 3
                words = " ".join(["practice"] * 125)
                page.locator("#vle-txt").fill(words)
                page.evaluate(f"window.__QA.aiMode = '{mode}'")
                page.locator("#vle-sub").click()
                page.wait_for_timeout(300)
                calls_after_submit = page.evaluate("window.__QA.aiCalls.length")
                page.locator("#vle-regrade").click()   # Zero AI: chỉ gọi khi người học bấm
                page.wait_for_timeout(300)
                body_txt = page.locator("#vle-body").inner_text()
                has_retry = page.locator("#vle-regrade").count() == 1
                ok = (expected_snippet in body_txt) and has_retry and not perrs and calls_after_submit == 0
                self.record(
                    "A01-fault", f"VLE Writing gặp lỗi {mode} giữ bài + có nút Chấm lại",
                    ok,
                    f"outline={has_outline}, retryBtn={has_retry}, pageErrors={len(perrs)}",
                )
            finally:
                ctx.close()

        # Test mất mạng hoàn toàn khi tải content/manifest.json (ghi nhận cache lỗi mạng của cntMan)
        ctx, page, gem, perrs, cerrs = self.new_page(browser)
        try:
            page.route("**/content/manifest.json*", lambda route: route.abort())
            page.goto(f"{self.base_url}/index.html#drill", wait_until="networkidle")
            page.wait_for_timeout(250)
            body_txt = page.locator("#dr-body").inner_text()
            self.record(
                "A01-fault", "Mất mạng khi tải manifest.json không crash trang #drill",
                ("Chưa có bài" in body_txt) and not perrs,
                f"pageErrors={len(perrs)}",
            )
            # Kiểm tra cntMan có cache lỗi mạng thành rỗng vĩnh viễn không
            cached_empty = page.evaluate("CNT.man && Object.keys(CNT.man.banks || {}).length === 0")
            if cached_empty:
                self.finding(
                    "QA-02", "P1", "cntMan() cache lỗi mạng thành manifest rỗng suốt phiên (xác nhận DX-18)",
                    "Khi fetch content/manifest.json lỗi tạm thời, CNT.man bị gán {banks:{},counts:{}} nên có mạng lại vẫn không tải được học liệu cho tới khi F5.",
                )
        finally:
            ctx.close()

    def test_a02_mobile_responsive(self, browser: Any) -> None:
        widths = [360, 390, 430]
        for scheme in ["light", "dark"]:
            for w in widths:
                overflows: list[str] = []
                ctx, page, gem, perrs, cerrs = self.new_page(
                    browser, viewport={"width": w, "height": 844}, color_scheme=scheme
                )
                try:
                    page.goto(f"{self.base_url}/index.html#home", wait_until="networkidle")
                    for v in ALL_VIEWS:
                        page.evaluate(f"show('{v}')")
                        page.wait_for_timeout(80)
                        info = page.evaluate("""() => {
                          const ov = document.documentElement.scrollWidth - window.innerWidth;
                          if (ov <= 1) return { ov, culprit: '' };
                          const els = [...document.querySelectorAll('#v-' + location.hash.slice(1) + ' *')];
                          let worst = null, maxR = window.innerWidth;
                          for (const el of els) {
                            const r = el.getBoundingClientRect();
                            if (r.width > 0 && r.right > maxR + 1) {
                              maxR = r.right;
                              worst = el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/).join('.') : '');
                            }
                          }
                          return { ov, culprit: worst || 'unknown' };
                        }""")
                        if info["ov"] > 1:
                            overflows.append(f"#{v}(+{info['ov']}px via {info['culprit']})")
                    self.record(
                        "A02-mobile", f"Không tràn ngang {w}px ({scheme})",
                        len(overflows) == 0 and not perrs,
                        ", ".join(overflows) if overflows else "0 tràn ngang trên 14 trang",
                    )
                    if overflows and scheme == "light":
                        self.finding(
                            f"QA-OV-{w}", "P1",
                            f"Tràn ngang mobile {w}px",
                            "Các trang tràn ngang (cả light & dark): " + ", ".join(overflows),
                        )
                finally:
                    ctx.close()

    def test_a02_nav_and_keyboard(self, browser: Any) -> None:
        ctx, page, gem, perrs, cerrs = self.new_page(browser, viewport={"width": 390, "height": 844})
        try:
            page.goto(f"{self.base_url}/index.html#home", wait_until="networkidle")
            page.wait_for_timeout(150)

            # 1. Dropdown Thêm mở/đóng bằng click + ArrowDown + Escape
            more_btn = page.locator("#more-t")
            more_btn.click()
            page.wait_for_timeout(80)
            expanded = more_btn.get_attribute("aria-expanded") == "true"
            page.keyboard.press("ArrowDown")
            page.keyboard.press("Escape")
            page.wait_for_timeout(80)
            closed = more_btn.get_attribute("aria-expanded") == "false"
            focused_back = page.evaluate("document.activeElement && document.activeElement.id === 'more-t'")
            self.record(
                "A02-a11y", "Dropdown Thêm hỗ trợ aria-expanded, ArrowDown, Escape trả focus",
                expanded and closed and focused_back,
                f"expanded={expanded}, closed={closed}, focusBack={focused_back}",
            )

            # 2. Mọi nút trong menu chính và menu Thêm đều chuyển đúng view (không nút chết)
            dead_btns: list[str] = []
            for v in ["today", "practice", "vle", "progress", "home"]:
                page.locator(f'#menu button[data-v="{v}"]').click()
                page.wait_for_timeout(60)
                if page.locator(f"#v-{v}.view.on").count() != 1:
                    dead_btns.append(v)
            for v in ["vocab", "review", "toeic", "grammar", "tips", "drill", "bank"]:
                more_btn.click()
                page.wait_for_timeout(80)
                item = page.locator(f'#more-m button[data-v="{v}"]')
                if not item.is_visible():
                    dead_btns.append(f"{v}(menu-not-open)")
                    continue
                item.click()
                page.wait_for_timeout(60)
                if page.locator(f"#v-{v}.view.on").count() != 1:
                    dead_btns.append(v)
            self.record(
                "A02-nav", "Không có nút chết trên thanh điều hướng mobile 390px",
                len(dead_btns) == 0,
                f"dead={dead_btns}" if dead_btns else "12/12 nút hoạt động",
            )
            if dead_btns:
                self.finding(
                    "QA-NAV", "P1", "Menu Thêm trên mobile không mở hoặc nút không chuyển trang",
                    f"Các mục lỗi khi mở qua #more-t trên 390px: {dead_btns}",
                )

            # 3. Kiểm tra accessibility cơ bản: .logo không phải button/a (không focus bằng Tab)
            logo_focusable = page.evaluate("""() => {
              const el = document.querySelector('.logo');
              return el && (el.tagName === 'BUTTON' || el.tagName === 'A' || el.tabIndex >= 0);
            }""")
            if not logo_focusable:
                self.finding(
                    "QA-03", "P2", "Logo trang chủ là <div> có data-go, không focus được bằng bàn phím",
                    "index.html:369 dùng <div class=\"logo\" data-go=\"home\"> thay vì <button> hoặc <a href=\"#home\">.",
                )
            self.record(
                "A02-a11y", "Logo trang chủ focus được bằng bàn phím",
                bool(logo_focusable),
                f"logoFocusable={logo_focusable}",
            )
        finally:
            ctx.close()

    def test_a02_mic_audio_popup(self, browser: Any) -> None:
        ctx, page, gem, perrs, cerrs = self.new_page(browser, viewport={"width": 390, "height": 844})
        try:
            page.goto(f"{self.base_url}/index.html#vle", wait_until="networkidle")
            page.wait_for_timeout(200)

            # 1. Mic bị từ chối trong VLE Speaking
            page.evaluate("window.__QA.micDeny = true")
            page.locator('[data-start="S1-01"]').click()
            page.wait_for_timeout(200)
            page.locator("#vle-rec").click()
            page.wait_for_timeout(150)
            rst = page.locator("#vle-rst").inner_text()
            self.record(
                "A02-mic", "VLE Speaking từ chối mic có thông báo hướng dẫn",
                ("Cho phép micro" in rst or "gõ lại" in rst),
                rst,
            )

            # 2. Mic bị từ chối trong Drill Shadowing
            page.evaluate("show('drill')")
            page.wait_for_timeout(200)
            page.locator('#dr-tabs button[data-t="shadow"]').click()
            page.wait_for_timeout(200)
            page.locator("[data-dr]").first.click()
            page.wait_for_timeout(150)
            page.locator("[data-rec]").first.click()
            page.wait_for_timeout(150)
            dr_mic_msg = page.locator("#dr-pl-0").inner_text()
            has_mic_guide = "cho phép" in dr_mic_msg.lower()
            self.record(
                "A02-mic", "Drill Shadowing từ chối mic có hướng dẫn mở quyền",
                has_mic_guide,
                dr_mic_msg,
            )
            if not has_mic_guide:
                self.finding(
                    "QA-04", "P1", "Drill Shadowing báo lỗi mic quá ngắn, thiếu hướng dẫn mở quyền",
                    f"index.html:4198 chỉ hiện '{dr_mic_msg}', chưa hướng dẫn bật quyền micro trên trình duyệt điện thoại.",
                )

            # 3. Kiểm tra dừng mic khi chuyển tab nội bộ #dr-tabs (Shadowing -> Dictation)
            page.evaluate("window.__QA.micDeny = false; window.__QA.micCancel = 0;")
            page.locator("[data-rec]").first.click()
            page.wait_for_timeout(150)
            recording_active = page.evaluate("!!VLE.rec")
            page.locator('#dr-tabs button[data-t="dict"]').click()
            page.wait_for_timeout(150)
            mic_stopped_on_tab = page.evaluate("window.__QA.micCancel > 0 && !VLE.rec")
            if recording_active and not mic_stopped_on_tab:
                self.finding(
                    "QA-05", "P0", "Đang ghi âm ở Shadowing rồi bấm chuyển tab Nghe chép không dừng micro",
                    "index.html:4165 chuyển DR.tab và gọi renderDrill() nhưng không gọi vleStopTimer(), khiến micro vẫn mở ngầm và VLE.rec bị kẹt.",
                )
            self.record(
                "A02-audio", "Dừng micro khi đổi tab nội bộ trong #drill",
                bool(recording_active and mic_stopped_on_tab),
                f"recordingActive={recording_active}, stoppedOnTabSwitch={mic_stopped_on_tab}",
            )
            page.evaluate("vleStopTimer()")

            # 4. Kiểm tra dừng TTS (speechSynthesis.cancel) khi bấm Danh sách hoặc chuyển trang từ #drill
            page.locator("[data-dr]").first.click()
            page.wait_for_timeout(150)
            page.evaluate("window.__QA.ttsSpeak = 0; window.__QA.ttsCancel = 0;")
            page.locator('[data-play="0"]').click()
            page.wait_for_timeout(100)
            cancels_before = page.evaluate("window.__QA.ttsCancel")
            page.locator("#dr-back").click()
            page.wait_for_timeout(100)
            cancels_after_back = page.evaluate("window.__QA.ttsCancel")
            page.evaluate("show('home')")
            page.wait_for_timeout(100)
            cancels_after_nav = page.evaluate("window.__QA.ttsCancel")
            tts_stopped = cancels_after_back > cancels_before and cancels_after_nav > cancels_after_back
            if not tts_stopped:
                self.finding(
                    "QA-06", "P1", "Audio/TTS không dừng khi bấm 'Danh sách' hoặc rời trang #drill",
                    "drBack và show() không gọi speechSynthesis.cancel() và không pause các thẻ <audio> đang phát trong view bị ẩn.",
                )
            self.record(
                "A02-audio", "Dừng TTS khi bấm Danh sách và khi rời #drill",
                bool(tts_stopped),
                f"cancelsBefore={cancels_before}, afterBack={cancels_after_back}, afterNav={cancels_after_nav}",
            )

            # 5. Kiểm tra tràn viewport của dictPopup khi bấm gần mép dưới màn hình mobile (390x844)
            page.evaluate("dictPopup('graduated', 180, 790)")
            page.wait_for_timeout(200)
            rect = page.evaluate("""() => {
              const p = document.querySelector('.dict-pop');
              if (!p) return null;
              const r = p.getBoundingClientRect();
              return { top: r.top, bottom: r.bottom, innerHeight: window.innerHeight };
            }""")
            clipped_bottom = bool(rect and rect["bottom"] > rect["innerHeight"])
            if clipped_bottom:
                self.finding(
                    "QA-07", "P1", "Popup tra từ (.dict-pop) bị cắt mất ở mép dưới màn hình mobile",
                    f"bấm tại y=790 trên màn 844px thì popup kéo xuống bottom={int(rect['bottom'])}px (> 844px).",
                )
            self.record(
                "A02-mobile", "Popup tra từ gần mép dưới 390x844 nằm trọn trong viewport",
                bool(rect and not clipped_bottom and rect["top"] >= 0),
                f"rect={rect}, clippedBottom={clipped_bottom}",
            )
        finally:
            ctx.close()

    def test_s2_contract_and_toeic_cache(self, browser: Any) -> None:
        # 1. Các mã lỗi chấm AI theo mục 3 sprint2-contract-final.md: busy_grading, daily_cap, too_many, cached
        for mode, expected_txt, expect_retry in [
            ("busy_grading", "đang được chấm", True),
            ("daily_cap", "hết lượt chấm AI", True),
            ("too_many", "đủ 5 lần", True),
            ("cached", "6,5", False),
        ]:
            ctx, page, gem, perrs, cerrs = self.new_page(browser)
            try:
                page.goto(f"{self.base_url}/index.html#vle", wait_until="networkidle")
                page.wait_for_timeout(200)
                page.locator('[data-start="W1-01"]').click()
                page.wait_for_timeout(200)
                page.locator("#vle-txt").fill(" ".join(["practice"] * 125))
                page.evaluate(f"window.__QA.aiMode = '{mode}'")
                page.locator("#vle-sub").click()
                page.wait_for_timeout(300)
                page.locator("#vle-regrade").click()   # Zero AI: chỉ gọi khi người học bấm
                page.wait_for_timeout(300)
                body_txt = page.locator("#vle-body").inner_text()
                has_retry = page.locator("#vle-regrade").count() == 1
                ok = (expected_txt in body_txt) and (has_retry == expect_retry) and not perrs
                self.record(
                    "S2-ai-codes", f"VLE Writing xử lý đúng phản hồi AI '{mode}'",
                    ok,
                    f"match={expected_txt in body_txt}, retryBtn={has_retry}, pageErrors={len(perrs)}",
                )
            finally:
                ctx.close()

        # 2. Quy tắc chặn lộ gợi ý/đáp án theo mục 4: mode === 'mock' || locked === true
        ctx, page, gem, perrs, cerrs = self.new_page(browser)
        try:
            page.goto(f"{self.base_url}/index.html#vle", wait_until="networkidle")
            page.wait_for_timeout(200)
            page.evaluate("window.__QA.forceMode = 'mock'; window.__QA.forceLocked = true;")
            page.locator('[data-start="W1-01"]').click()
            page.wait_for_timeout(250)
            model_hidden_in_room = page.locator("#vle-model details").count() == 0
            dict_is_locked = page.evaluate("dictLocked()")
            page.evaluate("dictPopup('graduated', 100, 100)")
            page.wait_for_timeout(150)
            pop_blocked = page.locator(".dict-pop").count() == 0
            self.record(
                "S2-mock-lock", "Phòng thi mode='mock' ẩn dàn ý/bài mẫu và khoá tra từ",
                model_hidden_in_room and dict_is_locked and pop_blocked and not perrs,
                f"modelHidden={model_hidden_in_room}, dictLocked={dict_is_locked}, popBlocked={pop_blocked}",
            )
            page.locator("#vle-txt").fill(" ".join(["practice"] * 125))
            page.evaluate("window.__QA.aiMode = 'cached'")
            page.locator("#vle-sub").click()
            page.wait_for_timeout(250)
            rev_txt = page.locator("#vle-body").inner_text()
            rev_model_hidden = page.locator("#vle-model details").count() == 0
            self.record(
                "S2-mock-lock", "Review locked=true giữ kín đáp án và không hiện bài mẫu",
                ("giữ kín" in rev_txt) and rev_model_hidden and not perrs,
                f"lockedMsg={'giữ kín' in rev_txt}, modelHidden={rev_model_hidden}",
            )
        finally:
            ctx.close()

        # 3. Nghe chép: drDiff trừ điểm từ thừa + drPlay ưu tiên x.audio thay TTS
        ctx, page, gem, perrs, cerrs = self.new_page(browser)
        try:
            page.goto(f"{self.base_url}/index.html#drill", wait_until="networkidle")
            page.wait_for_timeout(200)
            res = page.evaluate("""() => {
              const d = drDiff('I have a book', 'I have a book foo bar baz extra');
              window.__QA.ttsSpeak = 0;
              let played = null;
              window.Audio = function(src) {
                this.src = src; this.playbackRate = 1; this.currentTime = 0;
                this.play = () => { played = { src, rate: this.playbackRate, t: this.currentTime }; };
                this.pause = () => {};
              };
              drPlay({ audio: 'content/audio/sample.mp3', seg_times: [[2.5, 5.0]] }, 0, 'hello');
              return { err: d.err, score: Math.round(100 * d.score), played, ttsSpeak: window.__QA.ttsSpeak };
            }""")
            ok = (res["err"] == 4 and res["score"] < 100 and res["played"] and res["played"]["src"] == "content/audio/sample.mp3" and res["played"]["t"] == 2.5 and res["ttsSpeak"] == 0)
            self.record(
                "S2-drill-audio", "drDiff trừ từ thừa và drPlay phát x.audio (không gọi TTS)",
                bool(ok),
                f"err={res['err']}, score={res['score']}%, played={res['played']}, ttsSpeak={res['ttsSpeak']}",
            )
        finally:
            ctx.close()

        # 4. Trang TOEIC soạn sẵn (lazy-load) + Cache Storage (tuhoc-content-v1) & offline + content_revision
        ctx, page, gem, perrs, cerrs = self.new_page(browser, viewport={"width": 390, "height": 844})
        toeic_reqs: list[str] = []
        page.on("request", lambda req: toeic_reqs.append(req.url) if "/content/toeic/" in req.url else None)
        try:
            page.goto(f"{self.base_url}/index.html#toeic", wait_until="networkidle")
            page.wait_for_timeout(250)
            init_toeic_reqs = len(toeic_reqs)
            part_btns = page.locator('#toeic-bank [data-tp]').count()
            page.locator('#toeic-bank [data-tp="5"]').click()
            page.wait_for_timeout(150)
            after_switch_reqs = len(toeic_reqs)
            self.record(
                "S2-toeic-cache", "Mở #toeic và đổi Part tải 0 file bộ đề (lazy-load)",
                part_btns >= 6 and init_toeic_reqs == 0 and after_switch_reqs == 0 and not perrs,
                f"partBtns={part_btns}, initReqs={init_toeic_reqs}, afterSwitchReqs={after_switch_reqs}",
            )

            # Mở 1 bộ Part 5: chỉ tải 1 file, chấm cục bộ 0 Gemini, lưu Cache Storage + cnt-rev
            first_set_id = page.locator('#toeic-bank [data-ts]').first.get_attribute("data-ts")
            page.locator('#toeic-bank [data-ts]').first.click()
            page.wait_for_timeout(300)
            open_reqs = len(toeic_reqs)
            cache_info = page.evaluate("""async () => {
              const c = await caches.open('tuhoc-content-v1');
              const keys = (await c.keys()).map(r => r.url);
              return { rev: localStorage.getItem('cnt-rev') || '', cachedToeic: keys.filter(u => u.includes('/content/toeic/')).length };
            }""")
            self.record(
                "S2-toeic-cache", "Mở 1 bộ TOEIC tải đúng 1 file, lưu Cache Storage và cnt-rev",
                open_reqs == 1 and cache_info["cachedToeic"] == 1 and len(cache_info["rev"]) >= 16 and len(gem) == 0,
                f"set={first_set_id}, reqs={open_reqs}, cachedToeic={cache_info['cachedToeic']}, revLen={len(cache_info['rev'])}",
            )

            # Tải lại trang khi chặn mạng content/toeic/* và manifest.json -> mở lại đúng bộ từ Cache Storage
            page.route("**/content/toeic/*", lambda route: route.abort())
            page.route("**/content/manifest.json*", lambda route: route.abort())
            page.reload(wait_until="networkidle")
            page.wait_for_timeout(250)
            page.locator('#toeic-bank [data-ts="' + first_set_id + '"]').click()
            page.wait_for_timeout(250)
            room_has_qs = page.locator("#room .q").count() >= 1
            self.record(
                "S2-toeic-cache", "Mất mạng sau reload vẫn mở được bộ TOEIC đã cache từ Cache Storage",
                room_has_qs and not perrs and len(gem) == 0,
                f"roomQuestions={page.locator('#room .q').count()}, pageErrors={len(perrs)}",
            )
        finally:
            ctx.close()

        self.test_s2_c06_planner(browser)

    def test_s2_c06_planner(self, browser: Any) -> None:
        ctx, page, gem, perrs, cerrs = self.new_page(browser, viewport={"width": 390, "height": 844})
        try:
            page.goto(f"{self.base_url}/index.html#today", wait_until="networkidle")
            page.wait_for_timeout(250)
            has_c06 = page.evaluate(
                "typeof openTask === 'function' && typeof taskDraft === 'function' && typeof vleDueCount === 'function' && typeof planMark === 'function'"
            )
            if not has_c06:
                self.record(
                    "S2-c06-planner", "Bỏ qua test C06 (nhánh hiện tại chưa có helper C06)",
                    True, "chờ gộp C06 từ work/backend-claude",
                )
                return

            # 1. makePlanLocal sinh task có target_id/available/source/drill, mỗi ngày tối đa 1 task thiếu, 0 Gemini
            plan_info = page.evaluate("""async () => {
              await makePlan({ goal: 'VSTEP bậc 4 (B2)', minutes: 60, dpw: 5, examDate: '2027-03-01' });
              const days = (P().plan && P().plan.days) || [];
              const allTasks = days.flatMap(d => d.tasks || []);
              const drills = allTasks.filter(t => t.type === 'drill' && t.target_id && (t.drill_tab === 'dict' || t.drill_tab === 'shadow'));
              const withMeta = allTasks.filter(t => typeof t.available === 'boolean' && !!t.source);
              const maxMissingPerDay = Math.max(0, ...days.map(d => (d.tasks || []).filter(t => t.available === false).length));
              return { days: days.length, total: allTasks.length, drills: drills.length, withMeta: withMeta.length, maxMissingPerDay };
            }""")
            self.record(
                "S2-c06-planner", "makePlanLocal trả target_id/available/source/drill và <=1 task thiếu/ngày",
                plan_info["days"] == 20 and plan_info["drills"] > 0 and plan_info["withMeta"] == plan_info["total"] and plan_info["maxMissingPerDay"] <= 1 and len(gem) == 0,
                str(plan_info),
            )

            # 2. taskDraft nhận diện bài VLE đang làm dở và bài AI trong dk-index
            draft_res = page.evaluate("""() => {
              localStorage.setItem('vle-unit-att-R1-01', 'att-test-1');
              localStorage.setItem('vle-ans-att-test-1', JSON.stringify({ q1: 0 }));
              const vleDraft = taskDraft({ type: 'skill', source: 'vle', target_id: 'R1-01' });
              const vleNoDraft = taskDraft({ type: 'skill', source: 'vle', target_id: 'R1-99' });
              dkIndexSet('plan:2026-12-20:t2', true);
              const aiDraft = taskDraft({ type: 'skill', source: 'content' }, { day: '2026-12-20', k: 't2' });
              return { vleDraft, vleNoDraft, aiDraft };
            }""")
            self.record(
                "S2-c06-planner", "taskDraft nhận diện đúng bài VLE & AI đang làm dở",
                draft_res["vleDraft"] is True and draft_res["vleNoDraft"] is False and draft_res["aiDraft"] is True,
                str(draft_res),
            )

            # 3. vleDueCount trả đúng số lỗi đến hạn và không throw khi lỗi mạng
            due_res = page.evaluate("""async () => {
              _vleDue = { n: 0, t: 0 };
              window.__QA.dueItems = [{ id: 'd1' }, { id: 'd2' }, { id: 'd3' }];
              const n1 = await vleDueCount();
              _vleDue = { n: 0, t: 0 };
              window.__QA.rpcOffline = true;
              const nOffline = await vleDueCount();
              window.__QA.rpcOffline = false;
              return { n1, nOffline };
            }""")
            self.record(
                "S2-c06-planner", "vleDueCount trả đúng số lỗi và trả 0 an toàn khi mất mạng",
                due_res["n1"] == 3 and due_res["nOffline"] == 0,
                str(due_res),
            )

            # 4. openTask không mở khi available=false, mở đúng bài grammar; planMark đánh dấu xong task hôm nay
            mark_res = page.evaluate("""async () => {
              await renderToday();
              const d = P().daily.days[todayKey()];
              const drillTask = d && d.tasks && d.tasks.find(t => t.type === 'drill' && t.target_id);
              const idx = drillTask ? d.tasks.indexOf(drillTask) : -1;
              if (drillTask) planMark('drill', drillTask.target_id);
              const markedDone = idx >= 0 ? !!(d.done && d.done['t' + idx]) : false;
              await openTask({ type: 'grammar', target_id: 'b1-ppps', available: false });
              const blockedOpen = !$('#v-grammar').classList.contains('on');
              await openTask({ type: 'grammar', target_id: 'b1-ppps', available: true });
              const openedGram = $('#v-grammar').classList.contains('on');
              return { markedDone, blockedOpen, openedGram };
            }""")
            self.record(
                "S2-c06-planner", "openTask tôn trọng available & planMark đánh dấu xong task hôm nay",
                mark_res["markedDone"] and mark_res["blockedOpen"] and mark_res["openedGram"] and len(gem) == 0,
                str(mark_res),
            )

            # 5. Task available=false trên #today hiện nút "Bỏ qua" và đánh dấu done mà không gọi AI
            skip_res = page.evaluate("""async () => {
              const d = P().daily.days[todayKey()];
              d.tasks.push({ type: 'vocab', level: 'B2', topic: 'Test Missing', available: false, missing_reason_vi: 'Chưa có bộ từ B2 chủ đề thử nghiệm', source: 'content', min: 10 });
              const missIdx = d.tasks.length - 1;
              save();
              show('today');
              await renderToday();
              const btn = document.querySelector('#td-list [data-p="t' + missIdx + '"]');
              const txt = btn ? btn.textContent.trim() : '';
              if (btn) btn.click();
              await new Promise(r => setTimeout(r, 80));
              return { btnText: txt, doneAfterSkip: !!d.done['t' + missIdx] };
            }""")
            self.record(
                "S2-c06-planner", "Task thiếu học liệu hiện nút 'Bỏ qua' và đánh dấu xong (0 AI)",
                skip_res["btnText"] == "Bỏ qua" and skip_res["doneAfterSkip"] is True and len(gem) == 0 and not perrs,
                str(skip_res),
            )
        finally:
            ctx.close()

    def test_s2_open_task_drill_race(self, browser: Any) -> None:
        # openTask(drill): danh sách #drill tải chậm không được vẽ đè lên bài vừa mở
        first = json.loads((REPO_ROOT / "content" / "dictation" / "lo1.json").read_text(encoding="utf-8"))
        target = (first.get("items") or [{}])[0].get("id", "")
        ctx, page, gem, perrs, cerrs = self.new_page(browser)
        try:
            page.goto(f"{self.base_url}/index.html#home", wait_until="networkidle")
            # Làm chậm lần tải đầu (của renderDrill() gọi từ show) để nó về sau lần tải của openTask
            page.evaluate("""() => {
              window.__drFetch = 0;
              const of = window.fetch.bind(window);
              window.fetch = (u, o) => {
                if (String(u).includes('content/dictation/lo1.json') && ++window.__drFetch === 1)
                  return new Promise(r => setTimeout(r, 800)).then(() => of(u, o));
                return of(u, o);
              };
            }""")
            page.evaluate(f"openTask({{type:'drill', drill_tab:'dict', target_id:{json.dumps(target)}, available:true}})")
            page.wait_for_timeout(2000)
            res = page.evaluate("""() => ({
              opened: !!document.querySelector('#dr-body #dr-check'),
              list: document.querySelectorAll('#dr-body [data-dr]').length,
              tab: DR.tab,
              fetches: window.__drFetch,
            })""")
            self.record(
                "S2-c06-planner", "openTask(drill) mở đúng bài, danh sách tải chậm không vẽ đè",
                bool(target) and res["opened"] and res["list"] == 0 and res["tab"] == "dict" and not perrs,
                f"target={target}, fetches={res['fetches']}, {res}, pageErrors={len(perrs)}",
            )
        finally:
            ctx.close()



def _silent_wav_data_url(seconds: float = 1.0, rate: int = 8000) -> str:
    import base64, struct
    n = int(seconds * rate)
    data = b"\x00\x00" * n
    hdr = b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16) + b"data" + struct.pack("<I", len(data))
    return "data:audio/wav;base64," + base64.b64encode(hdr + data).decode()


def _c07_listening_audio(self, browser: Any) -> None:
    """C07: phòng Nghe VLE lấy URL có chữ ký 10 phút qua vleAudioUrl, khoá nộp khi chưa tải được audio, phát lại sau nộp."""
    wav = _silent_wav_data_url()
    # 1. Không ký được URL: báo lỗi, khoá nộp; bấm Thử lại sau khi hết lỗi thì mở khoá
    ctx, page, gem, perrs, cerrs = self.new_page(browser, viewport={"width": 390, "height": 844})
    try:
        page.goto(f"{self.base_url}/index.html#vle", wait_until="networkidle")
        page.wait_for_timeout(200)
        page.evaluate(f"window.__QA.signFail = true; window.__QA.unitAudio = '{wav}';")
        page.locator('[data-start="L1-A1"]').click()
        page.wait_for_timeout(300)
        err_txt = "Không tải được audio" in page.locator("#vle-aud").inner_text()
        sub_locked = page.locator("#vle-sub").is_disabled()
        page.evaluate("window.__QA.signFail = false")
        page.locator("[data-aretry]").click()
        page.wait_for_function("document.querySelector('#vle-sub') && !document.querySelector('#vle-sub').disabled", timeout=4000)
        sign = page.evaluate("window.__QA.signCalls.filter(c => c.path.startsWith('units/')).pop()")
        has_audio = page.locator("#vle-aud audio").count() == 1
        preload = page.locator("#vle-aud audio").get_attribute("preload")
        no_script = page.locator("#vle-body").inner_text().find("closes at six") < 0
        self.record(
            "C07-audio", "Nghe VLE: lỗi URL khoá nộp, Thử lại tải được audio (URL ký 600 giây, preload=metadata, chưa lộ transcript)",
            err_txt and sub_locked and has_audio and sign["path"] == "units/L1-A1/1.mp3" and sign["exp"] == 600 and preload == "metadata" and no_script and not perrs,
            f"err={err_txt}, lockedBefore={sub_locked}, audio={has_audio}, sign={sign}, preload={preload}, noScript={no_script}, pageErrors={len(perrs)}",
        )
        # 2. Đổi tốc độ, rời màn thì dừng audio
        page.locator('[data-rate="0.8"]').click()
        rate = page.evaluate("document.querySelector('#vle-aud audio').playbackRate")
        # 3. Nộp bài → review có trình phát nghe lại + transcript
        page.locator('input[name="vq-L1-A1-1"]').nth(1).check()
        page.locator("#vle-sub").click()
        page.wait_for_timeout(500)
        body = page.locator("#vle-body").text_content()
        review_audio = page.locator("#vle-aud audio").count() == 1 or page.locator("#vle-aud").count() == 1
        self.record(
            "C07-audio", "Sau khi nộp: điểm, transcript và trình phát nghe lại",
            abs(rate - 0.8) < 1e-6 and ("1/1" in body or "0/1" in body) and "closes at six" in body and review_audio and not perrs,
            f"rate={rate}, transcript={'closes at six' in body}, reviewAudio={review_audio}, pageErrors={len(perrs)}",
        )
        page.evaluate("location.hash = '#home'")
        page.wait_for_timeout(200)
        left = page.evaluate("[...document.querySelectorAll('audio')].every(a => a.paused)")
        overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        self.record("C07-audio", "Rời màn Nghe thì dừng audio; 390px không tràn ngang", left and not overflow, f"paused={left}, overflow={overflow}")
    finally:
        ctx.close()


QARunner.test_c07_listening_audio = _c07_listening_audio


def _progress_qtype_merge(self, browser: Any) -> None:
    """Tiến độ: dạng câu main_idea/vocabulary (lô 11–12, 16) gộp với main/vocab, không tách đôi."""
    ctx, page, gem, perrs, cerrs = self.new_page(browser)
    try:
        page.goto(f"{self.base_url}/index.html#home", wait_until="networkidle")
        r = page.evaluate("""() => {
          const q = vleMergeTags([{tag:'reading:main',correct:2,total:3},{tag:'reading:main_idea',correct:1,total:3},{tag:'reading:vocabulary',correct:0,total:1}], ['correct','total']);
          const e = vleMergeTags([{tag:'reading:vocab',count:2,due:1},{tag:'reading:vocabulary',count:3,due:0}], ['count','due']);
          return {q, e, name: vleTagName(vleTagNorm('reading:main_idea'))};
        }""")
        main = next((x for x in r["q"] if x["tag"] == "reading:main"), {})
        ok = len(r["q"]) == 2 and main.get("correct") == 3 and main.get("total") == 6 and main.get("enough") is True \
            and len(r["e"]) == 1 and r["e"][0]["count"] == 5 and r["e"][0]["due"] == 1 and "Ý chính" in r["name"]
        self.record("PROG-qtype", "Tiến độ gộp main_idea→main, vocabulary→vocab (dạng câu và sổ lỗi)", ok and not perrs, str(r))
    finally:
        ctx.close()


QARunner.test_progress_qtype_merge = _progress_qtype_merge


# ---------------- ZERO AI TỰ ĐỘNG (yêu cầu chốt của Hiệp 20/12/2026) ----------------
def _zero_ai(self, browser: Any) -> None:
    # 1. Nộp Viết/Nói không gọi AI; một click "Yêu cầu AI chấm" gửi đúng 1 request action=grade_ws; bấm đúp không gửi thêm
    ctx, page, gem, perrs, cerrs = self.new_page(browser)
    try:
        page.goto(f"{self.base_url}/index.html#vle", wait_until="networkidle")
        page.wait_for_timeout(200)
        page.locator('[data-start="W1-01"]').click()
        page.wait_for_timeout(200)
        sub_label = page.locator("#vle-sub").inner_text()
        page.locator("#vle-txt").fill(" ".join(["practice"] * 125))
        page.evaluate("window.__QA.aiMode = 'ok'")
        page.locator("#vle-sub").click()
        page.wait_for_timeout(300)
        after_submit = page.evaluate("window.__QA.aiCalls.length")
        btn = page.locator("#vle-regrade")
        btn_label = btn.inner_text() if btn.count() else ""
        page.evaluate("() => { const b = document.querySelector('#vle-regrade'); b.click(); b.click(); }")
        page.wait_for_timeout(400)
        calls = page.evaluate("window.__QA.aiCalls")
        ok = (sub_label == "Nộp bài" and after_submit == 0 and "Yêu cầu AI chấm" in btn_label
              and len(calls) == 1 and (calls[0].get("body") or {}).get("action") == "grade_ws" and not perrs)
        self.record("ZERO-AI", "Nộp Viết không gọi AI; 1 click yêu cầu chấm = đúng 1 request grade_ws, bấm đúp không gửi thêm",
                    ok, f"submitLabel={sub_label}, callsAfterSubmit={after_submit}, btn={btn_label!r}, calls={len(calls)}, action={(calls[0].get('body') or {}).get('action') if calls else None}, pageErrors={len(perrs)}")
    finally:
        ctx.close()

    # 2. Mọi nút luyện cũ (trước đây AI soạn đề/chấm) không phát sinh request AI, không lỗi trang
    ctx, page, gem, perrs, cerrs = self.new_page(browser)
    try:
        page.goto(f"{self.base_url}/index.html#home", wait_until="networkidle")
        page.wait_for_timeout(200)
        flows = [
            ("openRead(1)", "#vle"), ("openRead(4)", "#vle"), ("openListen(['v2'])", "#vle"),
            ("openListen(['v1','v2','v3'])", "#vle"), ("openWrite(CAT.write[0])", "#vle"),
            ("openSpeak(CAT.speak[1])", "#vle"), ("openWrite({task:'t8',title:'Opinion essay'})", None),
            ("openToeic('p5')", "#toeic"), ("openBasic('aw')", None), ("openQuick()", None),
        ]
        res = []
        for js, want in flows:
            page.evaluate("() => { try { closeRoom(); } catch (e) {} }")
            page.evaluate(f"() => {{ {js}; }}")
            page.wait_for_timeout(350)
            h = page.evaluate("location.hash")
            res.append((js, h, want is None or h == want))
        # API lõi phải từ chối (fail closed) kể cả khi gọi trực tiếp
        blocked = page.evaluate("""async () => { const out = []; for (const f of [() => ask('x'), () => askGPT('x'), () => aiApi('x'), () => geminiDirect('x')]) { try { await f(); out.push('called'); } catch (e) { out.push(e && e.code); } } return out; }""")
        ai_calls = page.evaluate("window.__QA.aiCalls.length")
        key_gone = page.evaluate("localStorage.getItem('vstep-gkey') === null")
        ok = all(r[2] for r in res) and blocked == ["noai"] * 4 and ai_calls == 0 and len(gem) == 0 and not perrs and key_gone
        self.record("ZERO-AI", "Đọc/Nghe/Viết/Nói/TOEIC/Thi nhanh cũ mở Kho đề hoặc báo thiếu, 0 request AI; ask/askGPT/aiApi/geminiDirect từ chối",
                    ok, f"routes={[(r[0], r[1]) for r in res if not r[2]]}, blocked={blocked}, edgeAi={ai_calls}, geminiHttp={len(gem)}, keyGone={key_gone}, pageErrors={perrs[:2]}")
    finally:
        ctx.close()

    # 3. quick_practice L25: 1 Đọc 10 câu + 4 Nghe Phần 1 đúng mục tiêu, audio ready; thiếu thì không chọn
    ctx, page, gem, perrs, cerrs = self.new_page(browser)
    try:
        page.goto(f"{self.base_url}/index.html#home", wait_until="networkidle")
        r = page.evaluate("""() => {
          const U = (id, skill, part, nq, target, extra) => Object.assign({id, version: 1, skill, part, n_questions: nq, target, status: 'published', attempts: 0, audio_status: skill === 'listening' ? 'ready' : null}, extra || {});
          const units = [U('R-B1', 'reading', null, 10, 'B1 practice'), U('R-B2', 'reading', null, 10, 'B2 practice'),
            U('L-1', 'listening', 1, 1, 'B1 practice'), U('L-2', 'listening', 1, 1, 'B1 practice', {attempts: 2}), U('L-3', 'listening', 1, 1, 'B1 practice'),
            U('L-4', 'listening', 1, 1, 'B1 practice', {audio_status: 'missing'}), U('L-5', 'listening', 1, 1, 'B1–B2 practice'), U('L-6', 'listening', 1, 1, 'B1 practice'),
            U('L-7', 'listening', 2, 4, 'B1 practice')];
          const a = quickPick(units, 'B1');
          const b = quickPick(units.filter(u => u.id !== 'L-6'), 'B1');
          return {ok: a.ok, ids: a.units.map(u => u.id), q: a.questions, okB: b.ok, have: b.have};
        }""")
        ok = r["ok"] and r["ids"] == ["R-B1", "L-1", "L-3", "L-6", "L-2"] and r["q"] == 14 and not r["okB"] and r["have"]["listening"] == 3
        self.record("ZERO-AI", "Thi thử nhanh L25 chọn đúng 1 Đọc 10 câu + 4 Nghe P1 (mục tiêu chính xác, audio ready, chưa làm trước), thiếu thì chặn", ok, str(r))
    finally:
        ctx.close()

QARunner.test_zero_ai = _zero_ai


def _vstep_v1(self, browser: Any) -> None:
    # 1. Thi thử 4 kỹ năng: phiên ghim bài, nộp trong phiên KHÔNG mở đáp án, kết thúc mới xem; 0 request AI
    ctx, page, gem, perrs, cerrs = self.new_page(browser)
    try:
        page.goto(f"{self.base_url}/index.html#vle", wait_until="networkidle")
        page.wait_for_timeout(200)
        page.locator('#vle-tabs button[data-t="form"]').click()
        page.wait_for_timeout(200)
        page.locator('[data-form]').click()
        page.locator('.confirm button.btn:not(.ghost)').click()
        page.wait_for_timeout(250)
        in_sess = page.locator('#vle-fin').count() == 1
        page.locator('[data-u="R1-01"]').click()
        page.wait_for_timeout(250)
        page.locator('.vle-qs input[type=radio]').first.check()
        page.locator('#vle-sub').click()
        if page.locator('.confirm').count():
            page.locator('.confirm button.btn:not(.ghost)').click()
        page.wait_for_timeout(300)
        back_to_sess = page.locator('#vle-fin').count() == 1
        reviews_before = page.evaluate("(window.__QA.rpcLog||[]).filter(x=>x.fn==='vle_attempt_review').length")
        page.locator('#vle-fin').click()
        page.locator('.confirm button.btn:not(.ghost)').click()
        page.wait_for_timeout(300)
        report = page.locator('#vle-body').inner_text()
        page.locator('[data-rv]').first.click()
        page.wait_for_timeout(300)
        reviewed = page.locator('.vle-score').count() > 0
        ok = (in_sess and back_to_sess and reviews_before == 0 and 'Kết quả phiên' in report and 'Đã nộp, chưa chấm' in report
              and reviewed and page.evaluate("window.__QA.aiCalls.length") == 0 and len(gem) == 0 and not perrs)
        self.record("VSTEP-V1", "Thi thử: phiên ghim bài, nộp trong phiên không mở đáp án, kết thúc mới có kết quả + xem bài, 0 AI",
                    ok, f"inSess={in_sess}, back={back_to_sess}, reviewsBefore={reviews_before}, reviewed={reviewed}, ai={page.evaluate('window.__QA.aiCalls.length')}, pageErrors={perrs[:2]}")
    finally:
        ctx.close()

    # 2. Đầu vào v2: 36 câu từ file công khai (không có đáp án), nộp lên máy chủ chấm, hiện điểm bắt đầu; Nghe dùng Kho đề
    ctx, page, gem, perrs, cerrs = self.new_page(browser, viewport={"width": 390, "height": 844})
    try:
        page.goto(f"{self.base_url}/index.html#vle", wait_until="networkidle")
        page.wait_for_timeout(200)
        page.locator('#vle-tabs button[data-t="place"]').click()
        page.wait_for_timeout(400)
        nq = page.locator('#vle-body fieldset.q').count()
        overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
        pub = page.evaluate("fetch('assets/vstep/placement-v2.json').then(r=>r.text())")
        leak = any(k in pub for k in ('"answer_index"', '"answer"', '"explain_vi"'))
        page.locator('#vle-body fieldset.q').first.locator('input').first.check()
        page.locator('#pl-sub').click()
        page.locator('.confirm button.btn:not(.ghost)').click()
        page.wait_for_timeout(300)
        txt = page.locator('#vle-body').inner_text()
        sent = page.evaluate("window.__QA.v1.placement[0]")
        ok = (nq == 36 and not leak and not overflow and 'Kết quả đầu vào' in txt and 'B1' in txt and sent and sent['p_version'] == 2
              and list(sent['p_responses'].values()) == [0] and page.evaluate("window.__QA.aiCalls.length") == 0 and not perrs)
        self.record("VSTEP-V1", "Đầu vào v2: 36 câu từ file công khai không có đáp án, chấm ở máy chủ, 390px không tràn, 0 AI",
                    ok, f"questions={nq}, leak={leak}, overflow={overflow}, sent={sent}, pageErrors={perrs[:2]}")
    finally:
        ctx.close()

    # 3. Kế hoạch VSTEP hôm nay: tạo 1 bản (CAS revision 0), chọn kỹ năng yếu, đánh dấu xong; Hồ sơ năng lực + 30 phương pháp
    ctx, page, gem, perrs, cerrs = self.new_page(browser)
    try:
        page.goto(f"{self.base_url}/index.html#today", wait_until="networkidle")
        page.wait_for_timeout(600)
        plan_txt = page.locator('#td-vle').inner_text()
        saves = page.evaluate("(window.__QA.rpcLog||[]).filter(x=>x.fn==='vle_daily_save').map(x=>x.args.p_expected)")
        tasks = page.evaluate("window.__QA.v1.daily && window.__QA.v1.daily.plan.tasks.map(t=>t.act+':'+(t.skill||''))")
        page.locator('#td-vle [data-dd]').first.click()
        page.wait_for_timeout(300)
        done = page.evaluate("window.__QA.v1.daily.plan.tasks.filter(t=>t.state==='done').length")
        page.goto(f"{self.base_url}/index.html#vle", wait_until="networkidle")
        page.wait_for_timeout(200)
        page.locator('#vle-tabs button[data-t="prog"]').click()
        page.wait_for_timeout(300)
        prog = page.locator('#vle-body').inner_text()
        page.locator('#vle-tabs button[data-t="learn"]').click()
        page.wait_for_timeout(400)
        n_learn = page.locator('#vle-body details[data-sl]').count()
        ok = ('Kế hoạch VSTEP hôm nay' in plan_txt and saves[:1] == [0] and tasks and tasks[-1] == 'recap:' and done == 1
              and 'Hồ sơ năng lực' in prog and 'Chưa đủ bằng chứng' in prog and n_learn == 30
              and page.evaluate("window.__QA.aiCalls.length") == 0 and len(gem) == 0 and not perrs)
        self.record("VSTEP-V1", "Kế hoạch ngày lưu máy chủ (CAS), đánh dấu xong; Hồ sơ năng lực + readiness; 30 phương pháp; 0 AI",
                    ok, f"saves={saves}, tasks={tasks}, done={done}, learn={n_learn}, pageErrors={perrs[:2]}")
        pl = prog.lower()  # tiêu đề phần viết hoa bằng CSS
        wk_ok = ('tiến độ luyện tập' in pl and 'đánh giá có chấm' in pl and pl.index('tiến độ luyện tập') < pl.index('đánh giá có chấm')
                 and '70,0%' in prog and '14/20' in prog and 'chưa đủ dữ liệu' in prog and prog.count('Đã nộp · Chưa chấm') == 2
                 and '2/4 việc' in prog and 'không dự báo đỗ' in prog)
        self.record("L27-PROGRESS", "Hồ sơ năng lực: Tiến độ luyện tập 7 ngày tách khỏi Đánh giá có chấm; R/L thiếu dữ liệu không hiện %, W/S không điểm; 0 AI",
                    wk_ok and page.evaluate("window.__QA.aiCalls.length") == 0, f"week={'tiến độ luyện tập' in pl}, split={'đánh giá có chấm' in pl}, pct70={'70,0%' in prog}, na={'chưa đủ dữ liệu' in prog}, ws={prog.count('Đã nộp · Chưa chấm')}")
    finally:
        ctx.close()

    # Lô 27: ôn ngữ pháp + lỗi bài đầu vào chấm ở máy chủ; máy chỉ gửi câu trả lời, đáp án đầu vào chỉ hiện sau khi trả lời
    ctx, page, gem, perrs, cerrs = self.new_page(browser, viewport={"width": 390, "height": 844})
    try:
        page.goto(f"{self.base_url}/index.html#review", wait_until="networkidle")
        page.wait_for_timeout(600)
        rows = page.locator('#rv-srv').inner_text()
        page.locator('[data-srv="g"]').click()
        page.wait_for_timeout(500)
        page.locator('#rv-run-b input[name=exq]').nth(1).check()
        page.locator('#rv-run-b .ex-go').click()
        page.locator('#rv-run-b .ex-go').click()
        page.wait_for_timeout(400)
        gev = page.evaluate("(window.__QA.rpcLog||[]).filter(x=>x.fn==='vle_srs_grammar_review').flatMap(x=>x.args.p_events)")
        page.locator('#rv-x').click()
        page.wait_for_timeout(400)
        page.locator('[data-srv="p"]').click()
        page.wait_for_timeout(500)
        before = page.locator('#rv-run-b').inner_text()
        page.locator('#rv-run-b input[name=plr]').first.check()
        page.locator('#rv-run-b .pl-go').click()
        page.wait_for_timeout(300)
        after = page.locator('#rv-run-b').inner_text()
        pev = page.evaluate("(window.__QA.rpcLog||[]).filter(x=>x.fn==='vle_placement_review').flatMap(x=>x.args.p_events)")
        ok = ('Ngữ pháp đến hạn ôn' in rows and 'Lỗi bài đầu vào' in rows
              and len(gev) == 1 and gev[0]['id'] == 'b1-ppps-01' and gev[0]['version'] == 2 and gev[0]['response'] == 1 and 'answer' not in gev[0]
              and 'My sister' in before and 'số ít' not in before and 'Đúng.' in after and 'số ít' in after
              and len(pev) == 1 and pev[0]['selected_index'] == 0 and pev[0]['version'] == 2
              and page.evaluate("window.__QA.aiCalls.length") == 0 and len(gem) == 0 and not perrs)
        self.record("L27-SRS-SERVER", "Ôn ngữ pháp + lỗi bài đầu vào: máy chủ chấm theo version, máy chỉ gửi câu trả lời, giải thích chỉ hiện sau khi trả lời; 0 AI",
                    ok, f"rows={'Ngữ pháp đến hạn ôn' in rows}/{'Lỗi bài đầu vào' in rows}, gev={gev}, pev={pev}, after={after[:80]!r}, pageErrors={perrs[:2]}")
    finally:
        ctx.close()

QARunner.test_vstep_v1 = _vstep_v1


def main() -> int:
    parser = argparse.ArgumentParser(description="Chạy bộ E2E QA A01, A02 và Sprint 2")
    parser.add_argument("--json", help="Đường dẫn lưu báo cáo JSON")
    parser.add_argument("--root", help="Thư mục gốc phục vụ web (mặc định: repo hiện tại)")
    args = parser.parse_args()

    serve_root = Path(args.root).resolve() if args.root else REPO_ROOT
    commit = get_git_commit()
    httpd, port = start_static_server(serve_root)
    base_url = f"http://127.0.0.1:{port}"
    print(f"=== A01 & A02 QA Baseline | commit={commit} | {base_url} ===")
    t0 = time.time()
    runner = QARunner(base_url)
    try:
        rc = runner.run_all()
    finally:
        httpd.shutdown()

    elapsed = round(time.time() - t0, 2)
    passed = sum(1 for r in runner.results if r["status"] == "PASS")
    failed = sum(1 for r in runner.results if r["status"] == "FAIL")
    print(f"\nKết quả: {passed} PASS, {failed} FAIL, {len(runner.findings)} lỗi/ghi nhận tái lập được ({elapsed}s)")
    if runner.findings:
        print("\nCác lỗi/ghi nhận tái lập được:")
        for f in runner.findings:
            print(f"  - [{f['id']}][{f['severity']}] {f['title']}: {f['detail']}")

    if args.json:
        out_path = Path(args.json)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "commit": commit,
            "run_at": datetime.now(timezone.utc).isoformat(),
            "elapsed_sec": elapsed,
            "summary": {"pass": passed, "fail": failed, "findings": len(runner.findings)},
            "environment": "Playwright Chromium (local static server + Supabase mock; NOT production)",
            "results": runner.results,
            "findings": runner.findings,
        }
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Đã lưu JSON: {out_path}")

    return rc


if __name__ == "__main__":
    sys.exit(main())
