from setuptools import setup
import os
from glob import glob

package_name = 'mavlink_gps_bridge'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='your_email@example.com',
    description='ROS2 node that reads MAVLink GPS messages and publishes NavSatFix',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'mavlink_gps_node = mavlink_gps_bridge.mavlink_gps_node:main',
        ],
    },
)