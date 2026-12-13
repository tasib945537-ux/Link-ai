# Lumen AI Android companion

The Android companion is a lightweight WebView client. It lets the user enter the URL of their own Lumen AI server and saves that address on the device.

## Build
GitHub Actions workflow: **Build Lumen AI Android APK**. Run it manually from Actions or push an Android project change. The debug APK is uploaded as a workflow artifact.

## Connect
1. Install the APK.
2. Start the Lumen AI backend/web service.
3. Enter its reachable URL in the app.
4. Use HTTPS for remote servers. Plain HTTP is intended only for local development/trusted networks.

The companion does not bundle model weights or bypass provider quotas. Do not connect it to unknown servers.
