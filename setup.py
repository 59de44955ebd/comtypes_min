from setuptools import setup

setup(
    name='comtypes_min',
    version='0.1.0',
    description='Simplified and reduced version of the comtypes package',
    url='https://github.com/59de44955ebd/comtypes_min',
    author='59de44955ebd',
    packages=[
        'comtypes_min',
        'comtypes_min._post_coinit',
        'comtypes_min.lib',
    ],
)
