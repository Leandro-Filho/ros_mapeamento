from setuptools import find_packages, setup

package_name = 'zico'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='bebaran',
    maintainer_email='leandro.filho@sou.inteli.edu.br',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'primeiro_no = zico.primeiro_no:main',
            'parte1 = zico.parte1:main',
            'parte2 = zico.parte2:main',
        ],
    },
    
)
