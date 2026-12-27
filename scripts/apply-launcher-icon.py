from pathlib import Path

res = Path("GyanSagar/app/src/main/res")
(res / "mipmap-anydpi-v26").mkdir(parents=True, exist_ok=True)
(res / "drawable").mkdir(parents=True, exist_ok=True)
(res / "values").mkdir(parents=True, exist_ok=True)

colors = res / "values/colors.xml"
existing = colors.read_text() if colors.exists() else '<resources>\n</resources>\n'
if "launcher_blue" not in existing:
    existing = existing.replace("</resources>", '    <color name="launcher_blue">#102B55</color>\n</resources>')
colors.write_text(existing)

foreground = """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#D9A83D" android:pathData="M17,34 C29,29 43,32 54,40 C65,32 79,29 91,34 L91,76 C78,72 65,75 54,83 C43,75 30,72 17,76 Z"/>
    <path android:fillColor="#FFF2D0" android:pathData="M21,36 C32,33 44,36 52,43 L52,77 C43,70 31,68 21,72 Z"/>
    <path android:fillColor="#FFF8E8" android:pathData="M56,43 C64,36 76,33 87,36 L87,72 C77,68 65,70 56,77 Z"/>
    <path android:fillColor="#E0B34F" android:pathData="M52,40 L56,40 L56,82 L52,82 Z"/>
    <path android:strokeColor="#B98222" android:strokeWidth="1.8" android:strokeLineCap="round" android:fillColor="#00000000" android:pathData="M26,44 C35,42 43,45 47,49 M26,53 C35,51 43,54 47,58 M62,49 C68,45 76,42 82,44 M62,58 C68,54 76,51 82,53"/>
    <path android:fillColor="#E0B34F" android:pathData="M18,78 C31,74 44,77 54,85 C64,77 77,74 90,78 L90,83 C76,79 64,83 54,90 C44,83 31,79 18,83 Z"/>
</vector>
"""
(res / "drawable/ic_launcher_foreground.xml").write_text(foreground)

adaptive = """<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/launcher_blue" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
"""
(res / "mipmap-anydpi-v26/ic_launcher.xml").write_text(adaptive)
(res / "mipmap-anydpi-v26/ic_launcher_round.xml").write_text(adaptive)

manifest = Path("GyanSagar/app/src/main/AndroidManifest.xml")
s = manifest.read_text()
s = s.replace('android:label="@string/app_name"', 'android:label="@string/app_name"\n        android:icon="@mipmap/ic_launcher"\n        android:roundIcon="@mipmap/ic_launcher_round"', 1)
manifest.write_text(s)
print("Blue-and-gold Gyan Sagar adaptive launcher icon installed.")
