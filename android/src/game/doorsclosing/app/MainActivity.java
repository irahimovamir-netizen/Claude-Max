package game.doorsclosing.app;

import android.app.Activity;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.view.Display;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/** One full-screen web view that runs the game from the files inside the package. */
public final class MainActivity extends Activity {
    // Answered from the package below, never from the network. A fixed https address gives the
    // game its own storage for best rides and settings.
    private static final String HOST = "appassets.androidplatform.net";
    private static final String HOME = "https://" + HOST + "/index.html";
    private WebView web;

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        WindowManager.LayoutParams p = w.getAttributes();
        if (Build.VERSION.SDK_INT >= 28) p.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        p.preferredDisplayModeId = sixtyHertz();
        w.setAttributes(p);
        open();
    }

    /** The screen mode at the current resolution whose rate is closest to 60 a second. */
    private int sixtyHertz() {
        Display d = getWindowManager().getDefaultDisplay();
        Display.Mode now = d.getMode(), best = now;
        for (Display.Mode m : d.getSupportedModes()) {
            if (m.getPhysicalWidth() != now.getPhysicalWidth() || m.getPhysicalHeight() != now.getPhysicalHeight()) continue;
            if (Math.abs(m.getRefreshRate() - 60f) < Math.abs(best.getRefreshRate() - 60f)) best = m;
        }
        return best.getModeId();
    }

    private void open() {
        web = new WebView(this);
        web.setBackgroundColor(Color.rgb(11, 13, 11));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setLongClickable(false);
        web.setOnLongClickListener(v -> true);
        web.setHapticFeedbackEnabled(false);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setSupportZoom(false);
        s.setTextZoom(100);
        if (Build.VERSION.SDK_INT >= 26) web.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, false);
        web.setWebViewClient(new Files());
        setContentView(web, new ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        web.loadUrl(HOME);
        hideBars();
    }

    private final class Files extends WebViewClient {
        private final Map<String, String> types = new HashMap<>();

        Files() {
            types.put("html", "text/html");
            types.put("js", "text/javascript");
            types.put("css", "text/css");
            types.put("txt", "text/plain");
        }

        @Override
        public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
            String path = r.getUrl().getPath();
            if (HOST.equals(r.getUrl().getHost()) && path != null && path.length() > 1) {
                String type = types.get(path.substring(path.lastIndexOf('.') + 1));
                try {
                    return new WebResourceResponse(type == null ? "application/octet-stream" : type, "utf-8", getAssets().open("www" + path));
                } catch (IOException e) {
                    // falls through to "not found"
                }
            }
            return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
            return !HOST.equals(r.getUrl().getHost()); // the game has no links out
        }

        @Override
        public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
            ((ViewGroup) v.getParent()).removeView(v); // the system took the page's memory: start it again
            v.destroy();
            if (web == v) open();
            return true;
        }
    }

    @SuppressWarnings("deprecation")
    private void hideBars() {
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }

    @Override
    public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        if (focus) hideBars();
    }

    /** Back closes a menu or pauses the ride; on the title screen it leaves the game. */
    @Override
    public boolean onKeyDown(int code, KeyEvent e) {
        if (code != KeyEvent.KEYCODE_BACK) return super.onKeyDown(code, e);
        if (e.getRepeatCount() == 0) web.evaluateJavascript("!!(window.G&&G.game&&G.game.back&&G.game.back())", used -> {
            if (!"true".equals(used)) moveTaskToBack(true);
        });
        return true;
    }

    @Override
    protected void onPause() {
        web.onPause(); // the page sees that it is hidden, pauses the ride and goes quiet
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.onResume();
        hideBars();
    }

    @Override
    protected void onDestroy() {
        web.destroy();
        super.onDestroy();
    }
}
