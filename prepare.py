"""Apply the Asgarx Android defaults to a clean RustDesk source tree."""
import base64
import json
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
version = sys.argv[2]
assert re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version)
cfg = json.loads(Path(__file__).with_name("server.json").read_text())
assert cfg["relay"] == cfg["host"] == "support.srv1.asgarx.com"
assert cfg["api"] == "https://" + cfg["host"]
assert len(base64.b64decode(cfg["key"], validate=True)) == 32
pubspec = (root / "flutter/pubspec.yaml").read_text()
if not re.search(r"^version: " + re.escape(version) + r"\+\d+\s*$", pubspec, re.M):
    raise ValueError("Version Flutter inattendue")

def replace(name, before, after):
    path = root / name
    data = path.read_text()
    if data.count(before) != 1:
        raise ValueError(f"Contrat RustDesk modifié dans {name}: {before}")
    path.write_text(data.replace(before, after))

options = {"custom-rendezvous-server": cfg["host"], "relay-server": cfg["relay"],
           "api-server": cfg["api"], "key": cfg["key"], "allow-websocket": "Y",
           "approve-mode": "click"}
anchor = "        crate::load_custom_client();"
lines = [anchor, '        #[cfg(target_os = "android")]', '        {',
         '            let mut defaults = config::DEFAULT_SETTINGS.write().unwrap();']
for name, value in options.items():
    lines.append(f'            defaults.insert("{name}".into(), "{value}".into());')
lines.append('        }')
replace("src/flutter_ffi.rs", anchor, "\n".join(lines))
app = "flutter/android/app/"
replace(app+"build.gradle", 'applicationId "com.carriez.flutter_hbb"',
        'applicationId "com.asgarx.support"')
replace(app+"build.gradle", 'signingConfig signingConfigs.release', 'signingConfig null')
for old, new in [('RustDesk', 'Asgarx Support'), ('RustDesk Input', 'Asgarx Support Input')]:
    replace(app+"src/main/AndroidManifest.xml", f'android:label="{old}"', f'android:label="{new}"')
