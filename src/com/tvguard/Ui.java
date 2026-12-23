package com.tvguard;

import android.app.Activity;
import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.StateListDrawable;
import android.os.Handler;
import android.os.Looper;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.ArrayList;
import java.util.List;

/** 电视端（10 英尺界面）UI 小工具：大字号、遥控器焦点高亮。 */
public final class Ui {
    public static final int BG_TOP = 0xFF0F1B2D;
    public static final int BG_BOTTOM = 0xFF1B2D4A;
    public static final int BG = 0xFF0F1B2D;
    public static final int PANEL = 0xFF1B2A40;
    public static final int CARD = 0xFF22344D;
    public static final int STROKE = 0x26FFFFFF;
    public static final int ACCENT = 0xFFFFB300;
    public static final int ACCENT_SOFT = 0xFFFFD54F;
    public static final int ON_ACCENT = 0xFF1A1400;
    public static final int TEAL = 0xFF4DB6AC;
    public static final int TEAL_DARK = 0xFF124F4A;
    public static final int GREEN = 0xFF2E7D32;
    public static final int RED = 0xFFC62828;
    public static final int OK = 0xFF81C784;
    public static final int ERR = 0xFFEF9A9A;
    public static final int TEXT = 0xFFF2F5F8;
    public static final int SUB = 0xFF9FB0C3;
    public static final String[] LEVEL_NAMES = {"", "初级", "中级", "高级"};

    private Ui() {}

    public static int dp(Context c, float v) {
        return Math.round(TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, c.getResources().getDisplayMetrics()));
    }

    public static GradientDrawable rounded(int fill, int radiusDp, Context c) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(fill);
        g.setCornerRadius(dp(c, radiusDp));
        return g;
    }

    public static GradientDrawable stroked(int fill, int stroke, Context c) {
        GradientDrawable g = rounded(fill, 12, c);
        g.setStroke(dp(c, 1.5f), stroke);
        return g;
    }

    /** 页面背景：深蓝上下渐变。 */
    public static GradientDrawable bg(Context c) {
        GradientDrawable g = new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, new int[]{BG_TOP, BG_BOTTOM});
        g.setCornerRadius(0);
        return g;
    }

    private static ColorStateList textColor(int normal) {
        return new ColorStateList(
                new int[][]{{android.R.attr.state_pressed}, {android.R.attr.state_focused}, {android.R.attr.state_selected}, {}},
                new int[]{ON_ACCENT, ON_ACCENT, 0xFFE0F2F1, normal});
    }

    /** 普通按钮背景：常态深色描边，焦点态琥珀色实心。 */
    public static StateListDrawable normalBg(Context c) {
        StateListDrawable s = new StateListDrawable();
        s.addState(new int[]{android.R.attr.state_pressed}, rounded(ACCENT_SOFT, 12, c));
        s.addState(new int[]{android.R.attr.state_focused}, rounded(ACCENT, 12, c));
        s.addState(new int[]{android.R.attr.state_enabled}, stroked(CARD, STROKE, c));
        s.addState(new int[]{}, rounded(PANEL, 12, c));
        return s;
    }

    /** 可选中按钮背景：选中态青绿色，焦点态琥珀色。 */
    public static StateListDrawable toggleBg(Context c) {
        StateListDrawable s = new StateListDrawable();
        s.addState(new int[]{android.R.attr.state_pressed}, rounded(ACCENT_SOFT, 12, c));
        s.addState(new int[]{android.R.attr.state_focused}, rounded(ACCENT, 12, c));
        s.addState(new int[]{android.R.attr.state_selected}, stroked(TEAL_DARK, TEAL, c));
        s.addState(new int[]{}, stroked(CARD, STROKE, c));
        return s;
    }

    /** 带左侧琥珀色竖条的标题横幅，用于页面顶部。 */
    public static LinearLayout header(Context c, String title, String subtitle, float titleSp) {
        LinearLayout row = new LinearLayout(c);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setPadding(dp(c, 20), dp(c, 14), dp(c, 20), dp(c, 14));
        GradientDrawable g = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, new int[]{0xFF1D3557, PANEL});
        g.setCornerRadius(dp(c, 14));
        g.setStroke(dp(c, 1), 0x33FFFFFF);
        row.setBackground(g);
        View bar = new View(c);
        bar.setBackground(rounded(ACCENT, 2, c));
        row.addView(bar, new LinearLayout.LayoutParams(dp(c, 5), LinearLayout.LayoutParams.MATCH_PARENT));
        LinearLayout col = col(c);
        col.setPadding(dp(c, 14), 0, 0, 0);
        col.addView(text(c, title, titleSp, TEXT, true));
        if (subtitle != null && !subtitle.isEmpty()) {
            TextView st = text(c, subtitle, 17, SUB, false);
            st.setPadding(0, dp(c, 2), 0, dp(c, 2));
            col.addView(st);
        }
        row.addView(col, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1));
        return row;
    }

    /** 小节标题：琥珀色小方块 + 文字。 */
    public static LinearLayout sectionTitle(Context c, String title) {
        LinearLayout row = row(c);
        View dot = new View(c);
        dot.setBackground(rounded(ACCENT, 2, c));
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(dp(c, 8), dp(c, 20));
        lp.setMargins(0, 0, dp(c, 10), 0);
        row.addView(dot, lp);
        row.addView(text(c, title, 21, TEXT, true), new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1));
        return row;
    }

    /** 数据块：上方小标题，下方数值，带深色圆角底。 */
    public static LinearLayout tile(Context c, String label, TextView value) {
        LinearLayout col = col(c);
        col.setGravity(Gravity.CENTER);
        col.setPadding(dp(c, 8), dp(c, 10), dp(c, 8), dp(c, 10));
        col.setBackground(rounded(PANEL, 12, c));
        TextView l = text(c, label, 15, SUB, false);
        l.setGravity(Gravity.CENTER);
        col.addView(l);
        value.setGravity(Gravity.CENTER);
        col.addView(value);
        return col;
    }

    /** 105 -> "1 分 45 秒"；30 -> "30 秒"；120 -> "2 分钟"；0 -> "0 秒"。 */
    public static String duration(long sec) {
        if (sec <= 0) return "0 秒";
        long m = sec / 60, s = sec % 60;
        if (m == 0) return s + " 秒";
        if (s == 0) return m + " 分钟";
        return m + " 分 " + s + " 秒";
    }

    private static Button base(Context c, String text, float sp, View.OnClickListener l) {
        Button b = new Button(c);
        b.setText(text);
        b.setTextSize(sp);
        b.setAllCaps(false);
        b.setGravity(Gravity.CENTER);
        b.setPadding(dp(c, 18), dp(c, 6), dp(c, 18), dp(c, 6));
        b.setMinHeight(dp(c, 46));
        b.setMinWidth(dp(c, 46));
        b.setStateListAnimator(null);
        b.setOnClickListener(l);
        return b;
    }

    /** 恢复按钮默认样式（答题选项标色后用）。 */
    public static void resetButton(Button b, Context c) {
        b.setBackground(normalBg(c));
        b.setTextColor(textColor(TEXT));
    }

    public static Button btn(Context c, String text, float sp, View.OnClickListener l) {
        Button b = base(c, text, sp, l);
        b.setBackground(normalBg(c));
        b.setTextColor(textColor(TEXT));
        return b;
    }

    /** 可选中按钮（年级/科目/难度）。 */
    public static Button toggle(Context c, String text, float sp, View.OnClickListener l) {
        Button b = base(c, text, sp, l);
        b.setBackground(toggleBg(c));
        b.setTextColor(textColor(TEXT));
        return b;
    }

    /** 减号 / 加号小按钮。 */
    public static Button small(Context c, String text, View.OnClickListener l) {
        Button b = btn(c, text, 20, l);
        b.setPadding(dp(c, 6), dp(c, 4), dp(c, 6), dp(c, 4));
        b.setLayoutParams(new LinearLayout.LayoutParams(dp(c, 56), dp(c, 48)));
        return b;
    }

    public static TextView text(Context c, String text, float sp, int color, boolean bold) {
        TextView t = new TextView(c);
        t.setText(text);
        t.setTextSize(sp);
        t.setTextColor(color);
        t.setPadding(0, dp(c, 4), 0, dp(c, 4));
        if (bold) t.setTypeface(null, android.graphics.Typeface.BOLD);
        return t;
    }

    public static LinearLayout col(Context c) {
        LinearLayout l = new LinearLayout(c);
        l.setOrientation(LinearLayout.VERTICAL);
        return l;
    }

    public static LinearLayout row(Context c) {
        LinearLayout l = new LinearLayout(c);
        l.setOrientation(LinearLayout.HORIZONTAL);
        l.setGravity(Gravity.CENTER_VERTICAL);
        return l;
    }

    public static LinearLayout card(Context c) {
        LinearLayout l = new LinearLayout(c);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(dp(c, 18), dp(c, 12), dp(c, 18), dp(c, 14));
        GradientDrawable g = rounded(PANEL, 14, c);
        g.setStroke(dp(c, 1), STROKE);
        l.setBackground(g);
        return l;
    }

    public static ScrollView scroll(Context c, View content) {
        ScrollView s = new ScrollView(c);
        s.setFillViewport(true);
        s.addView(content);
        s.setVerticalScrollBarEnabled(false);
        s.setBackground(bg(c));
        return s;
    }

    /** 宽度按权重分配的布局参数。 */
    public static LinearLayout.LayoutParams weight(Context c, float w, int marginDp) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, w);
        lp.setMargins(dp(c, marginDp), dp(c, marginDp), dp(c, marginDp), dp(c, marginDp));
        return lp;
    }

    /** 纵向容器里占满一行宽度的布局参数（纵向容器中不能用 weight 分配宽度）。 */
    public static LinearLayout.LayoutParams full(Context c, int marginDp) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        lp.setMargins(dp(c, marginDp), dp(c, marginDp), dp(c, marginDp), dp(c, marginDp));
        return lp;
    }

    public static LinearLayout.LayoutParams wrap(Context c, int marginDp) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        lp.setMargins(dp(c, marginDp), dp(c, marginDp), dp(c, marginDp), dp(c, marginDp));
        return lp;
    }

    public static View space(Context c, int dp) {
        View v = new View(c);
        v.setLayoutParams(new LinearLayout.LayoutParams(1, dp(c, dp)));
        return v;
    }

    /** 小号的次要按钮（「家长入口」「返回」等）。 */
    public static Button minor(Context c, String text, View.OnClickListener l) {
        Button b = btn(c, text, 17, l);
        b.setBackground(normalBg(c));
        return b;
    }

    public static void hideSystemBars(Activity a) {
        View v = a.getWindow().getDecorView();
        v.setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }

    public static String minutes(long ms) {
        long m = Math.max(0, Math.round(ms / 60000.0));
        if (m < 60) return m + " 分钟";
        return (m / 60) + " 小时 " + (m % 60) + " 分";
    }

    public static String historyLine() {
        String[] h = Prefs.history();
        List<String> out = new ArrayList<>();
        int start = Math.max(0, h.length - 7);
        for (int i = start; i < h.length; i++) {
            String[] kv = h[i].split(":");
            if (kv.length == 2 && kv[0].length() == 8) {
                out.add(kv[0].substring(4, 6) + "月" + kv[0].substring(6, 8) + "日：" + kv[1] + " 分钟");
            }
        }
        if (out.isEmpty()) return "暂无记录";
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < out.size(); i++) {
            if (i > 0) sb.append("    ");
            sb.append(out.get(i));
        }
        return sb.toString();
    }

    /** 数字密码键盘。输入满 4 位自动回调。 */
    public abstract static class PinPad {
        public abstract void onEnter(String pin);

        private final StringBuilder buf = new StringBuilder();
        private TextView dots;
        private final Context c;
        private final Handler h = new Handler(Looper.getMainLooper());

        public PinPad(Context c) { this.c = c; }

        public View build(String title, String hint) {
            LinearLayout root = col(c);
            root.setGravity(Gravity.CENTER_HORIZONTAL);
            root.addView(text(c, title, 28, TEXT, true));
            dots = text(c, "", 34, ACCENT, true);
            dots.setGravity(Gravity.CENTER);
            dots.setPadding(0, dp(c, 10), 0, dp(c, 6));
            root.addView(dots);
            TextView hintView = text(c, hint, 16, SUB, false);
            root.addView(hintView);
            root.addView(space(c, 6));

            String[][] keys = {{"1", "2", "3"}, {"4", "5", "6"}, {"7", "8", "9"}, {"清空", "0", "删除"}};
            for (String[] r : keys) {
                LinearLayout row = row(c);
                row.setGravity(Gravity.CENTER);
                for (String k : r) {
                    Button b = btn(c, k, 22, v -> {
                        if (buf.length() == 4) return; // 等待校验中
                        if (k.equals("清空")) buf.setLength(0);
                        else if (k.equals("删除")) {
                            int n = buf.length();
                            if (n > 0) buf.deleteCharAt(n - 1);
                        } else buf.append(k);
                        refresh();
                        if (buf.length() == 4) {
                            final String pin = buf.toString();
                            h.postDelayed(() -> { buf.setLength(0); refresh(); onEnter(pin); }, 200);
                        }
                    });
                    row.addView(b, weight(c, 1, 5));
                }
                root.addView(row);
            }
            refresh();
            return root;
        }

        public void clear() { buf.setLength(0); refresh(); }

        private void refresh() {
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < 4; i++) sb.append(i < buf.length() ? "●" : "○").append(' ');
            dots.setText(sb.toString().trim());
        }
    }

    public static void toast(Context c, String msg) {
        android.widget.Toast.makeText(c.getApplicationContext(), msg, android.widget.Toast.LENGTH_LONG).show();
    }
}
