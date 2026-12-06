[app]
title = Kawogo Free
package.name = kawogofree
package.domain = org.openmedia
source.dir = .
source.include_exts = py,kv,png,jpg,json,txt
version = 0.1.0
requirements = python3,kivy,requests
orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 35
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
