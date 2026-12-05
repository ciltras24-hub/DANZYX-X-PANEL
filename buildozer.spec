[app]
title = DANZYX X PANEL
package.name = danzyxxpanel
package.domain = com.danzyx
source.dir = .
icon.filename = %(source.dir)s/assets/icon.png
source.include_exts = py,json,png,jpg,kv
version = 1.0.0
requirements = python3,kivy,requests
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.archs = armeabi-v7a
android.api = 35
android.skip_update = True
android.accept_sdk_license = True
android.minapi = 24
p4a.branch = master

[buildozer]
log_level = 2
warn_on_root = 1
