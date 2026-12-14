# Lumen AI Android companion

The Android companion is a secure HTTPS WebView client. It does **not** contain or start the FastAPI backend or AI model.

## Connect from your phone

1. Deploy the Lumen AI backend to a reachable hosting service and confirm that its address opens in a browser. The service must use HTTPS.
2. Open the companion app.
3. Paste the full HTTPS service URL (for example, `https://your-service.example`) and tap **Connect to Lumen AI**.
4. The app remembers the server address on this device.

## Why localhost did not work

`127.0.0.1` and `localhost` mean the Android phone itself. They do not point to GitHub, Render, or a computer elsewhere. The previous APK prefilled `http://127.0.0.1:8000`, although no backend was running inside the APK. The updated app starts with an empty server field and only accepts HTTPS URLs.

For local development, run the backend on a computer/phone separately and use a properly secured HTTPS endpoint. Do not expose a development server directly to the public internet.

## Build and Play Protect

The GitHub Actions workflow creates a debug APK for testing. Debug APKs use a development signing certificate and are not Play Store releases. Play Protect may warn about apps installed from outside Play; this warning is not proof of malware, but users should only install builds from a repository they trust. A production release should be reviewed, signed with a protected release key, and distributed through a trusted channel. This project does not yet have a production signing key or Play Store release.

The companion requests only internet access. It does not bundle model weights or bypass provider quotas.
