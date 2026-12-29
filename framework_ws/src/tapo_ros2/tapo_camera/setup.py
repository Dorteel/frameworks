from setuptools import setup
from glob import glob
setup(name='tapo_camera', version='0.1.0', packages=['tapo_camera'],
      data_files=[('share/ament_index/resource_index/packages',['resource/tapo_camera']), ('share/tapo_camera',['package.xml']), ('share/tapo_camera/launch',glob('launch/*.py')), ('share/tapo_camera/config',glob('config/*.yaml'))],
      install_requires=['setuptools', 'PyYAML'], zip_safe=False,
      entry_points={'console_scripts':['camera_node = tapo_camera.node:main']})
