from setuptools import find_packages, setup
from glob import glob

package_name = 'course_project'
share_dir = 'share/' + package_name

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        (share_dir, ['package.xml']),
        (share_dir + '/launch', glob('launch/*.launch.py')),
        (share_dir + '/config', glob('config/*.yaml')),
        (share_dir + '/config/routes', glob('config/routes/*.yaml')),
        (share_dir + '/config/experiments', glob('config/experiments/*.yaml')),
        (share_dir + '/models/obstacle_box', glob('models/obstacle_box/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='i-rudnytska',
    maintainer_email='irudnytska07@gmail.com',
    description='FPV course project',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'mission_manager_node = course_project.main:main',
            'planner_node = course_project.planner_node:main',
            'path_follower_node = course_project.path_follower_node:main',
            'safety_monitor_node = course_project.safety_monitor_node:main',
            'logger_node = course_project.logger_node:main',
        ],
    },
)
