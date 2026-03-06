import os
from glob import glob

from setuptools import setup

package_name = 'mybuddy-dance-show'

setup(
    name=package_name,
    version='0.0.0',
    package_dir={'': 'mybuddy-dance-show'},
    py_modules=['mybuddy_dance_show'],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (
            os.path.join('share', package_name, 'launch'),
            glob(os.path.join('launch', '*launch.[pxy][yma]*')),
        ),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Ivan Berman',
    maintainer_email='fingerling42@proton.me',
    description='TODO: Package description',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'mybuddy_dance_show = mybuddy_dance_show:main',
        ],
    },
)
