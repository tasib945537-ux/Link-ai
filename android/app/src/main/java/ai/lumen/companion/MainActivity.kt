package ai.lumen.companion

import android.app.Activity
import android.os.Bundle
import android.view.ViewGroup
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView

class MainActivity : Activity() {
    private lateinit var address: EditText
    private lateinit var browser: WebView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val prefs = getSharedPreferences("lumen", MODE_PRIVATE)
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
            hint = "Your Lumen server URL"
            setText(prefs.getString("server_url", "http://127.0.0.1:8000"))
            textSize = 14f
        }
        val open = Button(this).apply {
            text = "Connect to Lumen AI"
            setOnClickListener {
                val url = address.text.toString().trim().trimEnd('/')
                if (url.startsWith("https://") || url.startsWith("http://")) {
                    prefs.edit().putString("server_url", url).apply()
                    browser.loadUrl(url)
                } else {
                    address.error = "Enter a valid http:// or https:// server URL"
                }
            }
        }
        browser = WebView(this).apply {
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            webViewClient = WebViewClient()
            webChromeClient = WebChromeClient()
        }
        root.addView(heading)
        root.addView(address, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT
        ))
        root.addView(open)
        root.addView(browser, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f
        ))
        setContentView(root)
        val saved = prefs.getString("server_url", "http://127.0.0.1:8000") ?: "http://127.0.0.1:8000"
        if (saved.startsWith("https://") || saved.startsWith("http://")) browser.loadUrl(saved)
    }

    override fun onBackPressed() {
        if (::browser.isInitialized && browser.canGoBack()) browser.goBack()
        else super.onBackPressed()
    }

    override fun onDestroy() {
        if (::browser.isInitialized) browser.destroy()
        super.onDestroy()
    }
}
