# Redmi Guardian

A cautious, read-only device health dashboard for Windows and Android.

## What it does
- **Windows companion:** connects to an Android phone using ADB, reads basic device properties, battery status, storage, memory and recent Android error-log lines.
- **Android app:** displays local battery, storage and memory information, plus a basic app inventory count where Android permits it.
- Saves diagnostic reports locally.

## Important limitations
Redmi Guardian is **not a full antivirus** and cannot guarantee that a phone is malware-free or repair every fault. It does not silently delete apps, change system settings, root the phone, unlock the bootloader, flash firmware, or erase data. Log messages can be routine and need human interpretation. Hardware faults require hardware inspection.

The Android app is a local dashboard, not a full-device malware scanner. Android's sandbox prevents ordinary apps from inspecting all other apps' private data.

## Build from GitHub
1. Create a GitHub repository and upload the contents of this folder (not the ZIP itself).
2. Open **Actions** and enable workflows if prompted.
3. Run **Build Redmi Guardian** or push a commit to `main`.
4. Download the `Redmi-Guardian-Windows` and `Redmi-Guardian-Android` artifacts from the workflow run.

The Windows artifact contains `RedmiGuardian.exe`. The Android artifact contains `app-debug.apk`.

## Windows use
1. Install the official Android SDK Platform-Tools on the PC.
2. Enable USB debugging on the phone and authorize the PC.
3. Connect the phone, then launch `RedmiGuardian.exe`.
4. Click **Connect / Scan**. The app uses read-only ADB commands.
5. Review the report before sharing it; logs may contain private app names or identifiers.

## Android use
Install the APK on the Redmi Note 8. The app does not need root or an internet connection.
