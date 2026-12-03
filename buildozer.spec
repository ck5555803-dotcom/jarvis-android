[app]

# (str) Title of your application
title = Jarvis AI Assistant

# (str) Package name
package.name = jarvisai

# (str) Package domain (needed for android/ios packaging)
package.domain = org.jarvis

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,kv,atlas,json,ttf

# (list) List of inclusions using pattern matching
#source.include_patterns = assets/*,images/*.png

# (list) Source files to exclude (let empty to not exclude anything)
#source.exclude_exts = spec

# (list) List of directory to exclude (let empty to not exclude anything)
source.exclude_dirs = tests,bin,venv,__pycache__,.git,.idea,.vscode

# (list) List of exclusions using pattern matching
#source.exclude_patterns = license,images/*/*.jpg

# (str) Application versioning (method 1)
version = 1.0.0

# (str) Application versioning (method 2)
# version.regex = __version__ = ['"](.*)['"]
# version.filename = %(source.dir)s/main.py

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy,kivymd==1.2.0,vosk,argon2-cffi,requests,plyer,pyjnius,numpy

# (str) Custom source folders for requirements
# Sets custom source for any requirements with recipes
# requirements.source =

# (str) Presplash of the application
#presplash.filename = %(source.dir)s/assets/splash.png

# (str) Icon of the application
icon.filename = %(source.dir)s/assets/icon.png

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (list) List of service to declare
services = jarvis_service:jarvis/background/service.py

# (bool) Enable AndroidX support
android.enable_androidx = True

# (list) Permissions
android.permissions = RECORD_AUDIO,INTERNET,BLUETOOTH,BLUETOOTH_ADMIN,BLUETOOTH_CONNECT,BLUETOOTH_SCAN,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,FOREGROUND_SERVICE,FOREGROUND_SERVICE_MICROPHONE,FOREGROUND_SERVICE_LOCATION,WAKE_LOCK,RECEIVE_BOOT_COMPLETED,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE,MANAGE_EXTERNAL_STORAGE,SYSTEM_ALERT_WINDOW,VIBRATE,MODIFY_AUDIO_SETTINGS

# (int) Target Android API, should be as high as possible.
android.api = 34

# (int) Minimum API your APK / AAB will support.
android.minapi = 24

# (int) Android SDK version to use
android.sdk = 34
# (str) Android NDK version to use
android.ndk = 27c

# (int) Android NDK API to use. This is the minimum API your app will support, it should usually match android.minapi.
android.ndk_api = 24

# (bool) Use --private data storage (True) or --dir public storage (False)
android.private_storage = False

# (str) Android entry point, default is ok for Kivy-based app
#android.entrypoint = org.kivy.android.PythonActivity

# (list) List of Java .jar files to add to the libs so that pyjnius can access

#android.add_jars =

# (list) List of Java files to add to the android project (can be java or aar)
#android.add_src =

# (list) Android AAR archives to add
#android.add_aars =

# (list) Gradle dependencies to add
#android.gradle_dependencies =

# (list) add java compile options
# e.g. android.add_compile_options = "sourceCompatibility = 1.8", "targetCompatibility = 1.8"

# (list) Gradle repositories to add
#android.gradle_repositories =

# (str) python-for-android branch to use, if not master
#p4a.branch = master

# (str) OUYA Console category
#android.ouya.category = GAME

# (str) Filename of OUYA Console icon
#android.ouya.icon.filename = %(source.dir)s/assets/ouya_icon.png

# (list) Intent filters to add to the manifest
#android.intent_filters =

# (bool) Copy library instead of making a libpymodules.so
android.copy_libs = 1

# (bool) The Android arch to build for: arm64-v8a, armeabi-v7a, x86, x86_64
android.archs = arm64-v8a

# (str) Launch mode for the activity
android.launch_mode = singleTask

# (bool) Indicate if the application should be compiled in debug mode
android.debug = True

# (str) Python for android branch
#p4a.branch =
# (str) Directory containing local python-for-android recipes
p4a.local_recipes = recipes

# (int) p4a local cache directory
#p4a.local_cache_dir =

# (str) Build with buildozer command
#buildozer.bin = buildozer

# (int) log level (0 = error only, 1 = info, 2 = debug)
log_level = 2

# (bool) Warn if root is needed
#warn_on_root = True

# (str) Path to build artifact storage, absolute or relative to spec file
#build_dir = ./.buildozer

# (str) Path to build output (i.e. .apk, .aab) storage
#bin_dir = ./bin

# (list) List of .so libraries to include
#android.add_libs_armeabi_v7a =
#android.add_libs_arm64_v8a =

# (str) p4a hook
#p4a.hook =

# (str) p4a bootstrap
#p4a.bootstrap = sdl2

# (str) The format of the package to build (apk or aab)
android.release_artifact = apk

# (str) Keystore for release build
#android.keystore =

# (str) Keystore password
#android.keystore_password =

# (str) Keystore alias
#android.keystore_alias =

# (str) Key password
#android.key_password =

# (str) Gradle build file to use
#android.gradle =

# (list) Source files to include for p4a
#source.include_patterns =

# (list) Source files to exclude for p4a
#source.exclude_patterns =

# (bool) If True, then skip trying to update the Android SDK
android.skip_update = False

# (bool) If True, then automatically accept SDK licenses
android.accept_sdk_license = True

# (str) Entrypoint for the service
#service.entrypoint =

# (str) Service name
#service.name =

# (str) Service permission
#service.permission =

# (str) Service process
#service.process =

# (list) Permissions for the service
#service.permissions =

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug)
log_level = 2

# (bool) Warn if root is needed
#warn_on_root = True

# (str) Path to build artifact storage, absolute or relative to spec file
#build_dir = ./.buildozer

# (str) Path to build output (i.e. .apk, .aab) storage
#bin_dir = ./bin

# (list) List of .so libraries to include
#android.add_libs_armeabi_v7a =
#android.add_libs_arm64_v8a =

# (str) p4a hook
#p4a.hook =

# (str) p4a bootstrap
#p4a.bootstrap = sdl2

# Pin cython version for kivy compatibility
p4a.hookargs = cython_version=0.29.37

# (str) The format of the package to build (apk or aab)
android.release_artifact = apk