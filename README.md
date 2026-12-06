# Kawogo Free — Android starter project

An independent Kivy/Python Android catalogue prototype for locating public-domain
and openly licensed video. It is not the original Kawogo app and does not include
proprietary source code, credentials, branding assets, or paid-content bypasses.

## Current starter features

- Dark mobile interface
- Search adapter for Internet Archive movie records
- Conservative rights metadata filter (public-domain / Creative Commons markers)
- Source-page and licence information displayed for review
- Local favourites storage module
- Android-native Media3/ExoPlayer playback bridge (Android build only)
- Buildozer Android packaging configuration

## Important rights note

Internet Archive contains material with different rights statuses. A search result
is not proof that the video may be redistributed. Verify each item's rights page,
licence version, attribution, commercial-use and derivative-work conditions, and
any territorial restrictions before publishing or monetizing it. This prototype
filters metadata markers but cannot make a legal determination.

## Build on Linux

1. Install Python 3.10+ and the Android SDK/NDK prerequisites required by Buildozer.
2. Create a virtual environment:
   `python -m venv .venv`
3. Activate it and install:
   `pip install buildozer cython`
4. From this directory run:
   `buildozer android debug`
5. The APK is generated under `bin/`.

The first Android build downloads SDK/NDK components and can take a while.
The project now includes a Java Media3 playback bridge. The bridge has not yet been
compiled against Android SDK/Gradle or tested on a device in this environment. For a
production release, configure app signing, privacy disclosures, content reporting,
network error handling, and device-tested playback.

## Next development milestones

- Validate Media3 integration against the selected Buildozer/python-for-android toolchain and Android SDK/NDK.
- Add a full details screen, categories, pagination, and robust favourites UI.
- Add licence/attribution review workflow and a curated allow-list.
- Add accessibility, parental controls, and content reporting.
- Test on real Android devices and slow mobile connections.
