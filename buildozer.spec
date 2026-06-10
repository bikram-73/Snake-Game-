[app]

# (str) Title of your application
title = Snake Game

# (str) Package name
package.name = snakegame

# (str) Package domain (needed for android/ios packaging)
package.domain = com.bikram

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,jpeg,wav,mp3,ogg,ttf,otf,txt

# (list) Source files to exclude
source.exclude_dirs = rodent-1.0,.buildozer,bin,venv,__pycache__,.git

# (str) Application versioning
version = 2.0

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
# Both hostpython3 and python3 MUST be the same version.
# pygame 2.1.0 (Oct 2021) targets Python 3.6-3.10.
# Python 3.11 broke: struct _frame, recursion_depth, CO_NOFREE, PyCode_New signature.
# Python 3.10.15 is the latest 3.10.x — fully compatible with pygame 2.1.0.
requirements = hostpython3==3.10.15,python3==3.10.15,pygame

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 1

# (list) Permissions
android.permissions = INTERNET

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK / AAB will support.
android.minapi = 21

# Use the pre-installed SDK/NDK inside our custom Docker image
android.sdk_path = /opt/android-sdk
android.ndk_path = /opt/android-sdk/ndk/25.2.9519653
android.ndk_version = 25.2.9519653
android.skip_update = True

# (bool) If True, then automatically accept SDK license
# agreements. This is intended for automation only. If set to False,
# the default, you will be shown the license when first running
# buildozer.
android.accept_sdk_license = True

# (str) The Android arch to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
# In most cases, you will want to build for all armeabi-v7a and arm64-v8a
android.archs = arm64-v8a, armeabi-v7a

# (str) python-for-android branch to use, defaults to master
# p4a.branch = master

# (str) Bootstrap to use for android builds
# p4a.bootstrap = sdl2

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (str) Path to build artifact storage, absolute or relative to spec file
# build_dir = ./.buildozer

# (str) Path to build output (i.e. .apk, .aab, .ipa) storage
# bin_dir = ./bin

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 0
