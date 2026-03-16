[app]

# (str) Title of your application
title = Notepad

# (str) Package name
package.name = notepad

# (str) Package domain (unique identifier)
package.domain = org.example

# (str) Source code where the main.py is located
source.dir = .

# (str) Main application entry point
source.main = main.py

# (list) List of inclusions using pattern
# Include your KV file
source.include_exts = py,png,jpg,kv,db

# (str) Application version
version = 1.0

# (int) Application version code (Android)
android.version_code = 1

# (str) Requirements separated by comma
# Kivy is needed, SQLite is built-in
requirements = python3,kivy==2.2.0

# (str) Presplash image (optional)
presplash.filename = splash.png

# (str) Icon of the app
icon.filename = icon.png

# (str) Orientation: 'portrait', 'landscape', 'all'
orientation = portrait

android.presplash_color = #87CEEB

# (bool) Fullscreen (default True)
fullscreen = 1

# (str) Supported Android architectures
android.archs = armeabi-v7a, arm64-v8a

# (list) Permissions required
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

# (list) Android services (none needed for this app)
# android.services =

# (list) Android entrypoint (default is org.kivy.android.PythonActivity)
# android.entrypoint = org.kivy.android.PythonActivity

# (str) Android SDK/NDK settings
# Leave default, Buildozer handles this

# (list) Android meta-data (none needed)
# android.meta_data =

# (str) Android API target
android.api = 33

# (str) Minimum API
android.minapi = 21

# (int) Android NDK API
android.ndk=25b

android.release_keystore = my-release-key.keystore
android.release_keyalias = Sahil
android.release_keystore_password = pass@123

android.build_tools_version = 33.0.2

# (bool) Use --private data storage (database inside app folder)
android.private_storage = True

# (bool) Copy SQLite DB to private storage on first launch
# You can add logic in your app if needed

# (str) Log level
log_level = 2

# (str) Debug mode
# debug = 1

[buildozer]

# (str) Path to buildozer
# buildozer.spec will be in the same folder as main.py

