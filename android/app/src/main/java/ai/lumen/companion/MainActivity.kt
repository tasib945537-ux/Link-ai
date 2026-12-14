package ai.lumen.companion

import android.app.Activity
import android.net.Uri
import android.os.Bundle
import android.view.ViewGroup
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView

class MainActivity : Activity() {\n    private val defaultServerUrl = "https://lumen-ai-web-58i2.onrender.com"
    private lateinit var address: EditText
    private lateinit var browser: WebView
    private lateinit var status: TextView

    private fun validServerUrl(value: String): Boolean {
        val uri = runCatching { Uri.parse(value.trim()) }.getOrNull() ?: return false
        return uri.scheme.equals("https", ignoreCase = true) &&
            !uri.host.isNullOrBlank() &&
            uri.userInfo.isNullOrBlank() &&
            uri.query.isNullOrBlank() &&
            uri.fragment.isNullOrBlank()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val prefs = getSharedPreferences("lumen", MODE_PRIVATE)
        val saved = prefs.getString("server_url", defaultServerUrl) ?: defaultServerUrl
        val safeSaved = if (validServerUrl(saved)) saved else ""
        if (saved != safeSaved) prefs.edit().putString("server_url", defaultServerUrl).apply()

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(12, 12, 12, 8)
        }
        val heading = TextView(this).apply {
            text = "✦ LUMEN AI  ·  COMPANION"
            textSize = 18f
            setPadding(4, 8, 4, 10)
        }
        address = EditText(this).apply {
            setSingleLine(true)
            hint = "https://your-lumen-server.example"
            setText(safeSaved)
            textSize = 14f
            inputType = android.text.InputType.TYPE_CLASS_TEXT or
                android.text.InputType.TYPE_TEXT_VARIATION_URI
        }
        val open = Button(this).apply {
            text = "Connect to Lumen AI"
            setOnClickListener {
                val url = address.text.toString().trim().trimEnd('/')
                if (!validServerUrl(url)) {
                    address.error = "Enter your server's HTTPS URL"
                    status.text = "Use the public HTTPS address of your deployed Lumen AI server. The app does not run the AI backend itself."
                    return@setOnClickListener
                }
                prefs.edit().putString("server_url", url).apply()
                status.text = "Connecting to $url …"
                browser.loadUrl(url)
            }
        }
        status = TextView(this).apply {
            text = if (safeSaved.isBlank()) {
                "Lumen AI web server is ready to connect. Tap Connect to open the hosted workspace."
            } else {
                "Saved server: $safeSaved"
            }
            textSize = 12f
            setPadding(4, 6, 4, 8)
        }
        browser = WebView(this).apply {
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.allowFileAccess = false
            settings.allowContentAccess = false
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                    return !request.url.scheme.equals("https", ignoreCase = true)
                }

                override fun onPageFinished(view: WebView, url: String) {
                    status.text = "Connected: $url"
                }

                override fun onReceivedError(view: WebView, request: WebResourceRequest, error: WebResourceError) {
                    if (request.isForMainFrame) {
                        status.text = "Could not reach the server. Check the HTTPS URL and make sure the Lumen AI service is running."
                    }
                }
            }
            webChromeClient = WebChromeClient()
        }
        root.addView(heading)
        root.addView(address, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
        ))
        root.addView(open)
        root.addView(status)
        root.addView(browser, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f
        ))
        setContentView(root)
        if (safeSaved.isNotBlank()) browser.loadUrl(safeSaved)
    }

    @Deprecated("Deprecated in Android API")
    override fun onBackPressed() {
        if (::browser.isInitialized && browser.canGoBack()) browser.goBack()
        else super.onBackPressed()
    }

    override fun onDestroy() {
        if (::browser.isInitialized) {
            browser.stopLoading()
            browser.loadUrl("about:blank")
            browser.destroy()
        }
        super.onDestroy()
    }
}
