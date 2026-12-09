#!/usr/bin/env python3
"""Aram's weekly flow: three specialists, one chain that can be followed for every post.

  brand -> week -> approved plan version -> post -> architect brief -> final picture and its checks

  WEEKLY PLANNER   skills/aram-planner/SKILL.md      plan_week(), replan_post()
  POST ARCHITECT   skills/aram-architect/SKILL.md    make_briefs()
  ART DIRECTOR     skills/aram-art-director/SKILL.md build_post()

Commands (from the repo root, with illustrations/.venv-trace/bin/python):
  python kit/aram_flow.py run-sunday [--now 2026-12-13T10:05] [--brand ket] [--answers file.json]
  python kit/aram_flow.py update update.json [--answers file.json]      # one Telegram-style update ('-' = stdin)
  python kit/aram_flow.py briefs <brand> <week> [--answers file.json]
  python kit/aram_flow.py build <brand> <week> <post-id> [--answers file.json]
  python kit/aram_flow.py show <brand> <week>

State: brands/<brand>/flow/<week>/state.json (week = the Monday, e.g. 2026-12-14), the dry outbox beside it (outbox.json),
the briefs in briefs/, Aram's internal notes in notes.md. Enrolled brands, timezones and the Sunday hour: brands/flow.json.

Nothing leaves this machine. Every outgoing message is written to the dry outbox; publishing is not connected at all.
`--answers` loads model answers written in advance (purpose -> list of answers, used in order) through aram_model's fake
backend: used when no model credentials exist, and every use is recorded in the state as `authored answers`.
"""
import argparse, copy, datetime as dt, fcntl, glob, hashlib, json, os, re, shutil, subprocess, sys
from zoneinfo import ZoneInfo

L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, L + 'kit')
import aram_model
import new_post
import workflow_gate
import workflow_review

CONFIG = L + 'brands/flow.json'
STATE_ROOT = L + 'brands/'          # tests point this at a temporary folder
PY = sys.executable
FORMATS = ('picture', 'carousel', 'simple')
MAX_FIXES = 2
DAYS_HY = ['Երկուշաբթի', 'Երեքշաբթի', 'Չորեքշաբթի', 'Հինգշաբթի', 'Ուրբաթ', 'Շաբաթ', 'Կիրակի']
MONTHS_HY = ['հունվարի', 'փետրվարի', 'մարտի', 'ապրիլի', 'մայիսի', 'հունիսի', 'հուլիսի', 'օգոստոսի', 'սեպտեմբերի', 'հոկտեմբերի', 'նոյեմբերի', 'դեկտեմբերի']
FORMAT_HY = {'picture': 'Նկար', 'carousel': 'Կարուսել (3 էջ)', 'simple': 'Պարզ փոստ՝ առանց նկարի'}
ORDINALS = {'առաջին': 1, 'երկրորդ': 2, 'երրորդ': 3, 'չորրորդ': 4, 'հինգերորդ': 5, 'վեցերորդ': 6, 'յոթերորդ': 7}
ANSWERS = None                      # set when --answers is used: recorded in every state it touches
PLAN_FIELDS = ('day', 'format', 'audience', 'goal', 'idea', 'question', 'promise', 'angle', 'topic', 'headline_draft', 'materials')
RULES = new_post.RULES


# ---------------------------------------------------------------- small tools

def read(path, limit=8000): return new_post.read(path, limit)


def now_iso(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')


def rev_of(post):
    keep = {k: post.get(k) for k in PLAN_FIELDS + ('unconfirmed',)}
    return hashlib.sha1(json.dumps(keep, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:8]


def config(path=None):
    return json.load(open(path or CONFIG, encoding='utf-8'))


def brand_conf(cfg, brand):
    c = dict(cfg.get('defaults', {})); c.update(cfg['brands'].get(brand, {}))
    return c


def wdir(brand, week): return f'{STATE_ROOT}{brand}/flow/{week}/'


def load(brand, week):
    p = wdir(brand, week) + 'state.json'
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def save(st):
    d = wdir(st['brand'], st['week']); os.makedirs(d, exist_ok=True)
    for name, obj in (('state.json', st), ('outbox.json', {'dry_run': True, 'note': 'Nothing here was sent. A real sender must deliver these.', 'messages': st['outbox']})):
        tmp = d + name + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f: json.dump(obj, f, ensure_ascii=False, indent=1)
        os.replace(tmp, d + name)
    notes(st)


class Lock:
    """One brand-week is changed by one process at a time (a webhook and the Sunday run may meet)."""
    def __init__(self, brand, week): self.p = wdir(brand, week) + '.lock'
    def __enter__(self):
        os.makedirs(os.path.dirname(self.p), exist_ok=True); self.f = open(self.p, 'w'); fcntl.flock(self.f, fcntl.LOCK_EX); return self
    def __exit__(self, *a): fcntl.flock(self.f, fcntl.LOCK_UN); self.f.close()


def log(st, event, **kw): st['log'].append(dict(at=now_iso(), event=event, **kw))


def send(st, key, req, **meta):
    """The dry outbox. A key is sent once, ever: a re-run, a double click or a retry cannot send it twice."""
    if any(m['key'] == key for m in st['outbox']): return None
    m = dict(id=f'dry-{len(st["outbox"]) + 1}', key=key, at=now_iso(), sent=False, request=req, **meta)
    st['outbox'].append(m)
    return m


def version(st, v): return next(x for x in st['versions'] if x['v'] == v)


def latest(st): return st['versions'][-1]['v'] if st['versions'] else 0


def use_answers(path):
    """Answers written in advance by a model (here: the session's own model), consumed in order per purpose."""
    if not path: return None
    queue = json.load(open(path, encoding='utf-8'))
    def fake(purpose, system, text, images):
        if not queue.get(purpose): raise RuntimeError(f'authored answers: none left for "{purpose}" in {path}')
        return queue[purpose].pop(0)
    aram_model.set_fake(fake)
    global ANSWERS; ANSWERS = 'authored answers, ' + os.path.relpath(os.path.abspath(path), L)
    return ANSWERS


# ---------------------------------------------------------------- meaning: is a proposal new?

STOP = set('և ու որ է են ես եք ենք էր մի այս այդ էլ թե իսկ կամ բայց մեր ձեր քո իմ նա իր հետ համար մեջ վրա the a an of and to in for is are'.split())


def stems(s):
    s = re.sub(r'[՞՛՜]', '', str(s or '').lower())            # marks that sit inside an Armenian word
    s = re.sub(r'[։,.!?«»"“”:;()\[\]\-–—|*/·…՝]', ' ', s)
    return {w[:4] for w in s.split() if len(w) > 2 and w not in STOP}


def sim(a, b):
    a, b = stems(a), stems(b)
    return len(a & b) / len(a | b) if a and b else 0.0


def repeat_of(new, old):
    """Why `new` repeats `old` in MEANING, or None. The same business fact answering a new question is not a repeat."""
    q, p = sim(new.get('question'), old.get('question')), sim(new.get('promise'), old.get('promise'))
    if q >= 0.5 and p >= 0.3: return f'same audience question ({q:.2f}) and same promise ({p:.2f})'
    if old.get('topic') and new.get('topic') == old.get('topic') and new.get('angle') == old.get('angle') and p >= 0.3:
        return f'same topic "{new.get("topic")}", same angle "{new.get("angle")}", same promise ({p:.2f})'
    h = sim(new.get('headline_draft'), old.get('headline') or old.get('headline_draft'))
    if h >= 0.6: return f'same headline ({h:.2f})'
    return None


def md_plan_items(path, label):
    """The old Markdown plans (docs/plans/<skill>-plan.md, first run): one item per '## Post N, <day>: <format>'."""
    text, out = read(path, 60000), []
    for m in re.finditer(r'^## Post (\d+), ([^:\n]+): (\w+)\s*\n+\*\*«(.+?)»\*\*\s*\n+(.+?)(?=\n\*\*Why|\n## |\Z)', text, re.M | re.S):
        body = ' '.join(m.group(5).split())
        out.append({'source': f'{label} post {m.group(1)} ({m.group(2)})', 'format': m.group(3), 'headline': m.group(4),
                    'question': m.group(4), 'promise': ' '.join([m.group(4)] + re.findall(r'«([^»]{6,})»', body)), 'text': body[:400]})
    return out


def history(brand, cfg, week):
    """Every earlier idea of this brand: old Markdown plan, built weeks, 'New post' runs, earlier flow weeks, rejected ideas."""
    c = brand_conf(cfg, brand); items = []
    if c.get('plan_md'): items += md_plan_items(os.path.join(L, c['plan_md']), os.path.basename(c['plan_md']))
    for f in sorted(glob.glob(L + f'brands/{brand}/weeks/*.json')):
        if re.search(r'/(new|flow|trial)-', f): continue
        try: posts = json.load(open(f, encoding='utf-8'))['posts']
        except (ValueError, KeyError): continue
        for p in posts:
            if p.get('head'):
                items.append({'source': f'built week {os.path.basename(f)[:-5]}, {p.get("name")}', 'headline': re.sub(r'[*|]', ' ', p['head']), 'question': re.sub(r'[*|]', ' ', p['head']), 'promise': re.sub(r'[*|]', ' ', ' '.join(str(p.get(k, '')) for k in ('head', 'sub', 'note'))), 'text': p.get('plan', '')})
    for f in sorted(glob.glob(L + f'brands/{brand}/new/*/run.json')):
        r = json.load(open(f, encoding='utf-8'))
        if r.get('headline'): items.append({'source': f'new post {r.get("run")}', 'headline': r['headline'], 'question': r.get('topic', ''), 'promise': r.get('topic', '')})
    rejected = []
    for f in sorted(glob.glob(f'{STATE_ROOT}{brand}/flow/*/state.json')):
        st = json.load(open(f, encoding='utf-8'))
        if st['week'] == week: rejected += st.get('rejected', []); continue
        if st.get('approved'):
            for p in version(st, st['approved'])['posts']: items.append(dict(p, source=f'flow week {st["week"]} v{st["approved"]} {p["id"]}'))
        rejected += st.get('rejected', [])
    return items, rejected


# ---------------------------------------------------------------- WEEKLY PLANNER

def week_of(now_local):
    """The Monday after this Sunday."""
    return (now_local.date() + dt.timedelta(days=7 - now_local.weekday())).isoformat()


def due(now, c):
    """(is the Sunday run due for this brand now, its local time)."""
    local = now.astimezone(ZoneInfo(c.get('tz', 'Asia/Yerevan')))
    return local.weekday() == 6 and local.hour >= int(c.get('sunday_hour', 10)), local


def planner_material(brand, cfg, week):
    c = brand_conf(cfg, brand); ctx = new_post.context(brand)
    items, rejected = history(brand, cfg, week)
    rules = ''.join(f'\n--- {os.path.basename(p)} ---\n' + read(p, 2500) for p in sorted(glob.glob(L + 'docs/owner-rules/*.md')) if re.search(r'client_weekly|two_second|no_repeated|send_only', p))
    results = read(L + c['research_md'], 5000) if c.get('research_md') else '(no results recorded)'
    return c, ctx, items, rejected, rules, results


def planner_prompt(brand, cfg, week):
    c, ctx, items, rejected, rules, results = planner_material(brand, cfg, week)
    mon = dt.date.fromisoformat(week)
    days = ', '.join(f'{(mon + dt.timedelta(d)).isoformat()} {DAYS_HY[d]}' for d in range(7))
    system = 'You are Aram\'s WEEKLY PLANNER.\n' + RULES + '\n\n' + read(L + 'skills/aram-planner/SKILL.md', 20000)
    text = (f'{new_post.brand_text(ctx)}\n\nWEEK to plan: {week} (Monday) to Sunday. Days: {days}. Brand timezone {c.get("tz")}.\n'
            f'Posting frequency and formats (approved, keep exactly): {len(c["formats"])} posts: {", ".join(c["formats"])}.\n\n'
            f'EARLIER IDEAS of this brand (compare each proposal by topic, audience question, promise and angle):\n{json.dumps(items, ensure_ascii=False)}\n\n'
            f'REJECTED IDEAS (never propose again):\n{json.dumps(rejected, ensure_ascii=False)}\n\nOWNER RULES:\n{rules}\n\nRESULTS (measured):\n{results}\n\n'
            'Return {"posts": [{"day": "YYYY-MM-DD", "format", "audience", "goal", "idea", "question", "promise", "angle", "topic", "headline_draft", '
            '"materials": [{"kind": "photo|fact|text", "need", "have"}], "unconfirmed": [{"what", "why"}], "differs_from": [{"earlier", "how"}]}]}.')
    return system, text, items, rejected, ctx


def plan_problems(posts, items, rejected, c, week, ctx, keep=()):
    """Mechanical checks of a plan. `keep` = ids of posts that are not being changed (not re-judged)."""
    bad = []
    mon = dt.date.fromisoformat(week); days = {(mon + dt.timedelta(d)).isoformat() for d in range(7)}
    if sorted(p.get('format') for p in posts) != sorted(c['formats']): bad.append(f'formats must be exactly {c["formats"]}, got {[p.get("format") for p in posts]}')
    corpus = ctx['facts'] + ctx['plan'] + json.dumps(ctx['b'], ensure_ascii=False)
    for i, p in enumerate(posts):
        pid = p.get('id') or f'post {i + 1}'
        if p.get('id') in keep: continue
        miss = [k for k in PLAN_FIELDS + ('differs_from',) if not p.get(k)]
        if miss: bad.append(f'{pid}: missing {miss}')
        if p.get('day') not in days: bad.append(f'{pid}: day {p.get("day")} is outside the week {week}')
        for old in items + [dict(r['post'], source=f'rejected ({r["why"]})') for r in rejected]:
            why = repeat_of(p, old)
            if why: bad.append(f'{pid} repeats {old.get("source")}: {why}. Find a new question or a new promise, not new words.')
        for q in posts[:i]:
            why = repeat_of(p, q)
            if why: bad.append(f'{pid} repeats {q.get("id")} of this same plan: {why}')
        loose = ' '.join(str(p.get(k, '')) for k in ('idea', 'headline_draft', 'promise'))
        unconf = json.dumps(p.get('unconfirmed', []), ensure_ascii=False)
        for n in re.findall(r'\d[\d:.,]*', loose):
            if n not in corpus and n not in unconf: bad.append(f'{pid}: "{n}" is not in the brand facts; mark it in `unconfirmed` or drop it')
    return bad


def ask_plan(system, text, check, purpose, images=None):
    """Ask, check mechanically, ask again with the problems (twice at most)."""
    ans, probs = None, []
    for attempt in range(3):
        ans = aram_model.ask(system, text if attempt == 0 else text + '\n\nYOUR LAST ANSWER HAD THESE PROBLEMS, fix every one:\n- ' + '\n- '.join(probs) + '\n\nYour last answer:\n' + json.dumps(ans, ensure_ascii=False),
                             images=images or (), purpose=purpose if attempt == 0 else purpose + '-fix', cwd=L)
        probs = check(ans)
        if not probs: return ans, []
    return ans, probs


def number(posts):
    posts = sorted(posts, key=lambda p: p['day'])
    for i, p in enumerate(posts, 1):
        p['id'] = f'p{i}'; p['rev'] = rev_of(p)
    return posts


def plan_week(brand, week, cfg, now_local):
    system, text, items, rejected, ctx = planner_prompt(brand, cfg, week); c = brand_conf(cfg, brand)
    ans, probs = ask_plan(system, text, lambda a: plan_problems(a.get('posts', []), items, rejected, c, week, ctx), 'plan')
    return number(ans.get('posts', [])), probs, len(items)


def date_hy(day):
    d = dt.date.fromisoformat(day); return f'{DAYS_HY[d.weekday()]}, {d.day} {MONTHS_HY[d.month - 1]}'


def plan_message(st, v, name):
    """The short version the brand reads: day, format, headline, the idea, what must be confirmed."""
    ver = version(st, v); mon = dt.date.fromisoformat(st['week']); sun = mon + dt.timedelta(6)
    span = f'{mon.day}–{sun.day} {MONTHS_HY[sun.month - 1]}' if mon.month == sun.month else f'{mon.day} {MONTHS_HY[mon.month - 1]} – {sun.day} {MONTHS_HY[sun.month - 1]}'
    t = f'Բարև ձեզ։ Ահա {name}-ի Instagram-ի պլանը {span} համար՝ {len(ver["posts"])} փոստ (տարբերակ {v})։\n'
    if ver.get('parent'): t += f'Փոխված է՝ {", ".join(x["id"][1:] + "-րդ" for x in ver["posts"] if x["rev"] not in {p["rev"] for p in version(st, ver["parent"])["posts"]})} փոստը։ Մնացածը նույնն է։\n'
    for p in ver['posts']:
        t += f'\n{p["id"][1:]} · {date_hy(p["day"])} · {FORMAT_HY[p["format"]]}\n«{p["headline_draft"]}»\n{p["idea"]}\n'
        for u in p.get('unconfirmed', []): t += f'⚠ Հաստատեք՝ {u["what"]}\n'
    t += '\nՀաստատեք ամբողջը կոճակով, կամ գրեք, օրինակ՝ «երկրորդ պոստի թեման փոխեք»։'
    k = f'{st["brand"]}:{st["week"]}:{v}'
    kb = [[{'text': '✅ Հաստատել ամբողջը', 'callback_data': f'approve:{k}'}],
          [{'text': f'✏️ Փոխել {p["id"][1:]}', 'callback_data': f'change:{k}:{p["id"]}'} for p in ver['posts']],
          [{'text': f'🔁 Փոխարինել {p["id"][1:]}', 'callback_data': f'replace:{k}:{p["id"]}'} for p in ver['posts']]]
    return {'method': 'sendMessage', 'chat_id': st.get('chat_id'), 'text': t, 'reply_markup': {'inline_keyboard': kb}}


def notes(st):
    """Aram's internal notes: how each proposal differs from earlier ones, and every change."""
    t = f'# Aram internal notes: {st["brand"]}, week {st["week"]}\n\nApproved version: {st.get("approved") or "none yet"}. Model of the first plan: {st.get("model")} (every later step: its own entry in state.json log, briefs, builds).\n'
    for ver in st['versions']:
        t += f'\n## Version {ver["v"]} ({ver["made_by"]}, {ver["status"]})' + (f' from v{ver["parent"]}: {ver.get("reason")}' if ver.get('parent') else '') + '\n'
        if ver.get('problems_left'): t += f'\nPROBLEMS LEFT (not sent): {ver["problems_left"]}\n'
        for p in ver['posts']:
            t += f'\n**{p["id"]} {p["day"]} {p["format"]}** «{p["headline_draft"]}» (rev {p["rev"]})\n- question: {p["question"]}\n- promise: {p["promise"]}\n- topic / angle: {p["topic"]} / {p["angle"]}\n'
            for d in p.get('differs_from', []): t += f'- differs from {d.get("earlier")}: {d.get("how")}\n'
    if st.get('rejected'): t += '\n## Rejected ideas\n' + ''.join(f'- «{r["post"].get("headline_draft")}» ({r["why"]}, v{r["from_v"]})\n' for r in st['rejected'])
    open(wdir(st['brand'], st['week']) + 'notes.md', 'w', encoding='utf-8').write(t)


def run_sunday(now=None, brands=None, cfg=None):
    """Every enrolled brand whose local time is Sunday after its hour gets ONE plan for next week. Safe to run every few minutes."""
    cfg = cfg or config(); now = now or dt.datetime.now(dt.timezone.utc); out = []
    for brand in brands or [b for b, x in cfg['brands'].items() if x.get('enrolled')]:
        c = brand_conf(cfg, brand)
        ok, local = due(now, c)
        if not ok: out.append({'brand': brand, 'result': f'not due (local {local:%a %H:%M}, runs Sunday from {c.get("sunday_hour", 10)}:00 {c.get("tz")})'}); continue
        week = week_of(local)
        try:
            new_post.context(brand)
        except (workflow_gate.WorkflowBlocked, SystemExit) as exc:
            out.append({'brand': brand, 'week': week, 'result': 'held: onboarding', 'problems': [str(exc)]}); continue
        with Lock(brand, week):
            st = load(brand, week)
            if st and st['versions']:
                out.append({'brand': brand, 'week': week, 'result': f'already planned (v{latest(st)}); nothing sent again'}); continue
            st = {'brand': brand, 'week': week, 'tz': c.get('tz'), 'chat_id': c.get('chat_id'), 'versions': [], 'approved': None, 'approvals': [],
                  'seen_updates': [], 'outbox': [], 'rejected': [], 'briefs': {}, 'builds': {}, 'returned': {}, 'log': [], 'model': ANSWERS or aram_model.backend()}
            posts, probs, n_hist = plan_week(brand, week, cfg, local)
            st['versions'].append({'v': 1, 'posts': posts, 'parent': None, 'made_by': 'planner', 'created': now_iso(), 'status': 'held' if probs else 'sent', 'problems_left': probs})
            log(st, 'sunday-run', local=local.isoformat(timespec='minutes'), history_items=n_hist)
            if probs:
                send(st, 'held:v1', {'method': 'sendMessage', 'chat_id': cfg.get('owner_chat_id'), 'text': f'{brand}: the plan for {week} was not sent, problems left: ' + '; '.join(probs)}, to='owner')
            else:
                send(st, 'plan:v1', plan_message(st, 1, new_post.context(brand)['b']['name']), to='brand', plan_v=1)
            save(st)
            out.append({'brand': brand, 'week': week, 'result': 'held' if probs else 'plan v1 sent (dry)', 'problems': probs})
    return out


def replan_post(st, cfg, pid, mode, words, from_v):
    """A new version with ONE post changed; every other post is copied unchanged (same rev)."""
    brand, week = st['brand'], st['week']; c = brand_conf(cfg, brand)
    base = version(st, from_v); old = next(p for p in base['posts'] if p['id'] == pid)
    system, text, items, rejected, ctx = planner_prompt(brand, cfg, week)
    if mode == 'replace': rejected = rejected + [{'post': old, 'why': f'brand asked to replace: {words}', 'from_v': from_v}]
    others = [p for p in base['posts'] if p['id'] != pid]
    ask_text = (text + f'\n\nTHE PLAN NOW (version {from_v}):\n{json.dumps(base["posts"], ensure_ascii=False)}\n\n'
                f'CHANGE ONLY post {pid} ({old["format"]}, {old["day"]}). Mode: {mode}. The brand wrote: «{words}».\n'
                + ('Replace it with a NEW idea: a new question and a new promise, not new words for the same idea. Keep its day and format.\n' if mode == 'replace' else
                   'Change it as the brand asked; keep its day and format unless the brand asked otherwise.\n' if mode == 'change' else
                   'The architect returned it: the material for its promise does not exist. Change the promise so the existing material carries it. Keep its day and format.\n')
                + 'Return {"post": {...one post in the same shape...}}.')
    def check(a):
        p = dict(a.get('post') or {}, id=pid)
        return plan_problems(others + [p], items, rejected + ([{'post': old, 'why': 'the post being replaced', 'from_v': from_v}] if mode != 'change' else []), c, week, ctx, keep={x['id'] for x in others})
    ans, probs = ask_plan(system, ask_text, check, 'replan')
    new = dict(ans.get('post') or {}, id=pid); new['rev'] = rev_of(new)
    if mode == 'replace': st['rejected'].append({'post': old, 'why': f'brand asked to replace: {words}', 'from_v': from_v})
    posts = [new if p['id'] == pid else copy.deepcopy(p) for p in base['posts']]
    v = latest(st) + 1
    for x in st['versions']:
        if x['status'] == 'sent': x['status'] = 'superseded'
    st['versions'].append({'v': v, 'posts': posts, 'parent': from_v, 'made_by': f'planner ({mode} {pid})', 'reason': words, 'created': now_iso(), 'status': 'held' if probs else 'sent', 'problems_left': probs})
    log(st, 'replan', post=pid, mode=mode, words=words, from_v=from_v, to_v=v)
    if not probs: send(st, f'plan:v{v}', plan_message(st, v, new_post.context(brand)['b']['name']), to='brand', plan_v=v)
    return v, probs


# ---------------------------------------------------------------- the incoming door

def parse_text(text, n):
    t = text.lower().strip()
    if re.fullmatch(r'(1|այո|ok|լավ է|(?:հաստատ|համաձայն)\w*(?:\s+(?:եմ|ենք))?)[\s.!։]*', t): return {'action': 'approve'}
    idx = next((v for k, v in ORDINALS.items() if re.search(k, t)), None)
    m = re.search(r'(\d)\s*[-–]?\s*(?:րդ|ին)?\s*(?:պոստ|փոստ)|(?:պոստ|փոստ)\w*\s*(?:#|№)?\s*(\d)', t)
    if m and not idx: idx = int(m.group(1) or m.group(2))
    if idx and 1 <= idx <= n and re.search(r'փոխ|ուղղ|այլ|ուրիշ|հանե', t):
        return {'action': 'replace' if re.search(r'թեմ|փոխարին|ուրիշ|այլ բան|հանե', t) else 'change', 'post': f'p{idx}'}
    return {'action': 'unclear'}


def route(update, cfg):
    """(brand, week, version, action, post, words) from a callback or a text reply."""
    cq = update.get('callback_query')
    if cq:
        parts = cq['data'].split(':')
        if parts[0] == 'publish': return {'action': 'publish', 'brand': parts[1], 'week': parts[2], 'v': None, 'post': parts[3], 'rev': parts[4], 'words': '', 'chat': None}
        return {'action': parts[0], 'brand': parts[1], 'week': parts[2], 'v': int(parts[3]), 'post': parts[4] if len(parts) > 4 else None, 'words': '', 'chat': ((cq.get('message') or {}).get('chat') or {}).get('id')}
    msg = update.get('message') or {}; chat = (msg.get('chat') or {}).get('id')
    brand = update.get('brand') or next((b for b, x in cfg['brands'].items() if x.get('chat_id') is not None and x.get('chat_id') == chat), None)
    if not brand: return {'action': 'unknown-chat', 'chat': chat}
    ref, week, v = update.get('plan'), None, None
    if ref: _, week, v = ref.split(':'); v = int(v)
    rt = (msg.get('reply_to_message') or {}).get('message_id')
    if rt and not ref:
        for f in sorted(glob.glob(f'{STATE_ROOT}{brand}/flow/*/state.json')):
            m = next((m for m in json.load(open(f, encoding='utf-8'))['outbox'] if m['id'] == rt or m.get('telegram_id') == rt), None)
            if m and m.get('plan_v'): week, v = os.path.basename(os.path.dirname(f)), m['plan_v']
    if not week:   # no reference at all: the newest week of this brand, its newest version
        weeks = sorted(glob.glob(f'{STATE_ROOT}{brand}/flow/*/state.json'))
        if not weeks: return {'action': 'no-plan', 'brand': brand}
        week = os.path.basename(os.path.dirname(weeks[-1])); v = latest(load(brand, week)); ref = 'assumed'
    st = load(brand, week); p = parse_text(msg.get('text', ''), len(version(st, v)['posts']) if st else 3)
    return dict(p, brand=brand, week=week, v=v, words=msg.get('text', ''), chat=chat, version_ref=ref or 'reply')


def handle_update(update, cfg=None):
    """One Telegram-style update. Idempotent: the same update twice, or a double click, changes nothing the second time."""
    cfg = cfg or config(); r = route(update, cfg); uid = update.get('update_id')
    if r['action'] in ('unknown-chat', 'no-plan'): return {'result': r['action']}
    brand, week, v = r['brand'], r['week'], r['v']
    with Lock(brand, week):
        st = load(brand, week)
        if not st: return {'result': 'no such plan'}
        if uid is not None and uid in st['seen_updates']: return {'result': 'duplicate update, ignored'}
        if uid is not None: st['seen_updates'].append(uid)
        out = _apply(st, cfg, r)
        log(st, 'update', model=ANSWERS or 'none needed' if out['result'].startswith(('v', 'dup', 'stale', 'unc')) else ANSWERS or aram_model.backend(), update_id=uid, action=r['action'], v=v, post=r.get('post'), words=r.get('words'), result=out['result'])
        save(st)
    return out


def _apply(st, cfg, r):
    a, v = r['action'], r['v']
    if a == 'publish':   # the second, separate approval: one finished post. Publishing itself is NOT connected.
        b = st['builds'].get(r['post'])
        if not b or b['rev'] != r['rev'] or not b['status'].startswith('ready'): return {'result': 'stale publish approval, ignored'}
        if b.get('publish_approved'): return {'result': 'already approved for publishing'}
        b['publish_approved'] = now_iso()
        return {'result': f'{r["post"]} approved for publishing (publishing is not connected; nothing was published)'}
    if v not in {x['v'] for x in st['versions']}: return {'result': f'unknown version v{v}'}
    newest, appr = latest(st), st.get('approved')
    stale = bool(appr and v < appr) or (v < newest and not (a == 'approve' and appr == v))
    if stale:
        send(st, f'stale:{r["chat"]}:{v}:{a}:{len(st["log"])}', {'method': 'sendMessage', 'chat_id': st.get('chat_id'), 'text': f'Այս պատասխանը վերաբերում է պլանի հին տարբերակին ({v})։ Վերջինը {latest(st)}-րդն է. խնդրում ենք պատասխանել դրան։'}, to='brand')
        return {'result': f'stale: answers v{v}, newest is v{latest(st)}, approved is {st.get("approved")}; ignored'}
    if a == 'approve':
        if st.get('approved') == v: return {'result': f'v{v} already approved; nothing done again'}
        if version(st, v)['status'] == 'held': return {'result': f'v{v} was held, cannot be approved'}
        prev = st.get('approved'); st['approved'] = v
        for x in st['versions']: x['status'] = 'approved' if x['v'] == v else ('replaced by a newer approval' if x['v'] == prev else x['status'])
        st['approvals'].append({'v': v, 'at': now_iso(), 'via': r.get('version_ref', 'button')})
        send(st, f'approved:v{v}', {'method': 'sendMessage', 'chat_id': st.get('chat_id'), 'text': f'Շնորհակալություն, պլանը (տարբերակ {v}) հաստատված է։ Փոստերը կուղարկենք հաստատման՝ պատրաստ լինելուն պես։'}, to='brand')
        return {'result': f'v{v} approved'}
    if a in ('change', 'replace'):
        nv, probs = replan_post(st, cfg, r['post'], a, r.get('words') or f'({a} button)', v)
        return {'result': f'{r["post"]} {a}d: v{nv} ' + ('held: ' + '; '.join(probs) if probs else 'sent for approval'), 'v': nv}
    send(st, f'unclear:{len(st["log"])}', {'method': 'sendMessage', 'chat_id': cfg.get('owner_chat_id'), 'text': f'{st["brand"]}: I did not understand the reply «{r.get("words")}». Nothing was changed.'}, to='owner')
    return {'result': 'unclear reply, nothing changed; owner told'}


# ---------------------------------------------------------------- POST ARCHITECT

def architect_prompt(brand, st, post, v):
    ctx = new_post.context(brand)
    system = 'You are Aram\'s POST ARCHITECT.\n' + RULES + '\n\n' + read(L + 'skills/aram-architect/SKILL.md', 20000)
    text = (f'{new_post.brand_text(ctx)}\n\nTHE APPROVED PLAN: {brand}, week {st["week"]}, version {v}.\nTHE POST (build the brief for exactly this):\n{json.dumps(post, ensure_ascii=False)}\n\n'
            'The candidate photos named in the post materials are attached first; look at what each REALLY shows. Remaining images are approved design references, not client photos.\n'
            'Return {"status": "ready"|"return_to_planner", "return_reason", "first_glance", "action", "format", "needs_picture": true|false, '
            '"photo": {"id", "shows", "calm_zone", "crop"} or null, "type_solution", "on_picture": {"headline", "sub", "label"} or for a carousel "slides": [{"role", "headline", "sub", "photo"}], '
            '"caption", "main_visual", "headline_place", "empty_space", "reading_order", "missing_shot", "check_for_art_director": [...], "own_wording": [...]}.')
    imgs = [ctx['photos_dir'] + m['have'] + '.jpg' for m in post.get('materials', []) if m.get('have') in ctx['photo_ids']] + ctx['evidence']['images']
    return system, text, imgs, ctx


def brief_problems(b, post, ctx):
    if b.get('status') == 'return_to_planner': return [] if b.get('return_reason') else ['return_to_planner needs return_reason']
    bad = []
    if b.get('format') != post['format']: bad.append(f'format must stay {post["format"]} (approved)')
    for k in ('first_glance', 'action', 'caption', 'main_visual', 'reading_order', 'check_for_art_director'):
        if not b.get(k): bad.append(f'missing {k}')
    if post['format'] == 'carousel':
        if len(b.get('slides') or []) != 3: bad.append('a carousel brief needs exactly 3 slides')
    elif not (b.get('on_picture') or {}).get('headline'): bad.append('missing on_picture.headline')
    if b.get('needs_picture'):
        pid = (b.get('photo') or {}).get('id')
        if pid not in ctx['photo_ids']: bad.append(f'photo {pid} is not one of this brand\'s own photos: {ctx["photo_ids"]}')
    texts = [str(x) for x in (b.get('on_picture') or {}).values()] + [str(s.get(k, '')) for s in b.get('slides') or [] for k in ('headline', 'sub')]
    bad += [d['problem'] for d in new_post.facts_guard(texts, ctx)]
    return bad


def make_briefs(brand, week, cfg=None):
    """A brief for every post of the APPROVED version only. A post whose content did not change keeps its brief."""
    cfg = cfg or config(); out = []
    with Lock(brand, week):
        st = load(brand, week)
        if not st or not st.get('approved'): raise SystemExit(f'{brand} {week}: no approved plan, nothing to brief')
        v = st['approved']; os.makedirs(wdir(brand, week) + 'briefs', exist_ok=True)
        for post in version(st, v)['posts']:
            pid, have = post['id'], st['briefs'].get(post['id'])
            if have and have['rev'] == post['rev']:
                out.append({'post': pid, 'result': f'kept (unchanged since plan v{have["plan_v"]})', 'file': have['file']}); continue
            system, text, imgs, ctx = architect_prompt(brand, st, post, v)
            b, probs = ask_plan(system, text, lambda a: brief_problems(a, post, ctx), 'brief', images=imgs)
            if b.get('status') == 'return_to_planner':
                st['returned'][pid] = {'rev': post['rev'], 'reason': b['return_reason'], 'missing_shot': b.get('missing_shot'), 'plan_v': v}
                log(st, 'returned-to-planner', post=pid, reason=b['return_reason'])
                nv, p2 = replan_post(st, cfg, pid, 'returned', b['return_reason'], v)
                out.append({'post': pid, 'result': f'returned to the planner: {b["return_reason"]}; new plan v{nv} sent for approval'}); continue
            rel = f'briefs/{pid}-plan-v{v}-{post["rev"]}.json'
            doc = dict(b, brand=brand, week=week, plan_version=v, post_id=pid, post_rev=post['rev'], post=post, problems_left=probs, made=now_iso())
            json.dump(doc, open(wdir(brand, week) + rel, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            st['briefs'][pid] = {'rev': post['rev'], 'plan_v': v, 'file': rel, 'model': ANSWERS or aram_model.backend(), 'status': 'held' if probs else 'ready', 'problems_left': probs}
            log(st, 'brief', post=pid, plan_v=v, rev=post['rev'], file=rel)
            out.append({'post': pid, 'result': 'brief held: ' + '; '.join(probs) if probs else 'brief ready', 'file': rel})
        save(st)
    return out


# ---------------------------------------------------------------- ART DIRECTOR

def phone_copy(png):
    """The picture as a phone shows it: 320 px wide."""
    from PIL import Image
    im = Image.open(png).convert('RGB'); dst = png[:-4] + '-320w.png'
    im.resize((320, round(320 * im.height / im.width)), Image.LANCZOS).save(dst); return dst


def engine_texts(posts):
    out = []
    for p in posts:
        out += [str(p.get(k, '')) for k in ('head', 'sub', 'label', 'note', 'cta')] + [' '.join(r) for r in p.get('rings', [])] + [str(x) for x in p.get('foot', [])]
    return [re.sub(r'[*|]', ' ', t) for t in out if t]


def review_defects(review):
    """Accept an explicit pass only when the reviewer reports no defects."""
    if not isinstance(review, dict):
        return [{'element': 'review', 'problem': 'Invalid visual review; inspect the images again.'}]
    defects = review.get('defects')
    if not isinstance(defects, list):
        return [{'element': 'review', 'problem': 'Visual review must include a defects list.'}]
    if defects:
        return defects
    if review.get('ok') is not True:
        return [{'element': 'review', 'problem': 'Reviewer did not pass the image. Supply a concrete defect and fix.'}]
    return []


def build_post(brand, week, pid, cfg=None):
    """Design, render, look at full size and at 320 px, fix (twice at most), package for the publish approval."""
    cfg = cfg or config()
    ctx = new_post.context(brand)
    with Lock(brand, week):
        st = load(brand, week); br = (st or {}).get('briefs', {}).get(pid)
        if not br or br['status'] != 'ready' or not st.get('approved'): raise SystemExit(f'{brand} {week} {pid}: no approved plan and ready brief')
        approved_post = next((p for p in version(st, st['approved'])['posts'] if p['id'] == pid), None)
        if not approved_post or approved_post['rev'] != br['rev']: raise SystemExit('Stale brief: regenerate from approved plan first')
        have = st['builds'].get(pid)
        if have and have['rev'] == br['rev'] and have['status'] == 'ready for publish approval':
            return {'post': pid, 'result': 'already built for this brief; nothing done again', 'files': have['files']}
        brief = json.load(open(wdir(brand, week) + br['file'], encoding='utf-8'))
        skills = new_post.catalog('carousel' if brief['format'] == 'carousel' else 'picture')
        system = ('You are Aram\'s ART DIRECTOR AND DESIGNER.\n' + RULES + '\n\n' + read(L + 'skills/aram-art-director/SKILL.md', 20000) + '\n\n'
                  + new_post.skills_prompt(skills) + '\n\n' + read(L + 'skills/aram-posts/adapters/engine-post.md'))
        look = read(L + ctx['b'].get('skill', ''), 9000)
        text = (f'BRAND LOOK, VERDICTS, FACTS:\n{look}\n\nAPPROVED REFERENCE NOTES:\n{ctx["evidence"]["notes"]}\n\nbrand.json: {json.dumps(ctx["b"], ensure_ascii=False)}\n\nTHE APPROVED BRIEF (keep its facts and promise):\n{json.dumps(brief, ensure_ascii=False)}\n\n'
                'Compare three distinct compositions internally against the attached actual brand references, select one and record alternatives and reason. The approved photo, if present, is first; other images are references only. Never select a legacy package.\n'
                'Return {"posts": [engine post objects for kit/make.py, one per picture/slide, names "<id>" or "<id>-1".."<id>-3"], "caption", "own_wording": [...], "decisions": {...}}.')
        photo = (brief.get('photo') or {}).get('id')
        imgs = ([ctx['photos_dir'] + photo + '.jpg'] if photo else []) + ctx['evidence']['images']
        design = aram_model.ask(system, text, imgs, purpose='design', cwd=L)
        base = f'flow-{week}-{pid}-{br["rev"]}'; name = base; n = 0
        while os.path.exists(L + f'brands/{brand}/kit-{name}/posts') and not (have and have.get('week_file', '').endswith(name + '.json')):
            n += 1; name = f'{base}-{n}'   # a folder from an earlier attempt is never overwritten
        steps, fixes = [], 0
        judges, judge_defects = None, []
        while True:
            posts = design.get('posts') or []
            defects = [{'element': 'text', 'problem': d['problem']} for d in new_post.facts_guard(engine_texts(posts), ctx)]
            used = {x for p in posts for x in (p.get('photo'), (p.get('inset') or {}).get('photo')) if x}
            if used - set(ctx['photo_ids']): defects.append({'element': 'photo', 'problem': f'not the brand\'s own photos: {sorted(used - set(ctx["photo_ids"]))}'})
            if brief.get('needs_picture') and photo and photo not in used: defects.append({'element': 'photo', 'problem': f'the brief names {photo}, the design does not use it'})
            pngs, smalls, ran = [], [], ['facts guard (numbers, prices, «ԵՒ»)', 'own-photo check']
            if not defects and posts:
                wf = L + f'brands/{brand}/weeks/{name}.json'
                json.dump({'week': f'{brand} flow {week} {pid} (plan v{br["plan_v"]}, brief {br["rev"]})', 'posts': posts}, open(wf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                r = subprocess.run([PY, L + 'kit/make.py', brand, name, '--again'], capture_output=True, text=True, env=dict(os.environ, ARAM_PNG='1'))
                K = L + f'brands/{brand}/kit-{name}/'
                pngs = [K + f'posts/{p["name"]}.png' for p in posts if os.path.exists(K + f'posts/{p["name"]}.png')]
                smalls = [phone_copy(x) for x in pngs]   # 320 px WIDE (the engine's small/ copy is 320 px tall)
                ran.append('kit/make.py automatic checks: ' + next((l for l in r.stdout.splitlines() if l.startswith('CHECKS')), 'no result: ' + (r.stdout + r.stderr)[-200:]))
                if r.returncode != 0:
                    defects.append({'element': 'engine', 'problem': 'Renderer failed: ' + (r.stdout + r.stderr)[-400:]})
                if len(pngs) != len(posts): defects.append({'element': 'engine', 'problem': (r.stdout + r.stderr)[-400:]})
                defects += [{'element': 'text', 'problem': l.strip()} for l in r.stdout.splitlines() if '<--' in l]
            if pngs and not defects:
                v = aram_model.ask('You check a finished Instagram post exactly as its owner will see it. The text is Armenian. Be strict.',
                    f'Brief: {json.dumps({k: brief.get(k) for k in ("first_glance", "action", "on_picture", "slides", "check_for_art_director")}, ensure_ascii=False)}\n'
                    'The images: each picture at full size (1080x1350) and at 320 px wide. Check: Armenian correct and readable at 320 px, no cut headline, the main part of the photo visible, '
                    'contrast, free space, balance, the idea clear on a phone, every point of check_for_art_director. Judge whether the main visual communicates the promise and whether the composition expresses the recorded brand look. Give concrete visible evidence for each failure.\n' + 'Prior judge defects to verify individually: ' + json.dumps(judge_defects, ensure_ascii=False) + '\n'
                    'Return {"ok": true|false, "first_seen", "seen_at": ["full", "320"], "defects": [{"element", "problem", "fix"}]}.', pngs + smalls, purpose='check', cwd=L)
                ran.append(f'look at full size and 320 px ({aram_model.backend()}): ' + ('ok' if v.get('ok') else 'defects'))
                defects = review_defects(v)
                if not defects and judges is None:
                    judges, judge_defects = workflow_review.round_once(brief['format'], brief, ctx['facts'], design.get('caption') or brief.get('caption', ''), pngs, smalls, [ctx['photos_dir'] + photo + '.jpg'] if photo else [], ctx['evidence']['images'], L)
                    defects = list(judge_defects)
                    ran.append('one role-review round: ' + ', '.join(judges))
                    if any(not isinstance(x,dict) or not x.get('evidence') or not isinstance(x.get('defects'),list) or (not x['defects'] and x.get('ok') is not True) for x in judges.values()):
                        fixes = MAX_FIXES  # incomplete review cannot be repaired by design edits
            steps.append({'attempt': fixes + 1, 'week_file': f'brands/{brand}/weeks/{name}.json', 'checks_ran': ran, 'defects': defects})
            if not defects or fixes == MAX_FIXES: break
            fixes += 1
            fixed = aram_model.ask(system, text + f'\n\nYour design:\n{json.dumps({"posts": posts}, ensure_ascii=False)}\n\nDefects found in the exported picture:\n{json.dumps(defects, ensure_ascii=False)}\n\n'
                                   'Refine ONLY the named elements. Return {"posts": [...]}.', pngs + smalls or imgs, purpose='fix', cwd=L)
            design['posts'] = fixed.get('posts', posts)
        ok = bool(pngs) and not defects and judges is not None
        pkg = wdir(brand, week) + f'package/{pid}-{br["rev"]}/'; os.makedirs(pkg, exist_ok=True)
        files = []
        for p in pngs: shutil.copy(p, pkg + os.path.basename(p)); files.append(os.path.relpath(pkg + os.path.basename(p), L))
        for s in smalls:
            if os.path.exists(s): shutil.copy(s, pkg + os.path.basename(s))
        caption = design.get('caption') or brief.get('caption', '')
        open(pkg + 'caption.txt', 'w', encoding='utf-8').write(caption)
        json.dump(design, open(pkg + 'design.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        st['builds'][pid] = {'rev': br['rev'], 'plan_v': br['plan_v'], 'model': ANSWERS or aram_model.backend(), 'brief': br['file'], 'week_file': f'brands/{brand}/weeks/{name}.json', 'editable_source': f'brands/{brand}/kit-{name}/index.html',
                             'files': files, 'caption': caption, 'fixes': fixes, 'steps': steps, 'judge_reviews': judges, 'own_wording': design.get('own_wording'),
                             'status': 'ready for publish approval' if ok else 'held: defects left after the allowed fixes', 'defects_left': [] if ok else defects}
        if ok:
            k = f'publish:{brand}:{week}:{pid}:{br["rev"]}'
            media = [{'type': 'photo', 'media': f, **({'caption': caption} if i == 0 else {})} for i, f in enumerate(files)]
            send(st, f'post:{pid}:{br["rev"]}', {'method': 'sendMediaGroup' if len(files) > 1 else 'sendPhoto', 'chat_id': st.get('chat_id'), **({'media': media} if len(files) > 1 else {'photo': files[0], 'caption': caption}),
                 'then': {'method': 'sendMessage', 'text': 'Հրապարակե՞լ այս փոստը։', 'reply_markup': {'inline_keyboard': [[{'text': '✅ Հրապարակել', 'callback_data': k}]]}}}, to='brand', post=pid)
        log(st, 'build', post=pid, rev=br['rev'], status=st['builds'][pid]['status'], fixes=fixes)
        save(st)
        return {'post': pid, 'result': st['builds'][pid]['status'], 'files': files, 'checks': steps[-1]['checks_ran']}


def chain(brand, week):
    """Brand -> week -> approved plan version -> post -> brief -> final picture: one readable trace."""
    st = load(brand, week); out = {'brand': brand, 'week': week, 'approved_plan_version': st.get('approved'), 'versions': [(x['v'], x['status'], x['made_by']) for x in st['versions']], 'posts': []}
    if st.get('approved'):
        for p in version(st, st['approved'])['posts']:
            b, d = st['briefs'].get(p['id'], {}), st['builds'].get(p['id'], {})
            out['posts'].append({'post': p['id'], 'rev': p['rev'], 'headline': p['headline_draft'], 'brief': b.get('file') if b.get('rev') == p['rev'] else None,
                                 'brief_plan_v': b.get('plan_v'), 'final': d.get('files') if d.get('rev') == p['rev'] else None, 'status': d.get('status') if d.get('rev') == p['rev'] else 'not built'})
    out['outbox'] = [(m['id'], m['key']) for m in st['outbox']]
    return out


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest='cmd', required=True)
    x = s.add_parser('run-sunday'); x.add_argument('--now'); x.add_argument('--brand', action='append'); x.add_argument('--answers')
    x = s.add_parser('update'); x.add_argument('file'); x.add_argument('--answers')
    x = s.add_parser('briefs'); x.add_argument('brand'); x.add_argument('week'); x.add_argument('--answers')
    x = s.add_parser('build'); x.add_argument('brand'); x.add_argument('week'); x.add_argument('post'); x.add_argument('--answers')
    x = s.add_parser('show'); x.add_argument('brand'); x.add_argument('week')
    A = a.parse_args()
    if getattr(A, 'answers', None): use_answers(A.answers)
    if A.cmd == 'run-sunday':
        now = dt.datetime.fromisoformat(A.now) if A.now else None
        if now and not now.tzinfo: now = now.replace(tzinfo=ZoneInfo('Asia/Yerevan'))
        res = run_sunday(now, A.brand)
    elif A.cmd == 'update': res = handle_update(json.load(sys.stdin if A.file == '-' else open(A.file, encoding='utf-8')))
    elif A.cmd == 'briefs': res = make_briefs(A.brand, A.week)
    elif A.cmd == 'build': res = build_post(A.brand, A.week, A.post)
    else: res = chain(A.brand, A.week)
    print(json.dumps(res, ensure_ascii=False, indent=1))

