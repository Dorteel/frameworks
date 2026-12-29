import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import yaml
from tapo_camera.config import camera_specs

class TestConfig(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = Path(self.tmp.name)/'cameras.yaml'
        self.secret = Path(self.tmp.name)/'credentials.yaml'
        self.data = {'cameras': {'camera1': {'host':'192.168.178.154','username':'one'}, 'camera2': {'host':'192.168.178.118','username':'two'}}}
        self.secret.write_text(yaml.safe_dump({'cloud_password':'fake-cloud','cameras':{'camera1':{'password':'fake-one'},'camera2':{'password':'fake-two'},'camera3':{'password':'fake-three'}}}))
        self.secret.chmod(0o600)
        self.env = patch.dict(os.environ, {}, clear=True); self.env.start(); self.addCleanup(self.env.stop)
    def specs(self):
        self.config.write_text(yaml.safe_dump(self.data))
        return camera_specs(self.config,self.secret)
    def test_two(self):
        specs = self.specs()
        self.assertEqual([x[0] for x in specs], ['/room/camera1','/room/camera2'])
        self.assertEqual(specs[1][1]['host'],'192.168.178.118')
        self.assertEqual(specs[1][2]['TAPO2_PASSWORD'],'fake-two')
        self.assertNotIn('fake-two',str(specs[1][1]))
    def test_disabled(self):
        self.data['cameras']['camera2']['enabled']=False
        self.assertEqual(len(self.specs()),1)
    def test_third(self):
        self.data['cameras']['camera3']={'host':'192.168.178.119','username':'three'}
        self.assertEqual(len(self.specs()),3)
    def test_duplicate(self):
        self.data['cameras']['camera2']['host']='192.168.178.154'
        with self.assertRaises(ValueError): self.specs()
    def test_missing_secret(self):
        self.secret.unlink()
        with self.assertRaises(ValueError): self.specs()
    def test_permissions(self):
        self.secret.chmod(0o644)
        with self.assertRaises(ValueError): self.specs()
    def test_override(self):
        os.environ['TAPO2_PASSWORD']='override'
        self.assertEqual(self.specs()[1][2]['TAPO2_PASSWORD'],'override')
