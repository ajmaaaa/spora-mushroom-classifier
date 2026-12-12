package com.spora.app;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.WindowInsets;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.Collections;

public final class MainActivity extends Activity {
    private static final String HOST = "spora.local";
    private static final String START = "https://" + HOST + "/shared/app/index.html";
    private static final Uri CAMERA = Uri.parse("https://" + HOST + "/camera");
    static final String PHOTO_SPECIES = "com.spora.app.PHOTO_SPECIES";
    private WebView web;

    private static boolean local(Uri uri) {
        return "https".equals(uri.getScheme()) && HOST.equals(uri.getAuthority())
                && uri.getPath() != null && uri.getPath().startsWith("/shared/")
                && !uri.getPathSegments().contains("..") && !uri.getPathSegments().contains(".");
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        if (Build.VERSION.SDK_INT >= 30) getWindow().setDecorFitsSystemWindows(false);
        web = new WebView(this);
        int background = Color.rgb(16, 17, 20);
        web.setBackgroundColor(background);
        FrameLayout surface = new FrameLayout(this);
        surface.setBackgroundColor(background);
        surface.addView(web, new FrameLayout.LayoutParams(-1, -1));
        surface.setOnApplyWindowInsetsListener((view, insets) -> {
            if (Build.VERSION.SDK_INT >= 30) {
                Insets pad = insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                view.setPadding(pad.left, pad.top, pad.right, Math.max(pad.bottom, insets.getInsets(WindowInsets.Type.ime()).bottom));
            }
            return insets;
        });
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setAllowFileAccess(false);
        web.getSettings().setAllowContentAccess(false);
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (CAMERA.equals(uri)) {
                    if (request.isForMainFrame() && request.hasGesture()) finish();
                    return true;
                }
                if (local(uri)) return false;
                if (request.isForMainFrame() && request.hasGesture() && "https".equals(uri.getScheme())) {
                    try { startActivity(new Intent(Intent.ACTION_VIEW, uri)); }
                    catch (ActivityNotFoundException e) { Toast.makeText(MainActivity.this, "Tidak ada browser untuk membuka rujukan.", Toast.LENGTH_SHORT).show(); }
                }
                return true;
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (!local(uri) || !"GET".equals(request.getMethod())) return error(403, "Forbidden");
                String name = uri.getPath().substring(1);
                String type = name.endsWith(".html") ? "text/html" : name.endsWith(".js") ? "text/javascript"
                        : name.endsWith(".css") ? "text/css" : name.endsWith(".json") ? "application/json"
                        : name.endsWith(".mp3") ? "audio/mpeg" : name.endsWith(".webp") ? "image/webp" : "text/plain";
                String encoding = type.startsWith("audio/") || type.startsWith("image/") ? null : "UTF-8";
                try {
                    return new WebResourceResponse(type, encoding, getAssets().open(name));
                } catch (IOException e) { return error(404, "Not Found"); }
            }
        });
        setContentView(surface);
        if (state == null || web.restoreState(state) == null) {
            String species = getIntent().getStringExtra(PHOTO_SPECIES);
            web.loadUrl(species == null ? START : Uri.parse(START).buildUpon().appendQueryParameter("species", species).build().toString());
        }
    }

    private static WebResourceResponse error(int status, String reason) {
        return new WebResourceResponse("text/plain", "UTF-8", status, reason, Collections.emptyMap(), new ByteArrayInputStream(new byte[0]));
    }

    @Override protected void onSaveInstanceState(Bundle state) { web.saveState(state); super.onSaveInstanceState(state); }
    @Override protected void onPause() { web.onPause(); super.onPause(); }
    @Override protected void onResume() { super.onResume(); web.onResume(); }
    @Override protected void onDestroy() { ((android.view.ViewGroup)web.getParent()).removeView(web); web.destroy(); super.onDestroy(); }
}
