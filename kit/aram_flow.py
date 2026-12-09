#!/usr/bin/env python3
"""Aram's ONLY production path: every post, for every brand, goes through this chain (AGENTS.md, WORKFLOW.md).

  onboarding (O1–O6 evidence, kit/gate.py) -> planner version -> brand approval -> architect brief -> art director build
  -> technical checks -> ONE judges round -> verified fixes -> package -> separate publish approval

  WEEKLY PLANNER   skills/aram-planner/SKILL.md       start_plan(), replan_post()
  POST ARCHITECT   skills/aram-architect/SKILL.md     make_briefs()
  ART DIRECTOR     skills/aram-art-director/SKILL.md  build_post()
  REVIEWERS        skills/aram-review/SKILL.md        kit/quality.py

Commands (from the repo root):
  python3 kit/aram_flow.py onboarding <brand>                            # which onboarding stage is done / missing
  python3 kit/aram_flow.py request <brand> --format picture [--idea "..."] [--look-test]
                                                                         # one post / a carousel / a week now (--format picture,carousel,simple)
  python3 kit/aram_flow.py run-sunday [--now 2026-12-13T10:05] [--brand ket]
  python3 kit/aram_flow.py update update.json                            # the brand's reply or button ('-' = stdin)
  python3 kit/aram_flow.py briefs <brand> <run>
  python3 kit/aram_flow.py build <brand> <run> <post-id>
  python3 kit/aram_flow.py approve-look <brand> <run> --words owner-words.txt --verdict approved|rejected
  python3 kit/aram_flow.py show <brand> <run>

A run is a week (its Monday, 2026-12-14) or a request (2026-12-14-r1). State: brands/<brand>/flow/<run>/ (state.json,
outbox.json, notes.md, briefs/, package/). Nothing leaves this machine: every message goes to the dry outbox.
`--answers file.json` replays answers written in advance (tests, or an operator authoring a specialist's answer with no model
backend). Every use is recorded; a review answered this way never counts as a review, so such a build is held.
"""
import argparse, copy, datetime as dt, fcntl, glob, hashlib, json, os, re, shutil, subprocess, sys
from zoneinfo import ZoneInfo

L = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, L + 'kit')
import aram_model
import brand as brand_ctx
import gate
import quality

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
NEW_POST = re.compile(r'^\s*(➕\s*)?(Նոր\s+(փոստ|պոստ)|Новый пост|New post)\s*', re.I)
PLAN_FIELDS = ('day', 'format', 'audience', 'goal', 'idea', 'question', 'promise', 'angle', 'topic', 'headline_draft', 'materials')
RULES = brand_ctx.RULES
READY = 'ready for publish approval'
LOOK_READY = 'look test ready for the owner\'s look approval (not for publishing)'


# ---------------------------------------------------------------- small tools

def read(path, limit=8000): return brand_ctx.read(path, limit)


def monday(week): return dt.date.fromisoformat(week[:10])   # a request run is named <monday>-r<n>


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
    def release(self): fcntl.flock(self.f, fcntl.LOCK_UN)      # let other posts of the same week work while this one waits on models
    def acquire(self): fcntl.flock(self.f, fcntl.LOCK_EX)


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
        if purpose not in queue: raise aram_model.NoAnswer(purpose)        # not authored: a real model answers it
        if not queue[purpose]: raise RuntimeError(f'authored answers: none left for "{purpose}" in {path}')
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


def planner_material(brand, cfg, week, level='production', formats=None):
    c = brand_conf(cfg, brand); ctx = brand_ctx.context(brand, level)
    if formats: c = dict(c, formats=list(formats))
    items, rejected = history(brand, cfg, week)
    rules = ''.join(f'\n--- {os.path.basename(p)} ---\n' + read(p, 2500) for p in sorted(glob.glob(L + 'docs/owner-rules/*.md')) if re.search(r'client_weekly|no_repeated|send_only|brands_must_differ', p))
    results = read(L + c['research_md'], 5000) if c.get('research_md') else '(no results recorded)'
    return c, ctx, items, rejected, rules, results


def planner_prompt(brand, cfg, week, level='production', formats=None, idea=None):
    c, ctx, items, rejected, rules, results = planner_material(brand, cfg, week, level, formats)
    mon = monday(week)
    days = ', '.join(f'{(mon + dt.timedelta(d)).isoformat()} {DAYS_HY[d]}' for d in range(7))
    system = 'You are Aram\'s WEEKLY PLANNER.\n' + RULES + '\n\n' + read(L + 'skills/aram-planner/SKILL.md', 20000)
    text = (f'{brand_ctx.brand_text(ctx)}\n\nWEEK to plan: {week} (Monday) to Sunday. Days: {days}. Brand timezone {c.get("tz")}.\n'
            f'Posting frequency and formats (approved, keep exactly): {len(c["formats"])} posts: {", ".join(c["formats"])}.\n\n'
            f'EARLIER IDEAS of this brand (compare each proposal by topic, audience question, promise and angle):\n{json.dumps(items, ensure_ascii=False)}\n\n'
            f'REJECTED IDEAS (never propose again):\n{json.dumps(rejected, ensure_ascii=False)}\n\nOWNER RULES:\n{rules}\n\nRESULTS (measured):\n{results}\n\n'
            + (f'THE REQUEST: «{idea}». Plan it only if the material carries it; otherwise say so in the goal and propose what the material does carry.\n\n' if idea else '') +
            'Return {"posts": [{"day": "YYYY-MM-DD", "format", "audience", "goal", "idea", "question", "promise", "angle", "topic", "headline_draft", '
            '"materials": [{"kind": "photo|fact|text", "need", "have"}], "unconfirmed": [{"what", "why"}], "differs_from": [{"earlier", "how"}]}]}.')
    return system, text, items, rejected, ctx


def plan_problems(posts, items, rejected, c, week, ctx, keep=()):
    """Mechanical checks of a plan. `keep` = ids of posts that are not being changed (not re-judged)."""
    bad = []
    mon = monday(week); days = {(mon + dt.timedelta(d)).isoformat() for d in range(7)}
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


def plan_week(brand, week, cfg, now_local, level='production', formats=None, idea=None):
    system, text, items, rejected, ctx = planner_prompt(brand, cfg, week, level, formats, idea); c = brand_conf(cfg, brand)
    if formats: c = dict(c, formats=list(formats))
    ans, probs = ask_plan(system, text, lambda a: plan_problems(a.get('posts', []), items, rejected, c, week, ctx), 'plan')
    return number(ans.get('posts', [])), probs, len(items)


def date_hy(day):
    d = dt.date.fromisoformat(day); return f'{DAYS_HY[d.weekday()]}, {d.day} {MONTHS_HY[d.month - 1]}'


def plan_message(st, v, name):
    """The short version the brand reads: day, format, headline, the idea, what must be confirmed."""
    ver = version(st, v); mon = monday(st['week']); sun = mon + dt.timedelta(6)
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


def start_plan(brand, week, cfg, local, level='production', formats=None, idea=None, kind='weekly'):
    """The planner's first version for one run (a week, or one request), sent to the brand for approval. Safe to repeat."""
    c = brand_conf(cfg, brand)
    try:
        name = brand_ctx.context(brand, level)['b']['name']
    except gate.WorkflowBlocked as exc:
        return {'brand': brand, 'week': week, 'result': 'held: onboarding', 'problems': [str(exc)]}
    with Lock(brand, week):
        st = load(brand, week)
        if st and st['versions']:
            return {'brand': brand, 'week': week, 'result': f'already planned (v{latest(st)}); nothing sent again'}
        st = {'brand': brand, 'week': week, 'kind': kind, 'level': level, 'formats': list(formats or c['formats']), 'request': idea,
              'tz': c.get('tz'), 'chat_id': c.get('chat_id'), 'versions': [], 'approved': None, 'approvals': [],
              'seen_updates': [], 'outbox': [], 'rejected': [], 'briefs': {}, 'builds': {}, 'returned': {}, 'log': [], 'model': ANSWERS or aram_model.backend()}
        posts, probs, n_hist = plan_week(brand, week, cfg, local, level, st['formats'], idea)
        st['versions'].append({'v': 1, 'posts': posts, 'parent': None, 'made_by': 'planner', 'created': now_iso(), 'status': 'held' if probs else 'sent', 'problems_left': probs})
        log(st, f'{kind}-plan', local=local.isoformat(timespec='minutes'), history_items=n_hist, level=level, formats=st['formats'])
        if probs:
            send(st, 'held:v1', {'method': 'sendMessage', 'chat_id': cfg.get('owner_chat_id'), 'text': f'{brand}: the plan for {week} was not sent, problems left: ' + '; '.join(probs)}, to='owner')
        else:
            send(st, 'plan:v1', plan_message(st, 1, name), to='owner' if level == 'look-test' else 'brand', plan_v=1)
        save(st)
        return {'brand': brand, 'week': week, 'result': 'held' if probs else 'plan v1 sent (dry)', 'problems': probs}


def run_sunday(now=None, brands=None, cfg=None):
    """Every enrolled brand whose local time is Sunday after its hour gets ONE plan for next week. Safe to run every few minutes."""
    cfg = cfg or config(); now = now or dt.datetime.now(dt.timezone.utc); out = []
    for brand in brands or [b for b, x in cfg['brands'].items() if x.get('enrolled')]:
        c = brand_conf(cfg, brand)
        ok, local = due(now, c)
        if not ok: out.append({'brand': brand, 'result': f'not due (local {local:%a %H:%M}, runs Sunday from {c.get("sunday_hour", 10)}:00 {c.get("tz")})'}); continue
        out.append(start_plan(brand, week_of(local), cfg, local))
    return out


def request(brand, formats, idea=None, look_test=False, now=None, cfg=None):
    """Any request that is not the Sunday week (one post, a carousel, a week now, the onboarding look test) goes through
    the SAME chain: planner version -> approval -> architect -> art director -> reviews. Nothing is built without it."""
    cfg = cfg or config(); now = now or dt.datetime.now(dt.timezone.utc)
    bad = [f for f in formats if f not in FORMATS]
    if bad or not formats: raise gate.WorkflowBlocked(f'unknown format {bad}; formats are {FORMATS}. A style, package or template is not a request: the brand\'s own identity decides the look.')
    if look_test and len(formats) != 1: raise gate.WorkflowBlocked('a look test is ONE post (WORKFLOW.md O6)')
    if brand not in cfg['brands']: cfg = dict(cfg, brands=dict(cfg['brands'], **{brand: {'enrolled': False}}))
    local = now.astimezone(ZoneInfo(brand_conf(cfg, brand).get('tz', 'Asia/Yerevan')))
    mon = (local.date() + dt.timedelta(days=(7 - local.weekday()) % 7 or 7)).isoformat()
    n = 1 + len(glob.glob(f'{STATE_ROOT}{brand}/flow/{mon}-r*/'))
    return start_plan(brand, f'{mon}-r{n}', cfg, local, 'look-test' if look_test else 'production', formats, idea, 'look-test' if look_test else 'request')


def replan_post(st, cfg, pid, mode, words, from_v):
    """A new version with ONE post changed; every other post is copied unchanged (same rev)."""
    brand, week = st['brand'], st['week']; c = brand_conf(cfg, brand)
    if st.get('formats'): c = dict(c, formats=st['formats'])
    base = version(st, from_v); old = next(p for p in base['posts'] if p['id'] == pid)
    system, text, items, rejected, ctx = planner_prompt(brand, cfg, week, st.get('level', 'production'), st.get('formats'))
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
    if not probs: send(st, f'plan:v{v}', plan_message(st, v, brand_ctx.context(brand, st.get('level', 'production'))['b']['name']), to='brand', plan_v=v)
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
    cfg = cfg or config()
    msg = update.get('message') or {}
    if NEW_POST.match(msg.get('text', '') or ''):          # the "➕ New post" button: the same chain, one post
        brand = update.get('brand') or next((b for b, x in cfg['brands'].items() if x.get('chat_id') is not None and x.get('chat_id') == (msg.get('chat') or {}).get('id')), None)
        if not brand: return {'result': 'unknown-chat'}
        fmt = (update.get('prefs') or {}).get('format', 'picture')
        return request(brand, [fmt], NEW_POST.sub('', msg['text']).strip() or None, cfg=cfg)
    r = route(update, cfg); uid = update.get('update_id')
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
    ctx = brand_ctx.context(brand, st.get('level', 'production'))
    system = 'You are Aram\'s POST ARCHITECT.\n' + RULES + '\n\n' + read(L + 'skills/aram-architect/SKILL.md', 20000)
    text = (f'{brand_ctx.brand_text(ctx)}\n\nTHE APPROVED PLAN: {brand}, week {st["week"]}, version {v}.\nTHE POST (build the brief for exactly this):\n{json.dumps(post, ensure_ascii=False)}\n\n'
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
    bad += [d['problem'] for d in brand_ctx.facts_guard(texts, ctx)]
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

def precheck(brand, design_file, level='look-test'):
    """The checks that run BEFORE the reviewers (facts guard, own photos, engine render), on a design the art director is
    still working on. Costs no fix and no review; makes only a debug render marked NOT FOR DELIVERY. Both acceptance runs
    of 9 Dec 2026 lost a fix to a check like this (a 21 px line, a re-written phone number)."""
    d = json.load(open(design_file, encoding='utf-8'))
    posts, caption = d.get('posts') or [], d.get('caption') or ''
    ctx = brand_ctx.context(brand, level)
    problems = [x['problem'] for x in brand_ctx.facts_guard(engine_texts(posts) + [caption], ctx)]
    problems += [f'photo {p["photo"]} is not in the brand\'s own photos' for p in posts if p.get('photo') and p['photo'] not in ctx['photo_ids']]
    problems += [x['problem'] for x in brand_ctx.brand_lead_guard(posts, ctx)]
    name = 'precheck-' + os.path.splitext(os.path.basename(design_file))[0]
    json.dump({'week': f'{brand} precheck (debug)', 'posts': posts}, open(L + f'brands/{brand}/weeks/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    r = subprocess.run([PY, L + 'kit/make.py', brand, name, '--again'], capture_output=True, text=True)
    problems += [l.strip() for l in r.stdout.splitlines() if '<--' in l]
    if r.returncode != 0: problems.append('renderer failed: ' + (r.stdout + r.stderr)[-300:])
    return {'result': 'precheck ok (debug render, not for delivery)' if not problems else 'precheck found problems', 'problems': problems,
            'render': f'brands/{brand}/kit-{name}/', 'look_at': 'open posts/ at full size and small/ at 320 px before answering'}


def engine_texts(posts):
    out = []
    for p in posts:
        out += [str(p.get(k, '')) for k in ('head', 'sub', 'label', 'note', 'cta')] + [' '.join(r) for r in p.get('rings', [])] + [str(x) for x in p.get('foot', [])]
        out += [str(q.get('text', '')) for q in p.get('type_blocks', [])]
    return [re.sub(r'[*|]', ' ', t) for t in out if t]


def build_post(brand, week, pid, cfg=None):
    """Art director: design from the approved brief, render with kit/make.py, technical checks, ONE judges round,
    at most MAX_FIXES fixes each verified, package. Delivered only if every review came from a fresh reviewer."""
    cfg = cfg or config()
    with Lock(brand, week) as lk:
        st = load(brand, week); br = (st or {}).get('briefs', {}).get(pid)
        if not br or br['status'] != 'ready' or not st.get('approved'): raise gate.WorkflowBlocked(f'{brand} {week} {pid}: HELD — no approved plan and ready brief (stages P and B come first)')
        approved_post = next((p for p in version(st, st['approved'])['posts'] if p['id'] == pid), None)
        if not approved_post or approved_post['rev'] != br['rev']: raise gate.WorkflowBlocked(f'{brand} {week} {pid}: HELD — stale brief; run `briefs` for the approved plan first')
        ctx = brand_ctx.context(brand, st.get('level', 'production'))
        have = st['builds'].get(pid)
        if have and have['rev'] == br['rev'] and have['status'] in (READY, LOOK_READY):
            return {'post': pid, 'result': 'already built for this brief; nothing done again', 'files': have['files']}
        brief = json.load(open(wdir(brand, week) + br['file'], encoding='utf-8'))
        fmt = brief['format']
        skills = brand_ctx.catalog('carousel' if fmt == 'carousel' else 'picture')
        system = ('You are Aram\'s ART DIRECTOR AND DESIGNER.\n' + RULES + '\n\n' + read(L + 'skills/aram-art-director/SKILL.md', 20000) + '\n\n'
                  + read(L + 'skills/aram-craft/SKILL.md', 20000) + '\n\n' + brand_ctx.skills_prompt(skills) + '\n\n' + read(L + 'skills/aram-craft/engine-post.md'))
        look = read(L + ctx['b'].get('skill', ''), 9000)
        text = (f'BRAND FACTS, LOOK, VERDICTS:\n{look}\n\nAPPROVED IDENTITY (O5): {json.dumps(ctx["evidence"]["look"], ensure_ascii=False)}\n\nREFERENCE NOTES (O4):\n{ctx["evidence"]["notes"]}\n\n'
                f'brand.json: {json.dumps(ctx["b"], ensure_ascii=False)}\n\nTHE APPROVED BRIEF (keep its facts and promise):\n{json.dumps(brief, ensure_ascii=False)}\n\n'
                'Look at the attached images: the approved photo first (if any), then this brand\'s saved references. Develop THREE genuinely different compositions '
                '(not colour variations) from this brand\'s identity, compare them against the brief and the references, choose one, and record all three with the reason in "decisions". '
                'Never select or recolour a package or another brand\'s layout.\n'
                'STRICT (owner, 9 Dec 2026): the brand colours and the references LEAD. Use ONLY these colours: ' + ', '.join(sorted(brand_ctx.palette(ctx['b']))) + '. '
                'Every post object carries "ref": {"file": the saved reference file it builds on, "takes": the ONE concrete device taken from it (not a general rule like "flat field")}; '
                'different posts of a week take different devices.\n'
                'Return {"posts": [engine post objects for kit/make.py, one per picture/slide, names "<id>" or "<id>-1".."<id>-3"], "caption", "own_wording": [...], '
                '"decisions": {"alternatives": [{"name", "reading_order", "weakness"} x3], "chosen", "reason"}}.')
        photo = (brief.get('photo') or {}).get('id')
        originals = [ctx['photos_dir'] + photo + '.jpg'] if photo else []
        imgs = originals + ctx['evidence']['images']
        n_calls = len(aram_model.CALLS)
        lk.release()   # the state is read; models and rendering run without the lock, so the posts of one week can be built at the same time
        design = aram_model.ask(system, text, imgs, purpose='design', cwd=L)
        base = f'flow-{week}-{pid}-{br["rev"]}'; name = base; n = 0
        while os.path.exists(L + f'brands/{brand}/kit-{name}/posts') and not (have and have.get('week_file', '').endswith(name + '.json')):
            n += 1; name = f'{base}-{n}'   # a folder from an earlier attempt is never overwritten
        steps, fixes, judges, judge_defects, review_calls = [], 0, None, [], []
        review_context = json.dumps({'approved_brief': brief, 'approved_identity': ctx['evidence']['look'], 'brand_facts': look, 'caption': None}, ensure_ascii=False)
        while True:
            posts = design.get('posts') or []
            caption = design.get('caption') or brief.get('caption', '')
            defects = list(brand_ctx.facts_guard(engine_texts(posts) + [caption], ctx)) + brand_ctx.brand_lead_guard(posts, ctx)
            used = {x for p in posts for x in (p.get('photo'), (p.get('inset') or {}).get('photo')) if x}
            if used - set(ctx['photo_ids']): defects.append({'element': 'photo', 'problem': f'not this brand\'s approved photos: {sorted(used - set(ctx["photo_ids"]))}', 'fix': 'use the brief\'s photo'})
            if brief.get('needs_picture') and photo and photo not in used: defects.append({'element': 'photo', 'problem': f'the brief names {photo}, the design does not use it', 'fix': f'use {photo}'})
            pngs, smalls, ran, verdict = [], [], ['facts guard (numbers, prices, «ԵՒ», image and caption)', 'own-photo check'], None
            if not posts: defects.append({'element': 'engine', 'problem': 'No post objects returned', 'fix': 'return the engine posts'})
            if not defects:
                wf = L + f'brands/{brand}/weeks/{name}.json'
                json.dump({'week': f'{brand} flow {week} {pid} (plan v{br["plan_v"]}, brief {br["rev"]})', 'posts': posts}, open(wf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                r = subprocess.run([PY, L + 'kit/make.py', brand, name, '--again'], capture_output=True, text=True, env=dict(os.environ, ARAM_PNG='1', ARAM_STAGE='flow-build'))
                K = L + f'brands/{brand}/kit-{name}/'
                pngs = [K + f'posts/{p["name"]}.png' for p in posts if os.path.exists(K + f'posts/{p["name"]}.png')]
                smalls = quality.phone_copies(pngs)
                ran.append('kit/make.py automatic checks: ' + next((l for l in r.stdout.splitlines() if l.startswith('CHECKS')), 'no result'))
                flags = [{'element': 'text', 'problem': l.strip(), 'fix': 'move or resize the flagged text'} for l in r.stdout.splitlines() if '<--' in l]
                defects += flags or ([{'element': 'engine', 'problem': 'Renderer failed: ' + (r.stdout + r.stderr)[-400:], 'fix': 'fix the engine post objects'}]
                                     if r.returncode != 0 or len(pngs) != len(posts) else [])
            if pngs and not defects:
                ctx_text = review_context.replace('"caption": null', '"caption": ' + json.dumps(caption, ensure_ascii=False).replace('"approved_identity"', '"named_references": ' + json.dumps({p.get('name'): p.get('ref') for p in posts}, ensure_ascii=False) + ', "brand_palette": ' + json.dumps(sorted(brand_ctx.palette(ctx['b']))) + ', "approved_identity"', 1))
                if judges is None:                                   # ONE judges round for this version
                    judges, scores = {}, {}
                    for role, dims in quality.roles_for(fmt).items():
                        s_, t_ = quality.judge_prompt(role, dims, len(pngs), ctx_text)
                        rv = aram_model.ask(s_, t_, quality.images_for(role, pngs, smalls, originals, ctx['evidence']['images']), purpose='judge-' + role, cwd=L)
                        review_calls.append(aram_model.CALLS[-1][0])
                        judges[role] = rv
                        d_, sc = quality.review_defects(rv, len(pngs), dims, role)
                        defects += d_
                        for i, x in sc.items():
                            for k, v in x.items(): scores.setdefault(i, {}).setdefault(k, []).extend(v)
                    defects += quality.threshold_defects(scores, len(pngs))
                    judge_defects = list(defects)
                    ran.append(f'judges round ({", ".join(judges)}; backends {sorted(set(review_calls))}): ' + ('pass' if not defects else f'{len(defects)} defects'))
                else:                                                # after a fix: one verification of every judge defect + the full rubric again
                    s_, t_ = quality.verify_prompt(len(pngs), ctx_text, judge_defects)
                    verdict = aram_model.ask(s_, t_, pngs + smalls, purpose='verify', cwd=L)
                    review_calls.append(aram_model.CALLS[-1][0])
                    d_, sc = quality.review_defects(verdict, len(pngs), tuple(quality.DIMENSIONS), 'verify')
                    open_ = [v for v in (verdict.get('verified') or []) if isinstance(v, dict) and v.get('resolved') is not True] if isinstance(verdict, dict) else []
                    if isinstance(verdict, dict) and len(verdict.get('verified') or []) < len(judge_defects): d_.append({'element': 'verify', 'problem': 'not every judge defect was verified', 'fix': 'verify each'})
                    defects = d_ + [{'element': 'verify', 'problem': f'judge defect still open: {v.get("defect")}', 'fix': str(v.get('evidence'))} for v in open_] + quality.threshold_defects(sc, len(pngs))
                    ran.append(f'verification after fix {fixes} ({aram_model.CALLS[-1][0]}): ' + ('pass' if not defects else f'{len(defects)} defects'))
            steps.append({'attempt': fixes + 1, 'week_file': f'brands/{brand}/weeks/{name}.json', 'checks_ran': ran, 'defects': defects, 'verification': verdict})
            if not defects or fixes == quality.MAX_FIXES: break
            fixes += 1
            fixed = aram_model.ask(system, text + f'\n\nYour design:\n{json.dumps({"posts": posts, "caption": caption}, ensure_ascii=False)}\n\nDefects found in the exported picture:\n{json.dumps(defects, ensure_ascii=False)}\n\n'
                                   'Resolve every named defect; if concept or brand fails, redesign the composition, not just margins. Return {"posts": [...], "caption", "decisions"}.', (pngs + smalls) or imgs, purpose='fix', cwd=L)
            design['posts'] = fixed.get('posts', posts); design['caption'] = fixed.get('caption', caption); design.setdefault('fix_decisions', []).append(fixed.get('decisions'))
        lk.acquire(); st = load(brand, week)   # write back on the CURRENT state: another post may have finished meanwhile
        backends = sorted({b for b, _ in aram_model.CALLS[n_calls:]})
        fresh = quality.independent(review_calls)
        passed = bool(pngs) and not defects and judges is not None
        look_test = st.get('level') == 'look-test'
        status = (('held: the reviews were not from fresh reviewers (' + ', '.join(sorted(set(review_calls))) + '); a real review round is required' if passed and not fresh else
                   (LOOK_READY if look_test else READY) if passed else 'held: defects left after the allowed fixes'))
        pkg = wdir(brand, week) + f'package/{pid}-{br["rev"]}/'; os.makedirs(pkg, exist_ok=True)
        files = []
        for p in pngs: shutil.copy(p, pkg + os.path.basename(p)); files.append(os.path.relpath(pkg + os.path.basename(p), L))
        for s in smalls:
            if os.path.exists(s): shutil.copy(s, pkg + os.path.basename(s))
        open(pkg + 'caption.txt', 'w', encoding='utf-8').write(caption)
        json.dump(design, open(pkg + 'design.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        json.dump({'judges': judges, 'verification': steps[-1].get('verification'), 'review_backends': review_calls}, open(pkg + 'reviews.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        st['builds'][pid] = {'rev': br['rev'], 'plan_v': br['plan_v'], 'model': ANSWERS or ', '.join(backends), 'brief': br['file'], 'week_file': f'brands/{brand}/weeks/{name}.json', 'editable_source': f'brands/{brand}/kit-{name}/index.html',
                             'files': files, 'caption': caption, 'fixes': fixes, 'steps': steps, 'reviews': os.path.relpath(pkg + 'reviews.json', L), 'review_backends': review_calls,
                             'own_wording': design.get('own_wording'), 'decisions': design.get('decisions'), 'status': status, 'defects_left': defects}
        if status == READY:
            k = f'publish:{brand}:{week}:{pid}:{br["rev"]}'
            media = [{'type': 'photo', 'media': f, **({'caption': caption} if i == 0 else {})} for i, f in enumerate(files)]
            send(st, f'post:{pid}:{br["rev"]}', {'method': 'sendMediaGroup' if len(files) > 1 else 'sendPhoto', 'chat_id': st.get('chat_id'), **({'media': media} if len(files) > 1 else {'photo': files[0], 'caption': caption}),
                 'then': {'method': 'sendMessage', 'text': 'Հրապարակե՞լ այս փոստը։', 'reply_markup': {'inline_keyboard': [[{'text': '✅ Հրապարակել', 'callback_data': k}]]}}}, to='brand', post=pid)
        elif status == LOOK_READY:
            send(st, f'look:{pid}:{br["rev"]}', {'method': 'sendMediaGroup', 'chat_id': cfg.get('owner_chat_id'), 'media': [{'type': 'photo', 'media': f} for f in files],
                 'then': {'method': 'sendMessage', 'text': f'{brand}: LOOK TEST. Is this the brand\'s look? Record the owner\'s answer with `aram_flow.py approve-look {brand}`. Not for publishing.'}}, to='owner', post=pid)
        log(st, 'build', post=pid, rev=br['rev'], status=status, fixes=fixes, backends=backends)
        save(st)
        return {'post': pid, 'result': status, 'files': files, 'checks': steps[-1]['checks_ran'], 'defects_left': defects}


def onboarding(brand):
    """O1–O6: done or missing, and what to do next. Production starts only when all six are done."""
    rep, d = gate.report(L, brand)
    first = next((x for x in rep if not x[1]), None)
    return {'brand': brand, 'stages': [{'stage': s_, 'done': ok, 'missing': why} for s_, ok, why in rep],
            'allowed': 'production' if not first else 'look-test (one post, owner\'s look approval only)' if first[0] == gate.STAGES[5] else 'nothing: complete ' + first[0],
            'next': 'none' if not first else f'{first[0]}: {first[2]} (WORKFLOW.md stage O, skills/aram-onboarding/SKILL.md)'}


def approve_look(brand, week, words_file, verdict, accept_held=False):
    """O6: record the OWNER's verdict on a finished look test, with her own words saved in the brand folder.
    accept_held: the owner saw a look test that the reviewers HELD (it went through the whole chain but stayed under the bar)
    and accepts the look anyway. Only with her words; the held status and its open defects are recorded next to the approval."""
    st = load(brand, week)
    if not st or st.get('level') != 'look-test': raise gate.WorkflowBlocked(f'{brand} {week}: not a look-test run')
    built = [b for b in st['builds'].values() if b['status'] == LOOK_READY or (accept_held and b['status'].startswith('held') and b.get('files'))]
    if not built: raise gate.WorkflowBlocked(f'{brand} {week}: no finished look test (it must pass the full chain and its reviews first)')
    words = open(words_file, encoding='utf-8').read().strip()
    if not words: raise gate.WorkflowBlocked('the owner\'s words are empty; record exactly what she said')
    dst = f'brands/{brand}/onboarding/owner-look-{week}.txt'; os.makedirs(L + os.path.dirname(dst), exist_ok=True)
    open(L + dst, 'w', encoding='utf-8').write(words + '\n')
    p = L + f'brands/{brand}/onboarding.json'; d = json.load(open(p, encoding='utf-8'))
    files = [f for b in built for f in b['files']]
    d['approval'] = {'status': verdict, 'by': 'owner', 'at': now_iso(), 'verdict': words[:300], 'words_file': dst, 'run': week,
                     'accepted_held': bool(accept_held and any(b['status'] != LOOK_READY for b in built)),
                     'test_images': files, 'phone_images': [f[:-4] + '-320w.png' for f in files], 'reviews': [b['reviews'] for b in built]}
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with Lock(brand, week):
        st = load(brand, week); log(st, 'look-verdict', verdict=verdict, words_file=dst); save(st)
    return {'brand': brand, 'look': verdict, 'recorded': dst, 'production_allowed': verdict == 'approved' and onboarding(brand)['allowed'] == 'production'}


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
    x = s.add_parser('onboarding'); x.add_argument('brand')
    x = s.add_parser('request'); x.add_argument('brand'); x.add_argument('--format', required=True); x.add_argument('--idea'); x.add_argument('--look-test', action='store_true'); x.add_argument('--answers')
    x = s.add_parser('run-sunday'); x.add_argument('--now'); x.add_argument('--brand', action='append'); x.add_argument('--answers')
    x = s.add_parser('update'); x.add_argument('file'); x.add_argument('--answers')
    x = s.add_parser('briefs'); x.add_argument('brand'); x.add_argument('week'); x.add_argument('--answers')
    x = s.add_parser('build'); x.add_argument('brand'); x.add_argument('week'); x.add_argument('post'); x.add_argument('--answers')
    x = s.add_parser('approve-look'); x.add_argument('brand'); x.add_argument('week'); x.add_argument('--words', required=True); x.add_argument('--verdict', required=True, choices=['approved', 'rejected']); x.add_argument('--accept-held', action='store_true', help='the owner saw a HELD look test and accepts the look anyway')
    x = s.add_parser('precheck'); x.add_argument('brand'); x.add_argument('design'); x.add_argument('--level', default='look-test')
    x = s.add_parser('show'); x.add_argument('brand'); x.add_argument('week')
    A = a.parse_args()
    if getattr(A, 'answers', None): use_answers(A.answers)
    try:
        if A.cmd == 'onboarding': res = onboarding(A.brand)
        elif A.cmd == 'request': res = request(A.brand, [f.strip() for f in A.format.split(',')], A.idea, A.look_test)
        elif A.cmd == 'run-sunday':
            now = dt.datetime.fromisoformat(A.now) if A.now else None
            if now and not now.tzinfo: now = now.replace(tzinfo=ZoneInfo('Asia/Yerevan'))
            res = run_sunday(now, A.brand)
        elif A.cmd == 'update': res = handle_update(json.load(sys.stdin if A.file == '-' else open(A.file, encoding='utf-8')))
        elif A.cmd == 'briefs': res = make_briefs(A.brand, A.week)
        elif A.cmd == 'build': res = build_post(A.brand, A.week, A.post)
        elif A.cmd == 'precheck': res = precheck(A.brand, A.design, A.level)
        elif A.cmd == 'approve-look': res = approve_look(A.brand, A.week, A.words, A.verdict, A.accept_held)
        else: res = chain(A.brand, A.week)
    except gate.WorkflowBlocked as exc:
        print(json.dumps({'result': 'HELD', 'why': str(exc)}, ensure_ascii=False, indent=1)); sys.exit(2)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    rs = res if isinstance(res, list) else [res]
    if any(str((r or {}).get('result', '')).startswith('held') for r in rs if isinstance(r, dict)): sys.exit(2)

