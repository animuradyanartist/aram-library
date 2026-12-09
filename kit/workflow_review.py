"""One role-specific review round, using fresh model requests (not human reviewers)."""
import aram_model
import json

ROLES = {
    "feed": "Two-second feed comprehension at 320 px: hook, eye order, readability.",
    "type": "Typography, language-specific punctuation, hierarchy and alignment at full size.",
    "photo": "Compare crop with original material; truth, image quality, balance and visual evidence.",
    "facts": "Compare every headline and caption with the brief and verified brand facts.",
    "art": "Compare the design with the actual brand reference images; originality, coherence, brand-specific concept and visual craft."
}

def round_once(fmt, brief, facts, caption, full, phone, originals, refs, cwd):
    roles = ("facts","art") if fmt == "simple" else tuple(ROLES)
    results, defects = {}, []
    for role in roles:
        images = phone if role == "feed" else full + phone + (originals if role == "photo" else refs if role == "art" else [])
        review = aram_model.ask("You are a fresh strict Aram reviewer. " + ROLES[role],
            "Brief and facts: " + json.dumps({"brief":brief,"facts":facts,"caption":caption},ensure_ascii=False) +
            "\nReturn {ok: boolean, evidence: concrete visible observations per slide, defects: [{element, problem, fix}]}. Use actual images. Do not pass an unreadable/unknown item.",
            images, purpose="judge-" + role, cwd=cwd)
        results[role] = review
        if not isinstance(review,dict) or not isinstance(review.get("defects"),list) or not review.get("evidence"):
            defects.append({"element":"judge "+role,"problem":"Missing judge evidence","fix":"Hold; obtain an actual review."})
        elif review["defects"]:
            defects.extend(review["defects"])
        elif review.get("ok") is not True:
            defects.append({"element":"judge "+role,"problem":"No explicit pass","fix":"Hold until the reviewer supplies a concrete defect."})
    return results, defects
