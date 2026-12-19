import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/codex-efficiency-plus/scripts'
sys.path.insert(0, str(SCRIPTS))
from layout_audit import audit
from visual_evidence import index
from trace_summary import summarize


class VisualTests(unittest.TestCase):
    def fixture(self):
        return {'viewport':[0,0,800,600], 'elements':{
            'target':{'rect':[0,0,40,40], 'visible':True, 'axis_aligned':True},
            'button':{'rect':[40,0,80,40], 'visible':True, 'axis_aligned':True, 'text_fits':True}},
            'checks':[{'kind':'viewport','ids':['button']},{'kind':'disjoint','ids':['button','target']},
                      {'kind':'text_fits','ids':['button']}]}

    def test_correct_edge_contact(self):
        self.assertEqual(audit(self.fixture())['pass'], 3)

    def test_known_faults(self):
        s=self.fixture()
        s['elements']['button'].update(rect=[-1,0,80,40], text_fits=False)
        self.assertEqual(audit(s)['fail'], 3)

    def test_unknown_not_pass(self):
        s=self.fixture()
        s['elements']['button'].pop('axis_aligned')
        s['elements']['button'].pop('text_fits')
        self.assertEqual(audit(s)['unverified'],3)

    def test_missing_and_hidden(self):
        s=self.fixture()
        del s['elements']['target']
        s['elements']['button']['visible']=False
        r=audit(s)
        self.assertEqual((r['fail'],r['unverified']), (2,1))

    def test_inside_and_zero_area(self):
        s=self.fixture()
        s['checks']=[{'kind':'inside','ids':['target','button']}]
        self.assertEqual(audit(s)['fail'],1)
        s['elements']['target']['rect']=[41,1,1,1]
        self.assertEqual(audit(s)['pass'],1)
        s['elements']['target']['rect']=[41,1,0,1]
        self.assertEqual(audit(s)['fail'],1)

    def test_invalid_fixtures(self):
        s=self.fixture()
        s['elements']['button']['rect']=[0,0,float('nan'),1]
        with self.assertRaises(ValueError):
            audit(s)
        s=self.fixture()
        s['checks']=[]
        with self.assertRaises(ValueError):
            audit(s)

    def test_cli_batch(self):
        with tempfile.TemporaryDirectory() as d:
            p,q=Path(d)/'a.json',Path(d)/'b.json'
            p.write_text(json.dumps(self.fixture()))
            s=self.fixture()
            s['elements']['button']['text_fits']=False
            q.write_text(json.dumps(s))
            r=subprocess.run([sys.executable,str(SCRIPTS/'layout_audit.py'),str(p),str(q)],capture_output=True,text=True)
            self.assertEqual(r.returncode,1)
            self.assertEqual([x['fail'] for x in json.loads(r.stdout)['snapshots']],[0,1])

    def test_exact_duplicate_only(self):
        with tempfile.TemporaryDirectory() as d:
            p,q,r=[Path(d)/n for n in ('p.png','q.png','r.png')]
            p.write_bytes(b'abc');q.write_bytes(b'abc');r.write_bytes(b'abd')
            out=index([p,q,r])
            self.assertEqual(out['identical_content_groups'],[[1,2]])
            self.assertEqual(out['distinct_byte_contents'],2)
            self.assertEqual(q.read_bytes(),b'abc')
            self.assertNotIn(str(p),json.dumps(out))


class TraceTests(unittest.TestCase):
    def test_family_and_structured_images(self):
        rows=[
            {'type':'function_call','name':'mcp__roblox__execute_luau','call_id':'1','arguments':'private'},
            {'type':'function_call_output','call_id':'1','output':[{'type':'image','data':'private pixels'}]},
            {'type':'function_call','name':'view_image','call_id':'2','arguments':'private path'},
            {'type':'function_call','name':'private_name','call_id':'3','arguments':'not image'},
        ]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'r.jsonl'
            p.write_text('\n'.join(json.dumps({'type':'response_item','payload':r}) for r in rows))
            out=summarize(p)
            self.assertEqual(out['name_based_tool_families'],{'studio_named':1,'image_named':1,'other':1})
            self.assertEqual(out['structured_tool_image_items'],1)
            self.assertEqual(out['family_input_bytes']['studio_named'],7)
            self.assertNotIn('private',json.dumps(out))

class MeshTests(unittest.TestCase):
    def test_exact_coordinate_duplicates(self):
        from types import SimpleNamespace as N
        from blender_mesh_audit import coincident_face_candidates
        mesh=N(vertices=[N(co=v) for v in [(0,0,0),(1,0,0),(0,1,0),(0,0,0),(0,1,0),(1,0,0),(0,0,1)]],
               polygons=[N(vertices=v) for v in [(0,1,2),(3,4,5),(0,1,6)]])
        self.assertEqual(coincident_face_candidates(mesh),1)
