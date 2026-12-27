# Dong goi "Sinh nhat thu 18" thanh app Android (.apk).
# GitHub Actions (.github/workflows/build-sinhnhat18-android.yml) chep
# sinhnhat18.py thanh main.py va thu muc am/ vao day roi chay buildozer.
[app]
title = Sinh nhật thứ 18
package.name = sinhnhat18
package.domain = site.khoidoan
source.dir = .
source.include_exts = py,ogg,wav,txt,ttf
source.exclude_dirs = bin,.buildozer
version = 1.90
requirements = python3,pygame,numpy
orientation = landscape
fullscreen = 1
android.api = 34
android.minapi = 24
android.ndk_api = 24
android.archs = arm64-v8a, x86_64
android.accept_sdk_license = True
android.allow_backup = False
p4a.bootstrap = sdl2
p4a.local_recipes = ./recipes

[buildozer]
log_level = 2
warn_on_root = 0
