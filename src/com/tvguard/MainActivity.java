package com.tvguard;

import android.app.Activity;
import android.content.Intent;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.provider.Settings;
import android.text.SpannableString;
import android.text.Spanned;
import android.text.method.LinkMovementMethod;
import android.text.style.ClickableSpan;
import android.text.style.ForegroundColorSpan;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** 启动入口：首次设置家长密码 → 密码验证 → 家长设置面板。 */
public class MainActivity extends Activity {
    private LinearLayout root;
    private View pinView, dashView;
    private View currentView;
    private String pendingPin;
    private TextView statUsed, statLimit, statRemain, statBonus, overlayState, serviceState, historyText, bankState;
    private Button monitorBtn;
    private final Handler h = new Handler();
    private final Runnable ticker = new Runnable() {
        @Override
        public void run() {
            refreshStats();
            h.postDelayed(this, 1000);
        }
    };

    private boolean unlocked;          // 本轮是否已通过密码验证
    private long authUntil;            // 从悬浮窗授权页返回的宽限截止时刻（仅家长点「授权」后一次有效）

    private interface Save { void save(int v); }

    private interface Fmt { String fmt(int v); }

    private static final Fmt RAW = v -> v + "";

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        Ui.hideSystemBars(this);
        if (Prefs.privacyAccepted()) MonitorService.start(this);

        root = Ui.col(this);
        ScrollView sc = Ui.scroll(this, root);
        setContentView(sc);
        if (!Prefs.privacyAccepted()) showPrivacyPrompt();
        else if (!Prefs.pinSet()) showSetup(); else showPin();
    }

    @Override
    public void onBackPressed() {
        // 首次弹窗未作选择时，返回键按「不同意并退出」处理，避免绕过弹窗直接进入
        if (!Prefs.privacyAccepted()) { agreeExit(); return; }
        if (!unlocked) {
            // 密码页、设置密码页按返回键不能进入设置（否则任何人都能绕过密码）
            if (Prefs.pinSet() && currentView != null && currentView != pinView) showPin();
            return;
        }
        if (currentView != dashView) { showDashboard(); return; }
        super.onBackPressed();
    }

    // ---------- 隐私政策 ----------

    /** 首次启动的隐私政策弹窗：未点「同意」前，不启动任何监控服务，也无法进入后续页面。 */
    private void showPrivacyPrompt() {
        LinearLayout box = Ui.col(this);
        int pad = Ui.dp(this, 40);
        box.setPadding(pad, Ui.dp(this, 32), pad, pad);
        GradientDrawable bg = Ui.rounded(Ui.PANEL, 20, this);
        bg.setStroke(Ui.dp(this, 2), Ui.ACCENT);
        box.setBackground(bg);

        LinearLayout head = Ui.header(this, "隐私政策", "请阅读并同意后使用「电视时光卫士」（本弹窗只会在首次启动时出现）", 30);
        box.addView(head, Ui.full(this, 0));

        box.addView(Ui.text(this,
                "欢迎您使用「电视时光卫士」。我们非常重视您和孩子的个人信息保护。请您在使用前阅读并理解《隐私政策》，特别是加粗处理个人信息的目的、方式和范围：",
                18, Ui.TEXT, false), Ui.full(this, 6));

        // 内嵌可滚动的政策正文，确保在电视没有浏览器时也能完整阅读
        LinearLayout bodyBox = Ui.col(this);
        TextView body = Ui.text(this, Policy.FULL, 17, Ui.TEXT, false);
        body.setLineSpacing(Ui.dp(this, 4), 1.05f);
        bodyBox.addView(body);
        bodyBox.setPadding(Ui.dp(this, 22), Ui.dp(this, 14), Ui.dp(this, 22), Ui.dp(this, 14));
        bodyBox.setBackground(Ui.rounded(Ui.CARD, 12, this));
        ScrollView bodyScroll = new ScrollView(this);
        bodyScroll.addView(bodyBox);
        LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, Ui.dp(this, 270));
        blp.setMargins(0, Ui.dp(this, 6), 0, Ui.dp(this, 6));
        box.addView(bodyScroll, blp);

        box.addView(Ui.text(this, "摘要：不收集、不上传、不共享任何个人信息，无广告、无第三方 SDK，数据只存在这台电视上。联系邮箱：zjm881001@126.com",
                15, Ui.ACCENT_SOFT, false), Ui.full(this, 2));
        box.addView(linkText(), Ui.full(this, 2));

        LinearLayout btns = Ui.row(this);
        Button no = Ui.btn(this, "不同意并退出", 21, v -> agreeExit());
        Button yes = Ui.btn(this, "同意并继续", 22, v -> agreePrivacy());
        no.setMinHeight(Ui.dp(this, 56));
        yes.setMinHeight(Ui.dp(this, 56));
        btns.addView(no, weight(1, 10));
        btns.addView(yes, weight(1.4f, 10));
        box.addView(btns, Ui.full(this, 8));

        setView(box);
        yes.requestFocus();
    }

    private View linkText() {
        String label = "点击这里查看《隐私政策》全文（在线网页）";
        TextView t = Ui.text(this, "", 16, Ui.SUB, false);
        SpannableString ss = new SpannableString(label);
        ss.setSpan(new ClickableSpan() {
            @Override
            public void onClick(View widget) { openOnlinePolicy(); }
        }, 0, label.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        ss.setSpan(new ForegroundColorSpan(Ui.TEAL), 0, label.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        t.setText(ss);
        t.setMovementMethod(LinkMovementMethod.getInstance());
        return t;
    }

    private void openOnlinePolicy() {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(Policy.URL)));
        } catch (Exception e) {
            Ui.toast(this, "这台电视没有可用的浏览器，正文已全部显示在上方，或请用电脑访问 " + Policy.URL);
        }
    }

    private void agreePrivacy() {
        Prefs.acceptPrivacy();
        MonitorService.start(this);
        Ui.toast(this, "已同意隐私政策");
        if (!Prefs.pinSet()) showSetup(); else showPin();
    }

    private void agreeExit() {
        Ui.toast(this, "未同意隐私政策，应用不会收集或记录任何信息并退出");
        finish();
    }

    /** 设置页中随时查阅隐私政策全文。 */
    private void showPrivacyFull() {
        LinearLayout col = Ui.col(this);
        col.setPadding(Ui.dp(this, 40), Ui.dp(this, 28), Ui.dp(this, 40), Ui.dp(this, 32));
        LinearLayout head = Ui.header(this, "隐私政策", "版本 V1.0 · 生效日期 2026 年 12 月 23 日", 28);
        head.addView(Ui.btn(this, "返回", 17, v -> showDashboard()), Ui.wrap(this, 0));
        col.addView(head);
        LinearLayout card = Ui.card(this);
        TextView body = Ui.text(this, Policy.FULL, 18, Ui.TEXT, false);
        body.setLineSpacing(Ui.dp(this, 5), 1.05f);
        card.addView(body);
        col.addView(card);
        col.addView(Ui.space(this, 10));
        col.addView(Ui.btn(this, "在浏览器中打开在线版本", 18, v -> openOnlinePolicy()));
        setView(col);
    }

    @Override
    protected void onResume() {
        super.onResume();
        Ui.hideSystemBars(this);
        MonitorService.settingsVisible = true;
        MonitorService.start(this);
        // 离开过前台（按 Home、打开答题测试页、跳到系统设置页）后设置页一律重新上锁，
        // 否则答题页关闭时会直接回到家长设置，孩子无需密码就能改配置。
        long now = android.os.SystemClock.elapsedRealtime();
        if (Prefs.privacyAccepted() && Prefs.pinSet()) {
            boolean fromLock = now - MonitorService.parentPassAt < 2000;
            MonitorService.parentPassAt = 0;
            boolean fromAuth = now < authUntil;
            authUntil = 0;
            if (fromLock) showDashboard();
            else if (!fromAuth) unlocked = false;
            if (!unlocked && currentView != pinView) showPin();
        }
        QBank.load(this); // 首次加载失败时在这里重试
        h.removeCallbacks(ticker);
        h.post(ticker);
        refreshStats();
    }

    @Override
    protected void onStop() {
        MonitorService.settingsVisible = false;
        h.removeCallbacks(ticker);
        super.onStop();
    }

    private void setView(View v) {
        currentView = v;
        root.removeAllViews();
        root.addView(v);
        if (v == dashView) { unlocked = true; refreshStats(); }
        else if (v == pinView) unlocked = false;
    }

    // ---------- 密码 ----------

    private View wrap(View inner) {
        LinearLayout col = Ui.col(this);
        col.setPadding(Ui.dp(this, 48), Ui.dp(this, 40), Ui.dp(this, 48), Ui.dp(this, 32));
        col.addView(inner);
        return col;
    }

    private void showSetup() {
        pendingPin = null;
        LinearLayout col = Ui.col(this);
        col.addView(Ui.header(this, "欢迎使用电视时光卫士", "请设置一个 4 位家长密码，用于进入设置和临时解锁。请勿告诉孩子。", 28));
        col.addView(Ui.space(this, 12));
        LinearLayout card = Ui.card(this);
        Ui.PinPad pad = new Ui.PinPad(this) {
            @Override
            public void onEnter(String pin) {
                if (pendingPin == null) {
                    pendingPin = pin;
                    Ui.toast(MainActivity.this, "请再输入一次确认密码");
                    showSetupConfirm();
                }
            }
        };
        card.addView(pad.build("设置家长密码", "请输入 4 位数字"));
        col.addView(card);
        pinView = col;
        setView(pinView);
    }

    private void showSetupConfirm() {
        LinearLayout col = Ui.col(this);
        col.addView(Ui.header(this, "欢迎使用电视时光卫士", "请设置一个 4 位家长密码，用于进入设置和临时解锁。请勿告诉孩子。", 28));
        col.addView(Ui.space(this, 12));
        LinearLayout card = Ui.card(this);
        Ui.PinPad pad = new Ui.PinPad(this) {
            @Override
            public void onEnter(String pin) {
                if (pin.equals(pendingPin)) {
                    Prefs.setPin(pin);
                    pendingPin = null;
                    Ui.toast(MainActivity.this, "密码已设置");
                    showDashboard();
                } else {
                    pendingPin = null;
                    Ui.toast(MainActivity.this, "两次输入不一致，请重新设置");
                    showSetup();
                }
            }
        };
        card.addView(pad.build("请再次输入密码", "确认密码"));
        col.addView(card);
        pinView = col;
        setView(pinView);
    }

    private void showPin() {
        LinearLayout col = Ui.col(this);
        col.addView(Ui.header(this, "电视时光卫士", "请输入家长密码进入设置", 28));
        col.addView(Ui.space(this, 12));
        LinearLayout card = Ui.card(this);
        Ui.PinPad pad = new Ui.PinPad(this) {
            @Override
            public void onEnter(String pin) {
                if (Prefs.checkPin(pin)) showDashboard();
                else Ui.toast(MainActivity.this, "密码错误");
            }
        };
        card.addView(pad.build("家长密码", "请输入 4 位家长密码"));
        col.addView(card);
        pinView = col;
        setView(pinView);
    }

    // ---------- 设置面板 ----------

    private LinearLayout.LayoutParams weight(float w, int m) { return Ui.weight(this, w, m); }

    private TextView stat(String label) {
        TextView t = Ui.text(this, label, 18, Ui.TEXT, false);
        t.setGravity(View.TEXT_ALIGNMENT_CENTER);
        return t;
    }

    private void stepRow(LinearLayout card, String label, int min, int max, int step, int init, Save save) {
        stepRow(card, label, min, max, step, init, save, RAW);
    }

    private void stepRow(LinearLayout card, String label, int min, int max, int step, int init, Save save, Fmt fmt) {
        LinearLayout row = Ui.row(this);
        TextView l = Ui.text(this, label, 19, Ui.TEXT, false);
        row.addView(l, weight(1, 4));
        final TextView val = Ui.text(this, fmt.fmt(init), 19, Ui.ACCENT, true);
        val.setGravity(Gravity.CENTER);
        val.setMinWidth(Ui.dp(this, 96));
        row.addView(val, Ui.wrap(this, 4));
        final int[] cur = {init};
        Button minus = Ui.small(this, "−", v -> {
            if (cur[0] - step >= min) cur[0] -= step;
            val.setText(fmt.fmt(cur[0]));
            save.save(cur[0]);
        });
        Button plus = Ui.small(this, "+", v -> {
            if (cur[0] + step <= max) cur[0] += step;
            val.setText(fmt.fmt(cur[0]));
            save.save(cur[0]);
        });
        row.addView(minus, Ui.wrap(this, 4));
        row.addView(plus, Ui.wrap(this, 4));
        card.addView(row);
    }

    private void showDashboard() {
        LinearLayout col = Ui.col(this);
        col.setPadding(Ui.dp(this, 40), Ui.dp(this, 28), Ui.dp(this, 40), Ui.dp(this, 32));

        LinearLayout head = Ui.header(this, "电视时光卫士 · 家长设置", "到达每日时长后，电视会全屏弹出答题页，答对可获得额外观看时间", 28);
        head.addView(Ui.btn(this, "退出", 17, v -> finish()), Ui.wrap(this, 0));
        col.addView(head);
        col.addView(Ui.space(this, 10));

        LinearLayout stats = Ui.row(this);
        statUsed = stat(""); statUsed.setTextColor(0xFFFFD54F);
        statLimit = stat(""); statBonus = stat(""); statRemain = stat(""); statRemain.setTextColor(0xFF80CBC4);
        stats.addView(Ui.tile(this, "今日已用", statUsed), weight(1, 4));
        stats.addView(Ui.tile(this, "每日时长", statLimit), weight(1, 4));
        stats.addView(Ui.tile(this, "奖励余额", statBonus), weight(1, 4));
        stats.addView(Ui.tile(this, "还可观看", statRemain), weight(1, 4));
        col.addView(stats);

        // 每日时长
        LinearLayout c1 = Ui.card(this);
        c1.addView(Ui.sectionTitle(this, "每日观看时长"));
        c1.addView(Ui.text(this, "按电视亮屏时间累计；关机、待机不计时", 15, Ui.SUB, false));
        stepRow(c1, "上学日（周一至周五）", 0, 480, 15, Prefs.weekdayLimitMin(), Prefs::setWeekdayLimitMin);
        stepRow(c1, "周末（周六、周日）", 0, 480, 15, Prefs.weekendLimitMin(), Prefs::setWeekendLimitMin);
        col.addView(c1);
        col.addView(Ui.space(this, 8));

        // 答题奖励
        LinearLayout c2 = Ui.card(this);
        c2.addView(Ui.sectionTitle(this, "答题奖励"));
        c2.addView(Ui.text(this, "时间用完后，孩子答对题目可获得对应时长的观看时间（默认 30 秒 / 1 分钟 / 2 分钟）", 15, Ui.SUB, false));
        Fmt sec = v -> Ui.duration(v);
        stepRow(c2, "初级题奖励", 0, 600, 15, Prefs.rewardSecFor(1), v -> Prefs.setRewardSecFor(1, v), sec);
        stepRow(c2, "中级题奖励", 0, 600, 15, Prefs.rewardSecFor(2), v -> Prefs.setRewardSecFor(2, v), sec);
        stepRow(c2, "高级题奖励", 0, 600, 15, Prefs.rewardSecFor(3), v -> Prefs.setRewardSecFor(3, v), sec);
        stepRow(c2, "每日最多奖励（0 为不允许答题）", 0, 240, 10, Prefs.quizCapMin(), Prefs::setQuizCapMin);
        col.addView(c2);
        col.addView(Ui.space(this, 8));

        // 年级与监控
        LinearLayout c3 = Ui.card(this);
        c3.addView(Ui.sectionTitle(this, "年级与监控"));
        LinearLayout grow = Ui.row(this);
        grow.addView(Ui.text(this, "答题年级", 19, Ui.TEXT, false), weight(1, 4));
        Button gradeBtn = Ui.btn(this, "", 19, null);
        gradeBtn.setOnClickListener(v -> {
            int g = Prefs.gradeLock();
            int next = g < 0 ? 4 : g < 6 ? g + 1 : -1;
            Prefs.setGradeLock(next);
            gradeBtn.setText(gradeText(next));
        });
        gradeBtn.setText(gradeText(Prefs.gradeLock()));
        grow.addView(gradeBtn, weight(1.2f, 4));
        c3.addView(grow);

        LinearLayout mrow = Ui.row(this);
        mrow.addView(Ui.text(this, "时长监控", 19, Ui.TEXT, false), weight(1, 4));
        monitorBtn = Ui.btn(this, "", 19, v -> {
            Prefs.setMonitoring(!Prefs.monitoring());
            refreshStats();
        });
        mrow.addView(monitorBtn, weight(1.2f, 4));
        c3.addView(mrow);

        LinearLayout orow = Ui.row(this);
        orow.addView(Ui.text(this, "悬浮窗权限（必须）", 19, Ui.TEXT, false), weight(1, 4));
        overlayState = Ui.text(this, "", 18, Ui.TEXT, true);
        orow.addView(overlayState, weight(0.7f, 4));
        Button req = Ui.btn(this, "授权", 18, v -> requestOverlay());
        orow.addView(req, weight(0.5f, 4));
        c3.addView(orow);
        c3.addView(Ui.text(this, "没有悬浮窗权限，时间到了也无法弹出答题页。若电视上没有这个开关，可用电脑通过 adb 授权。", 14, Ui.SUB, false));
        col.addView(c3);
        col.addView(Ui.space(this, 8));

        // 家长操作
        LinearLayout c4 = Ui.card(this);
        c4.addView(Ui.sectionTitle(this, "家长操作"));
        LinearLayout arow = Ui.row(this);
        Button test = Ui.btn(this, "立即测试答题页", 18, v -> {
            if (!Settings.canDrawOverlays(this)) Ui.toast(this, "建议先开启悬浮窗权限，否则按 Home 键后不会重新弹出");
            startActivity(new Intent(this, LockActivity.class).putExtra("test", true));
        });
        arow.addView(test, weight(1, 4));
        Button reset = Ui.btn(this, "今日时长清零", 18, v -> {
            Prefs.resetToday();
            refreshStats();
        });
        arow.addView(reset, weight(1, 4));
        Button chpin = Ui.btn(this, "修改密码", 18, v -> showSetup());
        arow.addView(chpin, weight(1, 4));
        Button pol = Ui.btn(this, "隐私政策", 18, v -> showPrivacyFull());
        arow.addView(pol, weight(1, 4));
        c4.addView(arow);
        col.addView(c4);
        col.addView(Ui.space(this, 8));

        LinearLayout c5 = Ui.card(this);
        c5.addView(Ui.sectionTitle(this, "最近 7 天观看记录"));
        historyText = Ui.text(this, "", 18, Ui.TEXT, false);
        c5.addView(historyText);
        TextView svc = Ui.text(this, "监控服务状态：检查中…", 15, Ui.SUB, false);
        serviceState = svc;
        c5.addView(svc);
        bankState = Ui.text(this, "", 15, Ui.SUB, false);
        c5.addView(bankState);
        col.addView(c5);

        dashView = col;
        setView(dashView);
    }

    private String gradeText(int g) {
        if (g == 4) return "固定：四年级";
        if (g == 5) return "固定：五年级";
        if (g == 6) return "固定：六年级";
        return "孩子自由选择";
    }

    private void requestOverlay() {
        try {
            authUntil = android.os.SystemClock.elapsedRealtime() + 120000;
            Intent i = new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:" + getPackageName()));
            startActivity(i);
        } catch (Exception e) {
            authUntil = 0;
            Ui.toast(this, "这台电视没有悬浮窗设置页，请用电脑执行：adb shell appops set com.tvguard SYSTEM_ALERT_WINDOW allow");
        }
    }

    private void refreshStats() {
        if (dashView == null) return;
        long used = Prefs.usedMs();
        long limit = Prefs.limitMinForToday() * 60000L;
        long allowed = Prefs.allowedMs();
        statUsed.setText(Ui.minutes(used));
        statLimit.setText(Prefs.limitMinForToday() + " 分钟");
        statBonus.setText(Ui.minutes(allowed - limit));
        statRemain.setText(Prefs.monitoring() ? Ui.minutes(Math.max(0, allowed - used)) : "已关闭监控");
        overlayState.setText(Settings.canDrawOverlays(this) ? "已授权" : "未授权");
        overlayState.setTextColor(Settings.canDrawOverlays(this) ? Ui.OK : Ui.ERR);
        monitorBtn.setText(Prefs.monitoring() ? "开启中（点击关闭）" : "已关闭（点击开启）");
        historyText.setText(Ui.historyLine());
        boolean running = MonitorService.lockVisible || isServiceRunning();
        serviceState.setText(running ? "监控服务状态：运行中" : "监控服务状态：正在启动…");
        if (QBank.size() > 0) {
            bankState.setText("题库：已加载 " + QBank.size() + " 题（四年级每科每级 1000 题）");
            bankState.setTextColor(Ui.OK);
        } else {
            bankState.setText("题库：加载失败" + (QBank.errorText.isEmpty() ? "" : "（" + QBank.errorText + "）"));
            bankState.setTextColor(Ui.ERR);
        }
    }

    private boolean isServiceRunning() {
        return MonitorService.settingsVisible; // 能打开本界面说明应用进程在运行，服务随应用启动
    }
}
