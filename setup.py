from setuptools import setup
import os

VENV_SITE = 'venv/lib/python3.14/site-packages'

APP = ['main.py']
DATA_FILES = [('.', ['.env'])]
OPTIONS = {
    'argv_emulation': False,
    'plist': {
        'CFBundleName': 'WisprLocal',
        'CFBundleIdentifier': 'com.wisprlocal.app',
        'CFBundleVersion': '1.0',
        'CFBundleShortVersionString': '1.0',
        'LSUIElement': True,
        'NSMicrophoneUsageDescription': 'WisprLocal potrzebuje mikrofonu do nagrywania dyktowania głosowego.',
    },
    'packages': [
        'app',
        '_sounddevice_data',
        '_soundfile_data',
        'pynput',
        'pynput.keyboard',
        'pynput.mouse',
        'pynput._util',
        'certifi',
    ],
    'includes': [
        'rumps',
        'sounddevice',
        'soundfile',
        'pynput.keyboard._darwin',
        'pynput.mouse._darwin',
        'pynput._util.darwin',
        'pyperclip',
        'openai',
        'dotenv',
        'numpy',
        'AppKit',
        'objc',
        'Quartz',
        'ctypes',
        'certifi',
    ],
    'frameworks': [
        os.path.join(VENV_SITE, '_sounddevice_data/portaudio-binaries/libportaudio.dylib'),
        os.path.join(VENV_SITE, '_soundfile_data/libsndfile_arm64.dylib'),
    ],
    'iconfile': None,
}

setup(
    app=APP,
    name='WisprLocal',
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
