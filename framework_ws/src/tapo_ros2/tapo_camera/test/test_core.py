import tempfile
import unittest
from pathlib import Path
from tapo_camera.core import rtsp_url, safe_path, check_date, positive

class TestCore(unittest.TestCase):
    def test_url(self): self.assertEqual(rtsp_url('host','a@b','p:/','stream2'),'rtsp://a%40b:p%3A%2F@host:554/stream2')
    def test_invalid_stream(self):
        with self.assertRaises(ValueError): rtsp_url('host','u','p','bad')
    def test_date(self): self.assertEqual(check_date('20261229'),'20261229')
    def test_invalid_date(self):
        for value in ('20260230','2026-12-29',''):
            with self.assertRaises(ValueError): check_date(value)
    def test_paths(self):
        with tempfile.TemporaryDirectory() as root:
            p = safe_path(root,'test.mp4','.mp4'); p.touch()
            self.assertEqual(safe_path(root,'test.mp4','.mp4',True),p)
            with self.assertRaises(FileExistsError): safe_path(root,'test.mp4','.mp4')
            with self.assertRaises(ValueError): safe_path(root,'../test.mp4','.mp4')
            with self.assertRaises(ValueError): safe_path(root,'test.jpg','.mp4')
            (Path(root)/'link.mp4').symlink_to(p)
            with self.assertRaises(ValueError): safe_path(root,'link.mp4','.mp4')
    def test_positive(self):
        self.assertEqual(positive(2,3),2)
        for x in (0,-1,float('nan'),float('inf'),4):
            with self.assertRaises(ValueError): positive(x,3)
