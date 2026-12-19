import json, re, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/codex-efficiency-plus/scripts'))
from pixel_changes import compare
from log_groups import group
from blender_mesh_audit import compact
try:
    from PIL import Image
except ImportError:
    Image = None


class Tests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a,self.b=Path(tmp.name)/'a.png',Path(tmp.name)/'b.png'

    def test_log(self):
        self.a.write_text('ERR a\nERR a\nOK\nERR b\n')
        r=group(self.a,re.compile('ERR'),1)
        self.assertEqual((r['matched'],r['distinct'],r['omitted_groups']),(3,2,1))
        self.assertEqual(r['groups'][0]['last'],2)

    def test_no_matches(self):
        self.a.write_text('OK')
        self.assertEqual(group(self.a,re.compile('ERR'))['matched'],0)

    def test_report(self):
        data={'objects':[{'vertices':1,'polygons':0,'name':'a','zero_area_polygons':2}],'frame':3}
        r=compact(data,self.a)
        self.assertTrue(r['flags'][0]['empty_surface'])
        self.assertEqual(json.loads(self.a.read_text()),data)
        with self.assertRaises(FileExistsError):
            compact(data,self.a)

    def test_bad_image(self):
        self.a.write_bytes(b'bad')
        self.assertEqual(compare(self.a,self.b)['status'],'review')

    @unittest.skipUnless(Image,'optional Pillow')
    def test_pixels(self):
        im=Image.new('RGBA',(64,64),(10,20,30,255))
        im.save(self.a,compress_level=0)
        im.save(self.b,compress_level=9)
        self.assertNotEqual(self.a.read_bytes(),self.b.read_bytes())
        self.assertEqual(compare(self.a,self.b)['status'],'same_pixels')
        for change in [(11,20,30,255),(10,20,30,254)]:
            im.putpixel((15,22),change)
            im.save(self.b)
            r=compare(self.a,self.b)
            self.assertEqual((r['changed_pixels'],r['box']),(1,(15,22,16,23)))

    @unittest.skipUnless(Image,'optional Pillow')
    def test_size_mode(self):
        Image.new('RGB',(3,3)).save(self.a)
        for size,mode in [((3,4),'RGB'),((3,3),'RGBA'),((3,3),'L')]:
            Image.new(mode,size).save(self.b)
            self.assertEqual(compare(self.a,self.b)['status'],'review')
