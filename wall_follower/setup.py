from setuptools import setup
import os
from glob import glob

package_name = 'wall_follower'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ubuntu',
    maintainer_email='mamadoufatchima15@gmail.com',
    description='Bang-Bang wall following robot',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'bangbang_follower = wall_follower.bangbang_follower:main',
            'pid_wall_follower = wall_follower.pid_wall_follower:main',
            'pd_wall_follower = wall_follower.pd_wall_follower:main',
            'pi_wall_follower = wall_follower.pi_wall_follower:main'
        ],
    },
)