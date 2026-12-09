"""Shared visual quality gate. Scores are model estimates, not human validation."""
import json
import math
from PIL import Image

DIMENSIONS = {
    'hook': 'Specific message clear to a stranger in two seconds at 320px.',
    'concept': 'One original visual idea explains the message, not just decoration or a template.',
    'brand': 'Distinct brand-specific visual language, not another brand recoloured.',
    'composition': 'Intentional hierarchy, scale, negative space and optical balance.',
    'typography': 'Distinctive readable type, meaningful breaks and correct punctuation.',
    'craft': 'Precise alignment, contrast, crop and finish; no cheap effects or app UI clutter.',
    'copy_truth': 'Natural accurate copy and caption, no unsupported claims or misleading imagery.',
    'action': 'Relevant next action or useful takeaway; no forced sales CTA.',
    'format': 'Format earns its use; carousel slides add information and form one series.',
}
CRITICAL = {'hook', 'concept', 'brand', 'copy_truth'}
DESIGN_RULES = """Develop three genuinely different concepts before rendering, not colour variations.
Compare message-led typography, a meaningful visual metaphor and a brand-owned evidence-led
composition where appropriate. Record each concept, its reading order, weakness and selection reason.
The chosen visual must explain the message before the caption is read. Do not turn a lesson into
an app UI screenshot unless the UI itself is the subject. Avoid generic cards, meaningless decoration,
and borrowed templates. Use one visual device from this brand's own references.
If the concept fails, redesign the composition, not just its margins. Preserve approved facts,
content, format and material restrictions. Use the available engine primitives intentionally.
"""

def phone_copies(pngs, out):
    copies = []
    for i, path in enumerate(pngs, 1):
        dst = out + f'phone-quality-{i:02d}.png'
        with Image.open(path) as im:
            im.convert('RGB').resize((320, round(320 * im.height / im.width)), Image.LANCZOS).save(dst)
        copies.append(dst)
    return copies

def review_prompt(n, context, language):
    return (f'Review {n} final slide(s). First {n} images are full size, next {n} are 320px wide, same order. '
        f'Language: {language}. Context and source facts:\n{context}\n'
        'Independently judge the actual images against professional brand campaigns, not merely readable templates. '
        'Score EVERY dimension for EVERY slide; assess the whole sequence for format. '
        '5-6 = generic but usable; 7 = clean; 8 = strong but ordinary; 9 = distinctive and highly resolved; 10 = exceptional. '
        'Do not inflate scores to meet a target. Generic card layouts without a visual idea cannot score 9 for concept. '
        'Missing brand reference evidence limits confidence. A simple type-only post can be excellent. '
        'Use concrete visible observations. For low scores, identify the defect and exact remedy; a weak concept needs a new composition. '
        'Rubric: ' + json.dumps(DIMENSIONS) +
        '\nReturn JSON {"ok": true, "seen_at": ["full","320"], "first_seen": "...", '
        '"slides": [{"slide": 1, "scores": {"hook": {"score": 0, "evidence": "..."}}, '
        '"defects": [{"element": "...", "problem": "...", "fix": "..."}]}], "defects": []}. '
        'All dimensions required, one entry for each slide. No blockers or other unresolved defects.')

def defect(element, problem, fix='Inspect the export and correct the visible problem.'):
    return {'element': element, 'problem': problem, 'fix': fix}

def review_defects(review, n):
    """No self-declared pass, missing evidence, or weak slide may bypass the threshold."""
    if not isinstance(review, dict):
        return [defect('review', 'Invalid or missing visual review.')]
    issues = []
    if review.get('seen_at') != ['full', '320']:
        issues.append(defect('review', 'Full and 320px inspection required.'))
    if not isinstance(review.get('first_seen'), str) or not review['first_seen'].strip():
        issues.append(defect('review', 'Missing first-glance observation.'))
    def take(value):
        if not isinstance(value, list):
            issues.append(defect('review', 'Missing defects list.'))
        else:
            for d in value:
                if isinstance(d, dict) and all(isinstance(d.get(k), str) and d[k].strip() for k in ('element','problem','fix')):
                    issues.append(d)
                else:
                    issues.append(defect('review', 'Malformed defect.'))
    take(review.get('defects'))
    slides = review.get('slides')
    if not isinstance(slides, list) or len(slides) != n or n < 1:
        return issues + [defect('review', 'Every exported slide needs a scored review.')]
    for i, slide in enumerate(slides, 1):
        name = f'slide {i}'
        if not isinstance(slide, dict) or type(slide.get('slide')) is not int or slide['slide'] != i:
            issues.append(defect(name, 'Invalid slide index.'))
            continue
        take(slide.get('defects'))
        scores = slide.get('scores')
        if not isinstance(scores, dict) or set(scores) != set(DIMENSIONS):
            issues.append(defect(name, 'All rubric dimensions must be scored.'))
            continue
        values = []
        for key, row in scores.items():
            score = row.get('score') if isinstance(row, dict) else None
            evidence = row.get('evidence') if isinstance(row, dict) else None
            if type(score) not in (int,float) or not math.isfinite(score) or not 0 <= score <= 10 or not isinstance(evidence,str) or not evidence.strip():
                issues.append(defect(f'{name} {key}', 'Invalid score or missing evidence.'))
                continue
            values.append(score)
            floor = 9 if key in CRITICAL else 8
            if score < floor:
                issues.append(defect(f'{name} {key}', f'{score}/10 below {floor}: {evidence}', 'Resolve this weakness; redesign if the concept is weak.'))
        if len(values) == len(DIMENSIONS) and sum(values)/len(values) < 9:
            issues.append(defect(name, f'Average {sum(values)/len(values):.2f}/10 is below 9.', 'Improve the weakest dimensions.'))
    if review.get('ok') is not True:
        issues.append(defect('review', 'Reviewer did not explicitly pass the export.'))
    return issues
