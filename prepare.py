"""Apply the Asgarx Android defaults to a clean RustDesk source tree."""
import base64
import json
from pathlib import Path
import re
import subprocess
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
patch = Path(__file__).with_name("android-host.patch").resolve()
subprocess.run(["git", "apply", "--check", str(patch)], cwd=root, check=True)
lines = ['#[cfg(target_os = "android")]', 'fn asgarx_defaults() {',
         '    let mut defaults = config::DEFAULT_SETTINGS.write().unwrap();']
for name, value in options.items():
    lines.append(f'    defaults.insert("{name}".into(), "{value}".into());')
lines.append('}')
ffi = "src/flutter_ffi.rs"
anchor = "fn initialize(app_dir: &str, custom_client_config: &str) {"
replace(ffi, anchor, "\n".join(lines) + "\n\n" + anchor)
anchor = "        crate::load_custom_client();"
replace(ffi, anchor, anchor + '\n        #[cfg(target_os = "android")]\n        asgarx_defaults();')
# BootReceiver can start the host before Flutter initializes the app.
anchor = "        let mut env = env;\n        if let Ok(app_dir) = env.get_string(&app_dir) {"
replace(ffi, anchor, "        super::asgarx_defaults();\n" + anchor)
# Android can recreate MainService in a process whose rendezvous loop still runs.
replace(ffi, "        std::thread::spawn(move || start_server(true));",
        """        static HOST: std::sync::Once = std::sync::Once::new();
        HOST.call_once(|| {
            std::thread::spawn(move || start_server(true));
        });""")
app = "flutter/android/app/"
replace(app+"build.gradle", 'applicationId "com.carriez.flutter_hbb"',
        'applicationId "com.asgarx.support"')
replace(app+"build.gradle", 'signingConfig signingConfigs.release', 'signingConfig null')
for old, new in [('RustDesk', 'Asgarx Support'), ('RustDesk Input', 'Asgarx Support Input')]:
    replace(app+"src/main/AndroidManifest.xml", f'android:label="{old}"', f'android:label="{new}"')
subprocess.run(["git", "apply", str(patch)], cwd=root, check=True)
if "fun resumeHost(" not in (root / app / "src/main/kotlin/com/carriez/flutter_hbb/BootReceiver.kt").read_text():
    raise ValueError("Correctif de démarrage Android non appliqué")
