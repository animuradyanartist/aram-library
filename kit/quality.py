"""The ONE quality system (WORKFLOW.md stage R, skills/aram-review/SKILL.md).

Order for every rendered version:
  1 technical   kit/make.py automatic checks (EDGE, SMALL, BIG/TINY-HEAD, UPPER-ԵՎ, OVERLAP, FIT; MISSING-GLYPH and ARM-* before
                rendering; FONT-LOAD / FONT-SUBST from the browser's own record of which font drew each letter) + facts guard + own-photo check
  2 judges      ONE round per version: five fresh reviewers (feed stranger, typographer, photo editor, fact and language
                checker, art director); a simple post has no photo, so two (fact and language checker, art director)
  3 fix         at most MAX_FIXES design fixes, each followed by ONE verification that re-scores the whole rubric and
                checks every judge defect individually
Pass = every rubric dimension of every slide scored with concrete visible evidence, critical dimensions ≥ 9, the rest ≥ 8,
mean ≥ 9 per slide, no open defect, and every review came from a fresh reviewer (not the designer, not authored answers).
A score alone is not evidence; a review without observations does not count.
"""
import json, math
from PIL import Image

DIMENSIONS = {
    'hook': 'Specific message clear to a stranger in two seconds at 320 px.',
    'concept': 'One original visual idea explains the message; not decoration, not a template.',
    'brand': "This brand's own recorded visual language; could not be mistaken for another brand recoloured.",
    'composition': 'Intentional hierarchy, scale, negative space and optical balance; text on the calm zone, faces and hands free.',
    'typography': 'Readable distinctive type, meaningful line breaks, correct Armenian marks («՞ ։ ՝», capitals by hand, no «ԵՒ»), one slanted word at most.',
    'craft': 'Precise alignment, contrast, crop and toning; the photo keeps its colour; every drawn line on a real edge; no cheap effects.',
    'copy_truth': 'Natural accurate copy and caption; every fact in the brand facts; nothing implied that is not known; imagery tells the truth.',
    'action': 'A relevant next action or useful takeaway, legible but not louder than the main idea.',
    'format': 'The format earns its use; carousel slides each add new information and read as one series.',
}
CRITICAL = {'hook', 'concept', 'brand', 'copy_truth'}
FLOOR, CRITICAL_FLOOR, MEAN_FLOOR = 8, 9, 9
MAX_FIXES = 2

ROLES = {
    'feed': ('FEED STRANGER', 'phone', ('hook', 'action'),
             'You see only the 320 px copies, as in a feed. What is understood in two seconds, the eye order, what is unreadable, would the cover make one swipe.'),
    'type': ('TYPOGRAPHER', 'both', ('typography', 'craft'),
             'Hierarchy (three levels at most), headline size within the brand\'s range (default 56–92 px; giant headlines were rejected), line breaks at meaning, spacing, punctuation and Armenian marks, type crossing an object. '
             'The face is the brand\'s recorded typography (context "typography"): every letter and mark in that face, none from another font (a mark that looks lighter, smaller or of another design is a substitution); '
             'leading in the middle, lines and marks never touching, not loose (owner: Bebas 1.00 … Olive 1.16); tracking even; the Latin partner matching; capitals typed, never «ԵՒ».'),
    'photo': ('PHOTO EDITOR', 'both+originals', ('composition', 'craft'),
              'Compare the posts with the untouched source photos: muddy toning, crop, text on the calm zone, whether every drawn shape tells the truth about the picture.'),
    'facts': ('FACT AND LANGUAGE CHECKER', 'both', ('copy_truth', 'action'),
              'Every phrase on the image and in the caption against the brief and the brand facts; natural Armenian, spelling, anything implied that is not known.'),
    'art': ('ART DIRECTOR', 'both+refs', ('concept', 'brand', 'composition', 'format', 'hook'),
            "The posts beside this brand's own saved references and recorded look: one idea per post or just a headline on a ground; would they sit beside the references or look plainer; "
            'the weakest picture and the ONE change that raises each most. Rejected by the owner so far: giant headlines, ivory field with a photo in a circle, a whole week in '
            'black and white, colour-grade moods, script fonts with frames and ornaments, template-looking gradients, phone mock-ups, one brand\'s look recoloured for another.'),
}
SIMPLE_EXTRA = {'facts': ('typography',), 'art': ('craft', 'typography', 'action')}   # a simple post has two reviewers; together they still cover every dimension


def roles_for(fmt):
    keys = ('facts', 'art') if fmt == 'simple' else tuple(ROLES)
    out = {k: ROLES[k][2] + (SIMPLE_EXTRA.get(k, ()) if fmt == 'simple' else ()) for k in keys}
    covered = {d for v in out.values() for d in v}
    assert covered == set(DIMENSIONS), covered ^ set(DIMENSIONS)
    return out


def phone_copies(pngs):
    """The phone check copy: 320 px WIDE, next to each PNG (`<name>-320w.png`)."""
    out = []
    for p in pngs:
        dst = p[:-4] + '-320w.png'
        with Image.open(p) as im:
            im.convert('RGB').resize((320, round(320 * im.height / im.width)), Image.LANCZOS).save(dst)
        out.append(dst)
    return out


def _schema(dims):
    return ('Return ONE JSON object: {"ok": true|false, "seen_at": ["full", "320"], "first_seen": "<what you noticed first at 320 px>", '
            '"slides": [{"slide": 1, "scores": {' + ', '.join(f'"{d}": {{"score": 0-10, "evidence": "<concrete visible observation>"}}' for d in dims) +
            '}, "defects": [{"element", "problem", "fix"}]}], "defects": [<whole-series defects>]}. One entry per slide, every listed dimension scored. '
            'Scale: 5-6 generic but usable; 7 clean; 8 strong but ordinary; 9 distinctive and highly resolved; 10 exceptional. Do not inflate to meet a target. '
            '"ok" true only if you found no defect.')


def judge_prompt(role, dims, n, context):
    title, sees, _, duty = ROLES[role]
    imgs = {'phone': f'{n} images: each slide at 320 px wide.',
            'both': f'{2 * n} images: {n} slides at full size (1080x1350), then the same {n} at 320 px wide.',
            'both+originals': f'{2 * n} slide images (full size, then 320 px), then the untouched source photo(s).',
            'both+refs': f'{2 * n} slide images (full size, then 320 px), then this brand\'s saved reference images.'}[sees]
    system = (f'You are a fresh, strict {title} reviewing a finished Instagram post for a professional studio. You did not design it. '
              'Judge only what you can see in the attached images and read in the context. Armenian text must be read letter by letter.')
    text = (f'{duty}\nImages: {imgs}\nRubric (score only these): ' + json.dumps({d: DIMENSIONS[d] for d in dims}, ensure_ascii=False) +
            f'\nContext (brief, approved identity, facts, caption):\n{context}\n\n' + _schema(dims))
    return system, text


def verify_prompt(n, context, judge_defects):
    system = 'You are a fresh, strict ART DIRECTOR verifying a revised Instagram post. You did not design it.'
    text = (f'{2 * n} images: {n} slides at full size, then the same at 320 px wide. Context:\n{context}\n\n'
            'Verify EACH earlier judge defect individually (resolved or not, with visible evidence), then re-score the whole rubric: '
            + json.dumps(DIMENSIONS, ensure_ascii=False) + '\nEarlier defects:\n' + json.dumps(judge_defects, ensure_ascii=False) + '\n\n'
            + _schema(tuple(DIMENSIONS)) + ' Add "verified": [{"defect", "resolved": true|false, "evidence"}].')
    return system, text


def images_for(role, full, phone, originals, refs):
    sees = ROLES[role][1] if role in ROLES else 'both'
    return {'phone': phone, 'both': full + phone, 'both+originals': full + phone + originals, 'both+refs': full + phone + refs}[sees]


def _d(element, problem, fix='Inspect the export and correct the visible problem.'):
    return {'element': element, 'problem': problem, 'fix': fix}


def review_defects(review, n, dims, name='review'):
    """Defects of one review: its own reported defects, plus any missing evidence, plus any score under the floor."""
    if not isinstance(review, dict): return [_d(name, 'No valid review was returned; hold and obtain a real review.')], {}
    issues, scores = [], {}
    if review.get('seen_at') != ['full', '320'] and not (name.startswith('feed') and review.get('seen_at') in (['320'], ['full', '320'])):
        issues.append(_d(name, 'The review does not state it looked at full size and 320 px.'))
    if not isinstance(review.get('first_seen'), str) or not review['first_seen'].strip(): issues.append(_d(name, 'Missing first-glance observation.'))

    def take(v, where):
        if not isinstance(v, list): issues.append(_d(where, 'Missing defects list.')); return
        for x in v:
            ok = isinstance(x, dict) and all(isinstance(x.get(k), str) and x[k].strip() for k in ('element', 'problem', 'fix'))
            issues.append(dict(x, element=f'{name}: {x["element"]}') if ok else _d(where, 'Malformed defect (element, problem, fix required).'))
    take(review.get('defects'), name)
    slides = review.get('slides')
    if not isinstance(slides, list) or len(slides) != n:
        return issues + [_d(name, f'Every one of the {n} slides needs a scored review.')], scores
    for i, s in enumerate(slides, 1):
        where = f'{name} slide {i}'
        if not isinstance(s, dict) or s.get('slide') != i: issues.append(_d(where, 'Invalid slide index.')); continue
        take(s.get('defects'), where)
        sc = s.get('scores')
        if not isinstance(sc, dict) or set(sc) != set(dims): issues.append(_d(where, f'All of {list(dims)} must be scored.')); continue
        for k, row in sc.items():
            v, ev = (row.get('score'), row.get('evidence')) if isinstance(row, dict) else (None, None)
            if type(v) not in (int, float) or not math.isfinite(v) or not 0 <= v <= 10 or not isinstance(ev, str) or not ev.strip():
                issues.append(_d(f'{where} {k}', 'Invalid score or no visible evidence.')); continue
            scores.setdefault(i, {}).setdefault(k, []).append((v, ev))
    if review.get('ok') is not True and not issues:
        issues.append(_d(name, 'The reviewer did not pass the post but named no defect; hold until a concrete defect is given.'))
    return issues, scores


def threshold_defects(scores, n):
    """Per slide: every dimension scored; lowest score per dimension ≥ its floor; mean of those ≥ MEAN_FLOOR."""
    out = []
    for i in range(1, n + 1):
        s = scores.get(i, {})
        miss = set(DIMENSIONS) - set(s)
        if miss: out.append(_d(f'slide {i}', f'not scored by any reviewer: {sorted(miss)}')); continue
        low = {k: min(v, key=lambda x: x[0]) for k, v in s.items()}
        for k, (v, ev) in low.items():
            floor = CRITICAL_FLOOR if k in CRITICAL else FLOOR
            if v < floor: out.append(_d(f'slide {i} {k}', f'{v}/10, below {floor}: {ev}', 'Resolve this weakness; if the concept is weak, redesign the composition.'))
        mean = sum(v for v, _ in low.values()) / len(low)
        if mean < MEAN_FLOOR: out.append(_d(f'slide {i}', f'mean {mean:.2f}/10 is below {MEAN_FLOOR}', 'Raise the weakest dimensions.'))
    return out


FRESH = ('api', 'cli', 'handoff')


def independent(calls):
    """Reviews count only from a fresh reviewer: a new API/CLI process, or a separate handoff answer. Authored answers never count."""
    return bool(calls) and all(b in FRESH for b in calls)


def judges_markdown(fmt, files, brand_refs='brands/<brand>/refs/deep/', phone='`*-320w.png` beside each file', originals=''):
    """The same five roles as text, for an agent that runs the judges itself (e.g. as fresh subagents), with the same rubric."""
    t = f'# Judges for this version ({fmt}): ONE round, fresh reviewers who did not design it\n\nFiles: {", ".join(files)}. Phone copies (320 px wide): {phone}. Source photos: {originals or "none"}.\n'
    for role, dims in roles_for(fmt).items():
        title, sees, _, duty = ROLES[role]
        t += f'\n## {title}\nSees: {sees} (references: {brand_refs}).\n{duty}\nScore 0–10 with visible evidence: {", ".join(dims)}.\n'
    t += (f'\nPass: critical {sorted(CRITICAL)} ≥ {CRITICAL_FLOOR}, the rest ≥ {FLOOR}, mean ≥ {MEAN_FLOOR} per slide, no open defect. '
          'Record every review verbatim in the build state; never write a review for a reviewer.\n')
    return t
