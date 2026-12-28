"""Regression checks against a clean RustDesk tree, without modifying it."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
APP = Path('flutter/android/app/src/main')
KOTLIN = APP / 'kotlin/com/carriez/flutter_hbb'
ANDROID = '{http://schemas.android.com/apk/res/android}'


class AndroidHost(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        touched = re.findall(r'^--- a/(.+)$', (HERE / 'android-host.patch').read_text(), re.M)
        for name in touched + ['src/flutter_ffi.rs', 'flutter/pubspec.yaml',
                               'flutter/android/app/build.gradle']:
            dest = cls.root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(upstream / name, dest)
        subprocess.run([sys.executable, HERE / 'prepare.py', cls.root, version], check=True)

    def test_boot_is_system_only_and_opt_in(self):
        manifest = ElementTree.parse(self.root / APP / 'AndroidManifest.xml')
        receiver = next(r for r in manifest.findall('application/receiver')
                        if r.get(ANDROID + 'name') == '.BootReceiver')
        self.assertEqual(receiver.get(ANDROID + 'exported'), 'false')
        self.assertEqual([a.get(ANDROID + 'name') for a in receiver.findall('intent-filter/action')],
                         ['android.intent.action.BOOT_COMPLETED'])
        boot = (self.root / KOTLIN / 'BootReceiver.kt').read_text()
        self.assertIn('getBoolean(KEY_START_ON_BOOT_OPT, false)', boot)
        self.assertNotRegex(boot, 'SYSTEM_ALERT_WINDOW|IGNORE_BATTERY_OPTIMIZATIONS')

    def test_idle_service_does_not_request_capture(self):
        service = (self.root / KOTLIN / 'MainService.kt').read_text()
        boot = service.split('if (intent.getBooleanExtra(EXT_INIT_FROM_BOOT, false)) {', 1)[1]
        branch = boot.split('return START_NOT_STICKY', 1)[0]
        self.assertIn('FFI.startService()', branch)
        self.assertNotRegex(branch, 'requestMediaProjection|replaceMediaProjection|startCapture')
        self.assertIn('requestMediaProjection()', (self.root / KOTLIN / 'MainActivity.kt').read_text())

    def test_same_settings_with_or_without_flutter(self):
        ffi = (self.root / 'src/flutter_ffi.rs').read_text()
        self.assertIn('asgarx_defaults();', ffi.split('fn initialize(', 1)[1].split('\n}', 1)[0])
        entry = ffi.split('fn Java_ffi_FFI_startServer(', 1)[1]
        self.assertLess(entry.index('super::asgarx_defaults();'), entry.index('start_server(true)'))
        self.assertIn('defaults.insert("approve-mode".into(), "click".into())', ffi)


if __name__ == '__main__':
    upstream = Path(sys.argv.pop(1))
    version = sys.argv.pop(1)
    unittest.main()
