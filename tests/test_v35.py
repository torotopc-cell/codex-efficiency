from types import SimpleNamespace as N
import json
import sys
import unittest
from test_measurement import ROOT

SCRIPTS = ROOT / 'skills' / 'codex-efficiency-plus' / 'scripts'
sys.path.insert(0, str(SCRIPTS))
from blender_inventory import inventory, vector


def fixture():
    mesh = N(vertices=[0]*8, edges=[0]*12, polygons=[0]*6, uv_layers=[N(name='UVMap')])
    action = N(name='Idle', frame_range=(1, 24))
    rig = N(name='Rig', type='ARMATURE', data=N(bones=[0]*3), dimensions=(1,2,3), scale=(1,1,1), parent=None, modifiers=[], material_slots=[], animation_data=N(action=action))
    def obj(name):
        return N(name=name, type='MESH', data=mesh, dimensions=(2,2,2), scale=(1,1,1), parent=rig, modifiers=[N(name='Rig', type='ARMATURE')], material_slots=[N(material=N(name='Blue')), N(material=None)], animation_data=None)
    scene=N(name='Game', objects=[obj('A'), obj('B'), rig], frame_start=1, frame_end=24, render=N(fps=24, fps_base=1.0))
    return N(context=N(scene=scene), data=N(actions=[action], armatures=[rig.data], materials=[N(name='Blue')]), app=N(version_string='mock'))


class V35(unittest.TestCase):
    def test_summary_not_dump(self):
        r=inventory(fixture());self.assertEqual(r['scene_objects_by_type'], {'ARMATURE':1,'MESH':2})
        self.assertEqual(r['base_mesh_totals_per_object'], {'vertices':16,'edges':24,'polygons':12})
        self.assertEqual(r['objects'], []);self.assertEqual(r['actions'], []);self.assertNotIn('scene_object_names', r)
    def test_named_objects_actions_and_dedup(self):
        r=inventory(fixture(), ['B','Rig','B'], ['Idle','Idle'], True)
        self.assertEqual([o['name'] for o in r['objects']], ['B','Rig'])
        self.assertEqual(r['objects'][0]['materials'], ['Blue',None]);self.assertEqual(r['objects'][0]['uv_layers'], ['UVMap'])
        self.assertEqual(r['objects'][1]['bones'], 3);self.assertEqual(r['objects'][1]['active_action'], 'Idle')
        self.assertEqual(r['actions'], [{'name':'Idle','frame_range':[1.0,24.0]}]);self.assertEqual(r['scene_object_names'], ['A','B','Rig'])
    def test_unknown_names_fail(self):
        for a,b in [(['missing'],[]),([],['missing'])]:
            with self.assertRaises(ValueError):inventory(fixture(),a,b)
    def test_empty_scene(self):
        f=fixture();f.context.scene.objects=[];f.data.actions=[]
        r=inventory(f,names=True);self.assertEqual(r['base_mesh_totals_per_object'], {'vertices':0,'edges':0,'polygons':0});self.assertEqual(r['file_action_names'],[])
    def test_strict_json(self):
        self.assertEqual(vector([1,float('nan'),float('inf')]), [1.0,None,None]);json.dumps(inventory(fixture()), allow_nan=False)
    def test_no_mutation(self):
        f=fixture();before=repr(f);inventory(f,['A','Rig'],['Idle'],True);self.assertEqual(repr(f),before)
    def test_game_reference_present(self):
        p=ROOT/'skills'/'codex-efficiency-plus';self.assertIn('game-development.md',(p/'SKILL.md').read_text());self.assertIn('blender_inventory.py',(p/'game-development.md').read_text());self.assertIn('For every task, load and apply',(ROOT/'AGENTS.md').read_text())
