package com.tvguard;

import android.app.Activity;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.os.Handler;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.Random;

/** 时间用完后全屏弹出的答题页。 */
public class LockActivity extends Activity {
    private int grade = 4;
    private String subject = "math";
    private int level = 1;

    private final Button[] gradeBtns = new Button[3];
    private final Button[] subjectBtns = new Button[4];
    private final Button[] levelBtns = new Button[3];
    private final Button[] optBtns = new Button[4];
    private String[] letters = {"A", "B", "C", "D", "E", "F"};

    private Button startBtn, againBtn, backBtn, watchBtn;
    private TextView rewardInfo;
    private TextView subtitle, qTitle, qText, feedback, notice;
    private LinearLayout root;
    private View homePanel, quizPanel, pinView, parentPanel;
    private int panel = 0; // 0 选择  1 答题  2 家长密码  3 家长菜单
    private QBank.Question q;
    private boolean answered;
    private boolean cooling;
    private int coolLeft;
    private boolean finishing;
    private Ui.PinPad pinPad;
    private final Handler h = new Handler();
    private final Random rnd = new Random();

    private final Runnable coolTick = new Runnable() {
        @Override
        public void run() {
            if (!cooling) return;
            coolLeft--;
            if (coolLeft <= 0) {
                cooling = false;
                againBtn.setEnabled(true);
                againBtn.setText("换一题再试");
                againBtn.requestFocus();
            } else {
                againBtn.setText("答错需等待 " + coolLeft + " 秒后换题");
                h.postDelayed(this, 1000);
            }
        }
    };

    private int dp(float v) { return Ui.dp(this, v); }

    private LinearLayout.LayoutParams weight(float w, int marginDp) { return Ui.weight(this, w, marginDp); }

    /** 纵向容器中占满一行。 */
    private LinearLayout.LayoutParams full(int marginDp) { return Ui.full(this, marginDp); }

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        if (!Prefs.privacyAccepted()) { finish(); return; }
        Ui.hideSystemBars(this);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        root = Ui.col(this);
        root.setGravity(Gravity.CENTER_HORIZONTAL);
        ScrollView sc = Ui.scroll(this, root);
        setContentView(sc);

        int lock = Prefs.gradeLock();
        if (lock >= 4 && lock <= 6) grade = lock;

        homePanel = buildHome();
        quizPanel = buildQuiz();
        pinView = buildPin();
        parentPanel = buildParent();
        root.addView(homePanel);
        root.addView(quizPanel);
        root.addView(pinView);
        root.addView(parentPanel);
        show(0);
    }

    private void show(int which) {
        panel = which;
        homePanel.setVisibility(which == 0 ? View.VISIBLE : View.GONE);
        quizPanel.setVisibility(which == 1 ? View.VISIBLE : View.GONE);
        pinView.setVisibility(which == 2 ? View.VISIBLE : View.GONE);
        parentPanel.setVisibility(which == 3 ? View.VISIBLE : View.GONE);
        if (which == 0) {
            refreshHome();
            startBtn.requestFocus();
        } else if (which == 2) {
            pinPad.clear();
        }
    }

    // ---------- 选择页 ----------

    private View buildHome() {
        LinearLayout col = Ui.col(this);
        col.setPadding(dp(48), dp(18), dp(48), dp(8)); // 整页控制在 1080p 一屏内，不需滚动

        LinearLayout head = Ui.header(this, "今天的观看时间用完啦", null, 28);
        subtitle = Ui.text(this, "", 17, Ui.SUB, false);
        subtitle.setPadding(0, Ui.dp(this, 2), 0, 0);
        ((LinearLayout) head.getChildAt(1)).addView(subtitle);
        col.addView(head);
        col.addView(Ui.space(this, 8));

        LinearLayout card = Ui.card(this);
        card.setPadding(dp(18), dp(8), dp(18), dp(8));
        int lock = Prefs.gradeLock();
        if (lock < 4 || lock > 6) {
            card.addView(Ui.text(this, "① 选择年级", 18, Ui.TEXT, true));
            LinearLayout gr = Ui.row(this);
            for (int i = 0; i < 3; i++) {
                final int g = 4 + i;
                gradeBtns[i] = Ui.toggle(this, g + "年级", 22, v -> {
                    grade = g;
                    syncSelection();
                });
                gr.addView(gradeBtns[i], weight(1, 3));
            }
            card.addView(gr);
            card.addView(Ui.space(this, 4));
        }
        card.addView(Ui.text(this, "② 选择科目", 18, Ui.TEXT, true));
        LinearLayout sr = Ui.row(this);
        for (int i = 0; i < 4; i++) {
            final String s = Prefs.SUBJECTS[i];
            subjectBtns[i] = Ui.toggle(this, Prefs.SUBJECT_NAMES[i], 22, v -> {
                subject = s;
                syncSelection();
            });
            sr.addView(subjectBtns[i], weight(1, 3));
        }
        card.addView(sr);
        card.addView(Ui.space(this, 4));

        card.addView(Ui.text(this, "③ 选择难度", 18, Ui.TEXT, true));
        LinearLayout lr = Ui.row(this);
        for (int i = 0; i < 3; i++) {
            final int lv = i + 1;
            levelBtns[i] = Ui.toggle(this, "", 22, v -> {
                level = lv;
                syncSelection();
            });
            lr.addView(levelBtns[i], weight(1, 3));
        }
        card.addView(lr);
        // 选择页只能选科目和难度；奖励时长、每日观看时长只在家长设置里修改，这里只做只读展示
        rewardInfo = Ui.text(this, "", 15, Ui.SUB, false);
        card.addView(rewardInfo);
        col.addView(card);
        col.addView(Ui.space(this, 8));

        startBtn = Ui.btn(this, "开始答题", 24, v -> startQuiz());
        startBtn.setMinimumHeight(dp(56));
        col.addView(startBtn, full(4));
        col.addView(Ui.space(this, 4));
        // 家长入口单独一行放在最下方，避免与「开始答题」并排时焦点错位
        Button parentBtn = Ui.minor(this, "家长入口", v -> show(2));
        parentBtn.setMinimumHeight(dp(44));
        col.addView(parentBtn, full(4));

        notice = Ui.text(this, "", 16, Ui.TEXT, false);
        col.addView(notice);
        return col;
    }

    private void syncSelection() {
        for (int i = 0; i < 3; i++)
            if (gradeBtns[i] != null) gradeBtns[i].setSelected(grade == 4 + i);
        for (int i = 0; i < 4; i++) subjectBtns[i].setSelected(subject.equals(Prefs.SUBJECTS[i]));
        for (int i = 0; i < 3; i++) levelBtns[i].setSelected(level == i + 1);
        updateStartBtn();
    }

    /** 「开始答题」按钮上的奖励文字随当前选中的难度变化。 */
    private void updateStartBtn() {
        if (startBtn == null) return;
        if (Prefs.earnableMs() <= 0) {
            startBtn.setEnabled(false);
            startBtn.setText("今日答题奖励已达上限");
        } else {
            startBtn.setEnabled(true);
            startBtn.setText("开始答题");
        }
    }

    private void refreshHome() {
        syncSelection();
        for (int i = 0; i < 3; i++)
            levelBtns[i].setText(Ui.LEVEL_NAMES[i + 1]);

        long used = Prefs.usedMs();
        long bonus = Prefs.allowedMs() - Prefs.limitMinForToday() * 60000L;
        StringBuilder sb = new StringBuilder();
        sb.append("今日已用 ").append(Ui.minutes(used))
                .append("　每日时长 ").append(Prefs.limitMinForToday()).append(" 分钟")
                .append("　奖励余额 ").append(Ui.minutes(Math.max(0, bonus)));
        col_add(sb);
        subtitle.setText(sb.toString());
        if (rewardInfo != null)
            rewardInfo.setText("奖励时长和每日观看时长由家长设置：初级 " + Ui.duration(Prefs.rewardSecFor(1)) + " · 中级 " + Ui.duration(Prefs.rewardSecFor(2)) + " · 高级 " + Ui.duration(Prefs.rewardSecFor(3)));
    }

    private void col_add(StringBuilder sb) {
        int n = Prefs.correctToday(), total = Prefs.answeredToday();
        if (total > 0) sb.append("\n今天已答 ").append(total).append(" 题，答对 ").append(n).append(" 题");
    }

    // ---------- 答题页 ----------

    private View buildQuiz() {
        LinearLayout col = Ui.col(this);
        col.setPadding(dp(48), dp(36), dp(48), dp(32));
        LinearLayout qCard = Ui.card(this);
        qTitle = Ui.text(this, "", 19, Ui.ACCENT, true);
        qCard.addView(qTitle);
        qText = Ui.text(this, "", 27, Ui.TEXT, true);
        qCard.addView(qText);
        col.addView(qCard);
        col.addView(Ui.space(this, 10));
        for (int i = 0; i < 4; i++) {
            final int idx = i;
            optBtns[i] = Ui.btn(this, "", 24, v -> answer(idx));
            optBtns[i].setGravity(Gravity.LEFT | Gravity.CENTER_VERTICAL);
            col.addView(optBtns[i], full(5));
        }
        col.addView(Ui.space(this, 8));
        feedback = Ui.text(this, "", 20, Ui.TEXT, false);
        col.addView(feedback);
        LinearLayout bottom = Ui.row(this);
        againBtn = Ui.btn(this, "换一题", 20, v -> {
            if (cooling || finishing) return;
            if (q != null) Prefs.markAsked(q.id);
            startQuiz();
        });
        bottom.addView(againBtn, weight(1, 6));
        backBtn = Ui.btn(this, "返回选择", 20, v -> show(0));
        bottom.addView(backBtn, weight(1, 6));
        // 答对后才显示：带着奖励返回电视
        watchBtn = Ui.btn(this, "继续观看", 20, v -> finish());
        watchBtn.setVisibility(View.GONE);
        bottom.addView(watchBtn, weight(1.2f, 6));
        col.addView(bottom);
        return col;
    }

    private String subjectName() {
        for (int i = 0; i < Prefs.SUBJECTS.length; i++)
            if (Prefs.SUBJECTS[i].equals(subject)) return Prefs.SUBJECT_NAMES[i];
        return "";
    }

    private void startQuiz() {
        try {
            q = QBank.pick(grade, subject, level, Prefs.askedToday());
        } catch (Throwable t) {
            // 任何异常都不能让应用崩溃（进程崩溃会连带计时服务一起退出）
            q = null;
            android.util.Log.e("TVGuard", "抽题异常", t);
        }
        if (q == null) {
            // 题库没加载成功，或没有这类题目：在页面上明确说明，而不是只闪一条提示
            notice.setTextColor(Ui.ERR);
            if (QBank.size() == 0) {
                notice.setText("没有找到题目：题库没有加载成功。" + (QBank.errorText.isEmpty() ? "" : "（" + QBank.errorText + "）"));
            } else {
                notice.setText("没有找到这类题目（" + subjectName() + " " + grade + "年级 " + Ui.LEVEL_NAMES[level] + "），请换一个科目或难度试试。");
            }
            android.util.Log.w("TVGuard", "抽题失败：bank=" + QBank.size() + " " + subject + " g" + grade + " l" + level);
            show(0);
            return;
        }
        answered = false;
        cooling = false;
        finishing = false;
        h.removeCallbacks(coolTick);
        notice.setText("");
        android.util.Log.i("TVGuard", "出题：" + q.id);

        qTitle.setText(subjectName() + " · " + grade + "年级 · " + Ui.LEVEL_NAMES[level] + " · 答对奖励 " + Ui.duration(Prefs.rewardSecFor(level)));
        qText.setText(q.q);
        for (int i = 0; i < optBtns.length; i++) {
            if (i < q.options.length) {
                optBtns[i].setVisibility(View.VISIBLE);
                optBtns[i].setEnabled(true);
                optBtns[i].setText(letters[i] + ". " + q.options[i]);
                Ui.resetButton(optBtns[i], this);
            } else {
                optBtns[i].setVisibility(View.GONE);
            }
        }
        feedback.setText("");
        againBtn.setEnabled(true);
        againBtn.setText("换一题");
        watchBtn.setVisibility(View.GONE);
        show(1);
        optBtns[0].requestFocus();
    }

    private void paint(Button b, int color) {
        b.setBackground(Ui.rounded(color, 10, this));
        b.setTextColor(0xFFFFFFFF);
    }

    private void answer(int idx) {
        if (answered || q == null || idx >= q.options.length) return;
        answered = true;
        Prefs.markAsked(q.id);
        int reward = Prefs.rewardSecFor(level);
        boolean ok = idx == q.answer;
        Prefs.incAnswered(ok);
        paint(optBtns[idx], ok ? Ui.GREEN : Ui.RED);
        if (!ok) paint(optBtns[q.answer], Ui.GREEN);
        for (Button b : optBtns) b.setEnabled(false);

        if (ok) {
            long add = Prefs.addEarned(reward * 1000L);
            int got = (int) Math.round(add / 1000.0);
            feedback.setTextColor(Ui.OK);
            // 答对后停留在本页，由孩子自己决定：下一题 / 返回选择 / 继续观看；不选就一直停在这里
            feedback.setText("回答正确！奖励 " + Ui.duration(got) + (got < reward ? "（今日答题奖励已达上限）" : "") + "。可以继续答题，也可以返回电视。");
            boolean more = Prefs.earnableMs() > 0;
            againBtn.setEnabled(more);
            againBtn.setText(more ? "下一题" : "下一题（今日奖励已达上限）");
            watchBtn.setVisibility(View.VISIBLE);
            againBtn.requestFocus();
            android.util.Log.i("TVGuard", "答对：" + q.id + " 奖励 " + got + " 秒");
        } else {
            feedback.setTextColor(Ui.ERR);
            String exp = q.exp.isEmpty() ? "" : "\n解析：" + q.exp;
            feedback.setText("答错了。正确答案是 " + letters[q.answer] + "。" + exp);
            cooling = true;
            coolLeft = 30;
            againBtn.setEnabled(false);
            h.removeCallbacks(coolTick);
            h.postDelayed(coolTick, 1000);
            backBtn.requestFocus();
        }
    }

    // ---------- 家长入口 ----------

    private View buildPin() {
        LinearLayout col = Ui.col(this);
        col.setPadding(dp(48), dp(48), dp(48), dp(32));
        LinearLayout card = Ui.card(this);
        pinPad = new Ui.PinPad(this) {
            @Override
            public void onEnter(String pin) {
                if (Prefs.checkPin(pin)) {
                    MonitorService.parentPassAt = android.os.SystemClock.elapsedRealtime();
                    show(3);
                } else {
                    Ui.toast(LockActivity.this, "密码错误");
                }
            }
        };
        card.addView(pinPad.build("家长验证", "请输入 4 位家长密码"));
        col.addView(card);
        Button back = Ui.minor(this, "返回", v -> show(0));
        back.setLayoutParams(full(10));
        col.addView(back);
        return col;
    }

    private Button parentAction(LinearLayout col, String text, Runnable r) {
        Button b = Ui.btn(this, text, 22, v -> r.run());
        b.setMinimumHeight(dp(56));
        col.addView(b, full(5));
        return b;
    }

    private View buildParent() {
        LinearLayout col = Ui.col(this);
        col.setPadding(dp(48), dp(48), dp(48), dp(32));
        col.addView(Ui.header(this, "家长菜单", "今日已用 " + Ui.minutes(Prefs.usedMs()), 28));
        col.addView(Ui.space(this, 10));
        parentAction(col, "奖励 10 分钟", () -> {
            Prefs.addBonus(10 * 60000L);
            finish();
        });
        parentAction(col, "奖励 30 分钟", () -> {
            Prefs.addBonus(30 * 60000L);
            finish();
        });
        parentAction(col, "今天不再限制", () -> {
            Prefs.setDisabledToday(true);
            finish();
        });
        parentAction(col, "暂停监控 30 分钟", () -> {
            Prefs.pauseForMinutes(30);
            finish();
        });
        parentAction(col, "打开家长设置", () -> {
            startActivity(new android.content.Intent(this, MainActivity.class));
            finish();
        });
        Button back = Ui.minor(this, "返回", v -> show(0));
        col.addView(back, full(5));
        return col;
    }

    // ---------- 生命周期 ----------

    @Override
    protected void onResume() {
        super.onResume();
        Ui.hideSystemBars(this);
        MonitorService.lockVisible = true;
        MonitorService.lockShownAt = android.os.SystemClock.uptimeMillis();
        android.util.Log.i("TVGuard", "答题页显示 panel=" + panel + " bank=" + QBank.size() + " used=" + Prefs.usedMs() + " allowed=" + Prefs.allowedMs());
        if (panel == 0) refreshHome();
        // 已经不再超时（家长已加时长 / 跨天 / 关闭监控），直接退出；从设置页「立即测试」打开时不退出
        boolean test = getIntent().getBooleanExtra("test", false);
        if (!test && (!Prefs.isExhausted() || !Prefs.monitoring() || Prefs.isDisabledToday() || Prefs.isPaused())) {
            if (!finishing) finish();
        }
    }

    @Override
    protected void onNewIntent(android.content.Intent intent) {
        super.onNewIntent(intent);
        // 本页是 singleTask：已有实例时系统会复用它，此时 getIntent() 仍是旧 Intent。
        // 不替换的话，从设置页「立即测试答题页」带来的 test 标记会丢失，页面会因「并未超时」而立刻退出。
        setIntent(intent);
    }

    @Override
    protected void onStop() {
        MonitorService.lockVisible = false;
        h.removeCallbacks(coolTick);
        cooling = false;
        super.onStop();
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_BACK) {
            if (panel != 0) show(0);
            return true; // 不允许按返回键离开答题页
        }
        return super.onKeyDown(keyCode, event);
    }

    @Override
    public void onBackPressed() {
        // 屏蔽返回键
    }
}
