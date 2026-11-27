import http from 'k6/http';
import { Counter, Trend } from 'k6/metrics';

const matrix = JSON.parse(open('./matrix.json'));
const development = JSON.parse(open('../evaluation/datasets/development.json'));

function selectedInteger(name, allowed) {
  const raw = __ENV[name];
  const number = Number(raw);
  if (!raw || !Number.isInteger(number) || !allowed.includes(number)) {
    throw new Error(`${name} must be one of ${allowed.join(', ')}`);
  }
  return number;
}

const replicas = selectedInteger('CDKE_REPLICAS', matrix.api_replicas);
const concurrency = selectedInteger('CDKE_CONCURRENCY', matrix.concurrent_requests);
const phase = __ENV.CDKE_PHASE;
if (phase !== 'warmup' && phase !== 'measure') {
  throw new Error('CDKE_PHASE must be warmup or measure');
}
const runId = __ENV.CDKE_RUN_ID;
if (!runId || !/^[a-z0-9-]+$/.test(runId)) {
  throw new Error('CDKE_RUN_ID must contain lowercase letters, digits or hyphens');
}
if (__ENV.CDKE_PROXY_URL !== matrix.proxy_url) {
  throw new Error('CDKE_PROXY_URL must identify the single isolated Compose proxy');
}
const question = development.find((row) => row.id === matrix.request.question_id && row.answerable);
if (!question) {
  throw new Error('The selected load question must be answerable and present in development.json');
}
if (matrix.request.evaluation_mode !== true || matrix.request.corpus_version !== 'v1') {
  throw new Error('Load checks require frozen evaluation mode and the indexed v1 corpus');
}

export const options = {
  scenarios: {
    local_requests: {
      executor: 'per-vu-iterations',
      vus: concurrency,
      iterations: phase === 'warmup' ? matrix.warmup_iterations_per_vu
        : matrix.measured_iterations_per_vu,
      maxDuration: matrix.max_duration,
    },
  },
  tags: { api_replicas: String(replicas), concurrency: String(concurrency), phase, run_id: runId },
};

const requests = new Counter('cdke_load_requests');
const latency = new Trend('cdke_load_latency_ms', true);

function upstreamTag(headers) {
  const pair = Object.entries(headers || {}).find(
    ([name]) => name.toLowerCase() === 'x-cdke-upstream',
  );
  const value = pair && pair[1];
  return typeof value === 'string' && /^[A-Za-z0-9.:-]{1,64}$/.test(value)
    ? value : 'unknown';
}

function classifyOutcome(response) {
  if (response.status === 0) return 'transport_error';
  if (typeof response.body !== 'string') return 'no_body';
  let body;
  try {
    body = JSON.parse(response.body);
  } catch (_) {
    return 'invalid_json';
  }
  if (body && ['answered', 'abstained', 'unresolved_gap'].includes(body.outcome)) {
    return body.outcome;
  }
  const code = body && body.error && body.error.code;
  const knownErrors = [
    'api_capacity_full', 'inference_queue_full', 'inference_queue_timeout',
    'backend_unavailable', 'invalid_model_output', 'invalid_request_id',
  ];
  return knownErrors.includes(code) ? code : 'unclassified';
}

export default function () {
  const requestId = `load-${runId}-${phase}-${replicas}-${concurrency}-${__VU}-${__ITER}`;
  const response = http.post(`${matrix.proxy_url}/predict`, JSON.stringify({
    question: question.question,
    corpus_version: matrix.request.corpus_version,
    model: matrix.request.model,
    evaluation_mode: matrix.request.evaluation_mode,
  }), {
    headers: { 'Content-Type': 'application/json', 'X-Request-ID': requestId },
    timeout: matrix.request_timeout,
    tags: { question_id: matrix.request.question_id },
  });
  const status = String(response.status);
  const outcome = classifyOutcome(response);
  const upstream = upstreamTag(response.headers);
  const tags = { status, outcome, upstream };
  requests.add(1, tags);
  const duration = response.timings && Number.isFinite(response.timings.duration)
    ? response.timings.duration : null;
  if (duration !== null) {
    latency.add(duration, tags);
  }
  console.log(JSON.stringify({
    request_id: requestId,
    status: response.status,
    outcome,
    upstream,
    duration_ms: duration,
  }));
}
