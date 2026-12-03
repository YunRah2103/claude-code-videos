import tempfile
import unittest
from pathlib import Path
from assemble import plan, check_stream, AssemblyError

class AssemblyTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory()
  self.root=Path(self.tmp.name)
 def tearDown(self): self.tmp.cleanup()
 def touch(self,*names):
  for n in names: (self.root/n).touch()
 def test_order_and_reject_missing(self):
  self.touch('0020.mp4','0000.mp4')
  self.assertEqual([p.name for p in plan(self.root,40,20)],['0000.mp4','0020.mp4'])
  with self.assertRaises(AssemblyError): plan(self.root,60,20)
 def test_reject_extra_or_partial(self):
  self.touch('0000.mp4','0020.mp4')
  for frames in (20,39):
   with self.assertRaises(AssemblyError): plan(self.root,frames,20)
 def test_reject_bad_frames_or_dimensions(self):
  good=dict(codec_name='h264',width=1080,height=1920,pix_fmt='yuv420p',r_frame_rate='30/1',nb_read_frames='20')
  check_stream(good,20)
  with self.assertRaises(AssemblyError): check_stream(dict(good,nb_read_frames='19'),20)
  with self.assertRaises(AssemblyError): check_stream(dict(good,width=720),20)
if __name__=='__main__': unittest.main()
