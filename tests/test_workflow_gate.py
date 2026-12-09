import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import workflow_gate as g

class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.b = {"skill":"skills/x/SKILL.md","photos":"photos/x/own","refs":"brands/x/refs/deep"}
        self.manifest = "brands/x/onboarding.json"
        self.d = {"version":1,"brand":"x","research":{"report":"research.md","own_posts":[f"https://example.com/p/{i}" for i in range(40)],"competitors":[f"https://example.com/account/{i}" for i in range(8)]},"draft_plan":"plan.md","references":{"queries":[f"search {i}" for i in range(6)],"items":[{"url":f"https://www.pinterest.com/pin/{i+1}/","file":f"brands/x/refs/deep/{i}.png","principle":"fixture"} for i in range(8)]},"look":dict(source="brand_research_and_references",**{k:"fixture" for k in ("concept","typeface","graphic_device","distinction","colour_logic","layout_rules","carousel_rules","avoid")}),"approval":{"status":"approved","by":"fixture","at":"fixture","verdict":"fixture","test_image":"brands/x/test.png","phone_image":"brands/x/phone.png","review_report":"brands/x/review.md"}}
        for p in ["research.md","plan.md",self.b["skill"],"photos/x/own/index.txt","brands/x/refs/deep/notes.md","brands/x/test.png","brands/x/phone.png","brands/x/review.md"]+[f"photos/x/own/{i}.jpg" for i in range(3)]+[x["file"] for x in self.d["references"]["items"]]:
            self.write(p,"fixture")
    def write(self,p,s):
        p=self.root/p; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s)
    def save(self):
        self.write(self.manifest,json.dumps(self.d))
    def require(self):
        return g.require_ready(self.root,"x",self.b)
    def test_missing_manifest_blocks(self):
        with self.assertRaises(g.WorkflowBlocked): self.require()
    def test_complete_structure(self):
        self.save(); self.assertEqual(len(self.require()["images"]),8)
    def test_research_missing(self):
        self.d["research"]["own_posts"]=[]; self.save()
        with self.assertRaisesRegex(g.WorkflowBlocked,"A1"): self.require()
    def test_references_missing(self):
        self.d["references"]["items"]=[]; self.save()
        with self.assertRaisesRegex(g.WorkflowBlocked,"A4"): self.require()
    def test_legacy_style_blocks(self):
        self.d["look"]["source"]="package"; self.save()
        with self.assertRaisesRegex(g.WorkflowBlocked,"A5"): self.require()
    def test_approval_pending_blocks(self):
        self.d["approval"]["status"]="pending"; self.save()
        with self.assertRaisesRegex(g.WorkflowBlocked,"A6"): self.require()
    def test_new_post_shortcut_blocks(self):
        with self.assertRaises(g.WorkflowBlocked): g.require_weekly_route("dry")
        g.require_weekly_route("none")
