"""Aram's model: one function, ask(system, text, images) -> dict (the model answers with one JSON object).

Backends, chosen by ARAM_MODEL_BACKEND or found automatically:
  api   the Claude API through the official SDK (`pip install anthropic`; credentials from ANTHROPIC_API_KEY
        or an `ant auth login` profile). This is the one a deployed Zarg uses: no Claude Code needed.
  cli   `claude -p` headless, for a machine that has Claude Code signed in but no API credentials.
  fake  a Python function set with set_fake() (tests, or answers written in advance with `--answers`). If it raises
        NoAnswer for a purpose, that request goes to the real backend: e.g. an operator's authored design, judged by
        fresh reviewers. CALLS records which backend really answered each request.
  handoff  each request is written to $ARAM_HANDOFF_DIR/req-<n>-<purpose>.json and the answer is awaited in
        ans-<n>-<purpose>.json: another model process answers (used on 9 Dec 2026, when this Mac had no API
        credentials and the terminal's Claude sign-in had expired).
"""
import base64, json, os, subprocess, shutil, time

MODEL = os.environ.get('ARAM_MODEL', 'claude-opus-5-5')
_fake = None
CALLS = []   # what really ran: (backend, purpose)


class NoAnswer(LookupError):
    pass


def set_fake(fn):
    global _fake
    _fake = fn


def backend(real=False):
    b = os.environ.get('ARAM_MODEL_BACKEND')
    if b: return b
    if _fake and not real: return 'fake'
    if os.environ.get('ANTHROPIC_API_KEY') or os.environ.get('ANTHROPIC_AUTH_TOKEN'): return 'api'
    if shutil.which('claude'): return 'cli'
    raise RuntimeError('No model backend: set ANTHROPIC_API_KEY (or run `ant auth login`), or install Claude Code for the cli backend.')


def _json(text):
    a, z = text.find('{'), text.rfind('}')
    if a < 0 or z < 0: raise ValueError('no JSON object in the answer: ' + text[:200])
    return json.loads(text[a:z + 1])


def _api(system, text, images, max_tokens):
    import anthropic
    client = anthropic.Anthropic()
    content = []
    for path in images:
        mt = 'image/png' if path.lower().endswith('.png') else 'image/jpeg'
        content.append({'type': 'image', 'source': {'type': 'base64', 'media_type': mt, 'data': base64.standard_b64encode(open(path, 'rb').read()).decode()}})
    content.append({'type': 'text', 'text': text})
    try:
        r = client.messages.create(model=MODEL, max_tokens=max_tokens, system=system, messages=[{'role': 'user', 'content': content}])
    except anthropic.RateLimitError as e:
        raise RuntimeError('Claude API: rate limited after retries') from e
    except anthropic.APIStatusError as e:
        raise RuntimeError(f'Claude API error {e.status_code}: {e.message}') from e
    except anthropic.APIConnectionError as e:
        raise RuntimeError('Claude API: network error') from e
    if r.stop_reason == 'refusal': raise RuntimeError('Claude API: the request was refused')
    if r.stop_reason == 'max_tokens': raise RuntimeError('Claude API: answer cut at max_tokens')
    return ''.join(b.text for b in r.content if b.type == 'text')


def _cli(system, text, images, cwd):
    if images:
        text += '\n\nLook at these image files with the Read tool before answering:\n' + '\n'.join(images)
    cmd = ['claude', '-p', '--system-prompt', system, '--output-format', 'json', '--tools', 'Read', '--allowedTools', 'Read',
           '--disable-slash-commands', '--strict-mcp-config', '--model', os.environ.get('ARAM_CLI_MODEL', 'opus')]
    r = subprocess.run(cmd, input=text, capture_output=True, text=True, cwd=cwd, timeout=900)
    if r.returncode: raise RuntimeError('claude -p failed: ' + (r.stderr or r.stdout)[:400])
    return json.loads(r.stdout)['result']


def ask(system, text, images=(), max_tokens=16000, purpose='', cwd=None):
    b = backend()
    images = [os.path.abspath(i) for i in images]
    tail = '\n\nAnswer with ONE JSON object and nothing else.'
    if b == 'fake':
        try:
            out = _fake(purpose, system, text, images); CALLS.append((b, purpose)); return out
        except NoAnswer:
            b = backend(real=True)
    CALLS.append((b, purpose))
    if b == 'handoff':
        d = os.environ['ARAM_HANDOFF_DIR']; n = len(os.listdir(d)) // 2 + 1; req, ans = f'{d}/req-{n:02d}-{purpose}.json', f'{d}/ans-{n:02d}-{purpose}.json'
        open(ans, 'w').close()
        with open(req, 'w', encoding='utf-8') as f: json.dump({'system': system, 'text': text + tail, 'images': images, 'write_answer_to': ans}, f, ensure_ascii=False, indent=1)
        for _ in range(900):
            time.sleep(2)
            if os.path.getsize(ans): time.sleep(1); return _json(open(ans, encoding='utf-8').read())
        raise RuntimeError('handoff: no answer for ' + req)
    for attempt in (1, 2):
        out = _api(system, text + tail, images, max_tokens) if b == 'api' else _cli(system, text + tail, images, cwd)
        try: return _json(out)
        except ValueError:
            if attempt == 2: raise
            tail = '\n\nYour last answer was not valid JSON. Answer with ONE valid JSON object and nothing else.'
