# Lumen AI Android companion

The Android companion is a minimal HTTPS WebView client. It does **not** contain or start the FastAPI backend or AI model.

## Connect from your phone

1. Deploy the Lumen AI backend to a reachable hosting service and confirm that its address opens in a browser. The service must use HTTPS.
2. Open the companion app.
3. Paste the full HTTPS service URL (for example, `https://your-service.example`) and tap **Connect to Lumen AI**.
4. The app remembers the server address on this device.

## Why localhost did not work

`127.0.0.1` and `localhost` mean the Android phone itself. They do not point to GitHub, Render, or a computer elsewhere. The earlier APK prefilled `http://127.0.0.1:8000`, although no backend was running inside the APK. The current app starts with an empty server field and only accepts HTTPS URLs.

## Play Protect warning

This repository's standard CI build is a **debug APK** signed with Android's shared debug certificate. Debug builds are for testing and may receive warnings when sideloaded. A warning does not by itself prove the app is malicious, but it must not be dismissed as harmless without independent verification.

This project requests only the Android `INTERNET` permission, disables cleartext HTTP and backup, and does not include code to hide from Play Protect. These measures improve transparency and transport security; they cannot guarantee a Play Protect verdict. Google uses its own reputation and app-analysis systems, and this project cannot see the exact reason for the warning.

## Creating a consistently signed release

Never commit a keystore or passwords to Git. A maintainer should create and safely back up a private release keystore, then add these GitHub Actions repository secrets:

- `LUMEN_RELEASE_KEYSTORE_BASE64`: base64-encoded keystore file
- `LUMEN_RELEASE_KEY_ALIAS`
- `LUMEN_RELEASE_KEYSTORE_PASSWORD`
- `LUMEN_RELEASE_KEY_PASSWORD`

The workflow will then produce a signed release APK artifact in addition to the debug APK. Keep the keystore and passwords private and backed up. Losing the keystore can prevent future updates from installing over the existing app.

A signed sideloaded APK may still be flagged. For the strongest user trust and distribution checks, complete Google Play Console developer verification, upload the signed app to Play Console, complete the required app declarations/testing, and follow Google's review process. Do not change package IDs or signing keys between updates.

## Build provenance

GitHub Actions stores the APK as a build artifact and publishes SHA-256 checksum files. Verify the checksum against the downloaded artifact. The checksum proves file integrity after download, not that Google has approved the app.

The companion requests only internet access. It does not bundle model weights or bypass provider quotas.
