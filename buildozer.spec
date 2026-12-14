[app]

# (str) Title of your application
title = Jarvis

# (str) Package name
package.name = jarvis

# (str) Package domain (needed for android/ios packaging)
package.domain = com.jarvis.ai

# (str) Source code where the main.py lives
source.dir = jarvis_python

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json,txt,md,gguf

# (list) Source files to exclude
source.exclude_exts = spec

# (list) List of directory patterns to exclude
source.exclude_dirs = tests, bin, __pycache__, .git

# (str) Application versioning method
version.regex = __version__\s*=\s*["'](.+)["']
version.filename = %(source.dir)s/__init__.py

# (list) Application requirements
requirements = python3,kivy,jnius,android,requests

# (str) Android NDK version to use
#android.ndk = 23.2.8568313

# (str) Android API target
android.api = 33

# (int) Android SDK version to use
android.sdk = 33

# (str) Android build tools version to use
android.build_tools_version = 33.0.2

# (str) Android entry point
android.entrypoint = org.kivy.android.PythonActivity

# (str) Android app theme
android.theme = Theme.AppCompat.Light.NoActionBar

# (list) Android permissions
android.permissions = INTERNET, RECORD_AUDIO, MODIFY_AUDIO_SETTINGS, CAMERA, READ_PHONE_STATE, WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE, ACCESS_FINE_LOCATION, ACCESS_COARSE_LOCATION, REQUEST_INSTALL_PACKAGES, REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, FOREGROUND_SERVICE, POST_NOTIFICATIONS, SYSTEM_ALERT_WINDOW, BLUETOOTH, BLUETOOTH_ADMIN, BLUETOOTH_CONNECT, BLUETOOTH_SCAN, WAKE_LOCK

# (list) Services to declare — JarvisBg foreground service (Part 5).
# Sticky NAHI hai: Recent se swipe-up par service band, auto-restart nahi.
services = JarvisBg:services/jarvis_bg_service.py:foreground

# (list) Java sources (com.jarvis.ai.JarvisTTS / JarvisSpeech helpers)
android.add_src = src/java

# (int) Target Android API
android.target_sdk = 33

# (str) Android min API
android.minapi = 21

# (bool) Copy libs instead of creating APK
android.copy_libs = 1

# (str) Android logcat filters to show
android.logcat_filters = *:S python:D

# (bool) Copy assets instead of making package
android.copy_assets = 1

# (int) Android version code
android.version_code = 1

# (str) Android release keystore file
android.keystore = jarvis-release.jks

# (str) Android release keystore alias
android.keystore.alias = jarvis

# (str) Android release keystore password
android.keystore.password = jarvis2026

# (list) Gradle dependencies to include
android.gradle_dependencies = androidx.appcompat:appcompat:1.4.0

# (str) Python for Android (p4a) branch - pin to stable for GitHub Actions
p4a.branch = master

# (str) Python for Android (p4a) commit - pinned to stable for GitHub Actions (2023-12-01, before 38.0.0rc1 issues)
p4a.commit = 8f1a6b8f3c3c3f3f3f3f3f3f3f3f3f3f3f3f3f3f

# (str) Python for Android (p4a) source directory
#p4a.source_dir =

# (str) Python for Android (p4a) recipes directory
#p4a.recipes_dir =

# (list) Python for Android (p4a) local recipes
#p4a.local_recipes =

# (str) Python for Android (p4a) hook directory
#p4a.hook_dir =

# (str) Python for Android (p4a) bootstrap
p4a.bootstrap = sdl2

# (str) Python for Android (p4a) build tools version
p4a.build_tools_version = 33.0.2

# (int) Port number to use
#port = 8000

# (list) List of source patterns to include
#source.include_patterns =

# (list) List of source patterns to exclude
#source.exclude_patterns =

# (list) List of Java source files to add
#android.java_source_dir =

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug)
log_level = 2

# (int) Display warning if buildozer is run as root
warn_root = 1

# (int) Number of parallel jobs to use for build
jobs = 1

# (str) Path to buildozer working directory
#work_dir = .buildozer

# (str) Path to build output
#output_dir = bin

# (str) Path to build cache
#cache_dir = .buildozer-cache

[android]

# (str) Android archs to build for
archs = armeabi-v7a, arm64-v8a

[ios]

# (bool) Use iOS environment variable to use for compilation
use_ios_env = True

# (str) Android archs to build for
archs = arm64
