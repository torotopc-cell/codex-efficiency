from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as N
import json
import sys
import unittest
from test_measurement import ROOT
sys.path.insert(0,str(ROOT/'skills'/'codex-efficiency-plus'/'scripts'))
from asset_inputs import snapshot, compare
from blender_mesh_audit import audit, metrics


class AssetSnapshot(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        (self.root/'model.py').write_text('one');(self.root/'out.glb').write_bytes(b'GLB')
        self.manifest={'jobs':[{'id':'one','inputs':['model.py'],'outputs':['out.glb'],'settings':{'version':'a'}}]}
    def snap(self):return snapshot(self.root,self.manifest)
    def test_equal_declared(self):
        a=self.snap();self.assertEqual(compare(a,self.snap())['jobs']['one']['observed'],'same_declared_files_and_settings')
    def test_input_change(self):
        a=self.snap();(self.root/'model.py').write_text('two');self.assertIn({'changed_inputs':['model.py']},compare(a,self.snap())['jobs']['one']['reasons'])
    def test_output_change(self):
        a=self.snap();(self.root/'out.glb').write_bytes(b'new');self.assertIn({'changed_outputs':['out.glb']},compare(a,self.snap())['jobs']['one']['reasons'])
    def test_missing_never_same(self):
        (self.root/'out.glb').unlink();a=self.snap();self.assertEqual(compare(a,a)['jobs']['one']['observed'],'changed_or_incomplete')
    def test_setting_change(self):
        a=self.snap();self.manifest['jobs'][0]['settings']['version']='b';self.assertIn('settings_changed',compare(a,self.snap())['jobs']['one']['reasons'])
    def test_traversal(self):
        self.manifest['jobs'][0]['inputs']=['../outside'];self.assertRaises(ValueError,self.snap)
    def test_directory_and_duplicates(self):
        (self.root/'dir').mkdir();self.manifest['jobs'][0]['inputs']=['dir'];self.assertRaises(ValueError,self.snap)
        self.manifest['jobs'][0]['inputs']=['model.py','model.py'];self.assertRaises(ValueError,self.snap)
    def test_malformed_snapshot(self):self.assertRaises(ValueError,compare,{},self.snap())
    def test_new_removed(self):
        a=self.snap();self.manifest['jobs'][0]['id']='two';r=compare(a,self.snap());self.assertEqual(r['removed_jobs'],['one']);self.assertIn('new_job',r['jobs']['two']['reasons'])


def fixture():
    mesh=N(vertices=[N(co=(1,2,3)),N(co=(float('inf'),0,1))],polygons=[N(area=1),N(area=0),N(area=float('nan'))],loop_triangles=[0]*4,uv_layers=[N(name='UV')],materials=[N(name='M'),None],calc_loop_triangles=lambda:None)
    cleared=[]; obj=N(name='prop',type='MESH',evaluated_get=lambda graph:N(to_mesh=lambda **kw:mesh,to_mesh_clear=lambda:cleared.append(True)))
    scene=N(objects={'prop':obj},frame_current=7);bpy=N(context=N(scene=scene,evaluated_depsgraph_get=lambda:object()),app=N(version_string='mock'))
    return bpy,mesh,cleared


class MeshAudit(unittest.TestCase):
    def test_metrics(self):
        _,mesh,_=fixture();m=metrics(mesh);self.assertEqual((m['triangles'],m['nonfinite_vertices'],m['zero_area_polygons'],m['nonfinite_polygon_areas']),(4,1,1,1));json.dumps(m,allow_nan=False)
    def test_exact_dedup_and_cleanup(self):
        bpy,_,cleared=fixture();r=audit(bpy,['prop','prop']);self.assertEqual(len(r['objects']),1);self.assertEqual(cleared,[True]);self.assertEqual(r['frame'],7)
    def test_cleanup_on_error(self):
        bpy,mesh,cleared=fixture();mesh.calc_loop_triangles=lambda: (_ for _ in ()).throw(RuntimeError('bad mesh'));self.assertRaises(RuntimeError,audit,bpy,['prop']);self.assertEqual(cleared,[True])
    def test_unknown_selection(self):
        bpy,_,cleared=fixture();self.assertRaises(ValueError,audit,bpy,['prop','missing']);self.assertEqual(cleared,[])
