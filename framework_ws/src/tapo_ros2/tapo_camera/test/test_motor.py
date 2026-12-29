import unittest
from unittest.mock import patch, MagicMock
import sys
from tapo_camera.core import validate_move
from tapo_camera import history

class TestMotor(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate_move(10, -5), (10, -5))
    def test_invalid(self):
        for args in [(0,0), (31,0), (0,-31), (1.5,0)]:
            with self.assertRaises(ValueError): validate_move(*args)
    def test_backend(self):
        api = MagicMock()
        api.Tapo.return_value.moveMotor.return_value = {'error_code': 0}
        with patch.dict(sys.modules, {'pytapo': api}), patch.object(history, 'credentials', return_value=('user','local','cloud')), patch.object(sys, 'argv', ['history','host','TAPO2','move','10','-5']):
            history.main()
        api.Tapo.assert_called_once_with('host','user','local',cloudPassword='cloud')
        api.Tapo.return_value.moveMotor.assert_called_once_with(10,-5)
