package com.tvguard;

import android.content.Context;
import android.content.SharedPreferences;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Calendar;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import java.util.StringTokenizer;

/**
 * 全局配置与每日统计数据。所有时间单位均为毫秒。
 */
public final class Prefs {
    private static SharedPreferences sp;
    private static final long NONE = Long.MIN_VALUE;
    private static long usedCache = NONE;
    private static boolean dirty = false;

    public static final String[] SUBJECTS = {"math", "chinese", "english", "science"};
    public static final String[] SUBJECT_NAMES = {"数学", "语文", "英语", "科学"};
    public static final String[] LEVEL_NAMES = {"", "初级", "中级", "高级"};

    private Prefs() {}

    public static synchronized void init(Context c) {
        if (sp == null) sp = c.getApplicationContext().getSharedPreferences("tvguard", Context.MODE_PRIVATE);
    }

    private static synchronized SharedPreferences p() { return sp; }

    public static String today() {
        Calendar c = Calendar.getInstance();
        return String.format(Locale.US, "%04d%02d%02d",
                c.get(Calendar.YEAR), c.get(Calendar.MONTH) + 1, c.get(Calendar.DAY_OF_MONTH));
    }

    public static boolean isWeekend() {
        int d = Calendar.getInstance().get(Calendar.DAY_OF_WEEK);
        return d == Calendar.SATURDAY || d == Calendar.SUNDAY;
    }

    /** 跨天时归档昨天记录并清零。 */
    public static synchronized void rollover() {
        String prev = p().getString("day", "");
        String t = today();
        if (prev.equals(t)) return;
        if (!prev.isEmpty()) addHistory(prev, (usedRaw() + 30000) / 60000);
        SharedPreferences.Editor e = p().edit();
        e.putString("day", t).putLong("used", 0).putLong("earned", 0).putLong("bonus", 0)
                .putStringSet("asked", new HashSet<String>()).putString("disabled_day", "").putBoolean("warned", false)
                .putInt("answered", 0).putInt("correct", 0);
        e.commit();
        usedCache = 0;
        dirty = false;
    }

    private static void addHistory(String day, long minutes) {
        String h = p().getString("history", "");
        StringTokenizer st = new StringTokenizer(h, ",");
        StringBuilder sb = new StringBuilder();
        int n = 0;
        while (st.hasMoreTokens()) {
            String tok = st.nextToken();
            if (tok.isEmpty() || tok.startsWith(day + ":")) continue;
            sb.append(tok).append(',');
            n++;
        }
        sb.append(day).append(':').append(Math.max(0, minutes));
        // 只保留最近 14 条
        String[] parts = sb.toString().split(",");
        if (parts.length > 14) {
            StringBuilder cut = new StringBuilder();
            for (int i = parts.length - 14; i < parts.length; i++) cut.append(parts[i]).append(',');
            sb = cut;
        }
        p().edit().putString("history", sb.toString()).apply();
    }

    /** 历史记录，格式 "yyyyMMdd:分钟" 的列表，按日期升序。 */
    public static synchronized String[] history() {
        String h = p().getString("history", "");
        if (h.isEmpty()) return new String[0];
        return h.split(",");
    }

    // ---------- 今日已用 ----------

    /** 计时断点等标记（用于应用被系统结束后补算时长）。 */
    public static synchronized long mark(String key) { return p().getLong(key, 0); }
    public static synchronized void setMark(String key, long v) { p().edit().putLong(key, v).apply(); }

    private static long usedRaw() {
        if (usedCache == NONE) usedCache = p().getLong("used", 0);
        return usedCache;
    }

    public static synchronized long usedMs() { rollover(); return usedRaw(); }

    public static synchronized void addUsed(long ms) {
        rollover();
        usedCache = usedRaw() + Math.max(0, ms);
        dirty = true;
    }

    /** 把内存中的已用时长写回磁盘。 */
    public static synchronized void flush() {
        if (dirty) {
            p().edit().putLong("used", usedRaw()).commit();
            dirty = false;
        }
    }

    public static synchronized void resetToday() {
        rollover();
        usedCache = 0;
        p().edit().putLong("used", 0).putLong("earned", 0).putLong("bonus", 0)
                .putStringSet("asked", new HashSet<String>()).putBoolean("warned", false).commit();
    }

    // ---------- 答题奖励 ----------

    public static synchronized long earnedMs() { rollover(); return p().getLong("earned", 0); }

    /** 答题奖励，受每日上限约束。返回实际增加的毫秒数。 */
    public static synchronized long addEarned(long ms) {
        rollover();
        long cap = quizCapMin() * 60000L;
        long cur = p().getLong("earned", 0);
        long add = Math.max(0, Math.min(ms, cap - cur));
        p().edit().putLong("earned", cur + add).commit();
        return add;
    }

    /** 家长手动奖励，不受每日上限约束。 */
    public static synchronized void addBonus(long ms) {
        rollover();
        p().edit().putLong("bonus", p().getLong("bonus", 0) + ms).commit();
    }

    /** 家长奖励余额（毫秒）。 */
    public static synchronized long bonusMs() { rollover(); return p().getLong("bonus", 0); }

    /** 还可以获得的答题奖励（毫秒）。 */
    public static synchronized long earnableMs() {
        rollover();
        long left = quizCapMin() * 60000L - p().getLong("earned", 0);
        return Math.max(0, left);
    }

    public static synchronized int answeredToday() { rollover(); return p().getInt("answered", 0); }
    public static synchronized int correctToday() { rollover(); return p().getInt("correct", 0); }

    public static synchronized void incAnswered(boolean correct) {
        rollover();
        SharedPreferences.Editor e = p().edit().putInt("answered", p().getInt("answered", 0) + 1);
        if (correct) e.putInt("correct", p().getInt("correct", 0) + 1);
        e.commit();
    }

    // ---------- 限制 ----------

    public static int weekdayLimitMin() { return p().getInt("weekday_limit", 60); }
    public static void setWeekdayLimitMin(int v) { p().edit().putInt("weekday_limit", v).commit(); }
    public static int weekendLimitMin() { return p().getInt("weekend_limit", 90); }
    public static void setWeekendLimitMin(int v) { p().edit().putInt("weekend_limit", v).commit(); }

    public static int limitMinForToday() { return isWeekend() ? weekendLimitMin() : weekdayLimitMin(); }

    /** 每日答题奖励上限（分钟），0 表示不允许答题赚时长。 */
    public static int quizCapMin() { return p().getInt("quiz_cap", 60); }
    public static void setQuizCapMin(int v) { p().edit().putInt("quiz_cap", Math.max(0, v)).commit(); }

    /** 答对某难度题目的奖励秒数：初级 30 秒、中级 60 秒、高级 120 秒。 */
    public static final int[] DEFAULT_REWARD_SEC = {0, 30, 60, 120};

    /** 答题奖励（秒）。旧版本按「分钟」保存过设置，首次读取时自动换算成秒。 */
    public static synchronized int rewardSecFor(int level) {
        String secKey = "reward_sec_" + level;
        if (p().contains(secKey)) return Math.max(0, p().getInt(secKey, DEFAULT_REWARD_SEC[level]));
        String oldKey = "reward_" + level;
        int sec = p().contains(oldKey) ? Math.max(0, p().getInt(oldKey, 0)) * 60 : DEFAULT_REWARD_SEC[level];
        p().edit().putInt(secKey, sec).apply();
        return sec;
    }

    public static void setRewardSecFor(int level, int sec) { p().edit().putInt("reward_sec_" + level, Math.max(0, sec)).commit(); }

    /** 固定年级：-1 自由选择，4/5/6 固定。 */
    public static int gradeLock() { return p().getInt("grade_lock", -1); }
    public static void setGradeLock(int g) { p().edit().putInt("grade_lock", g).commit(); }

    public static boolean monitoring() { return p().getBoolean("monitoring", true); }
    public static void setMonitoring(boolean v) { p().edit().putBoolean("monitoring", v).commit(); }

    public static boolean isDisabledToday() { return today().equals(p().getString("disabled_day", "")); }
    public static void setDisabledToday(boolean v) { p().edit().putString("disabled_day", v ? today() : "").commit(); }

    public static boolean isPaused() { return System.currentTimeMillis() < p().getLong("pause_until", 0); }
    public static void pauseForMinutes(int min) { p().edit().putLong("pause_until", System.currentTimeMillis() + min * 60000L).commit(); }

    /** 今日总可用时长（限制 + 答题奖励（封顶）+ 家长奖励）。 */
    public static synchronized long allowedMs() {
        rollover();
        long limit = limitMinForToday() * 60000L;
        long earned = Math.min(p().getLong("earned", 0), quizCapMin() * 60000L);
        return limit + earned + p().getLong("bonus", 0);
    }

    public static synchronized boolean isExhausted() { return usedMs() >= allowedMs(); }

    public static boolean warnedToday() { return p().getBoolean("warned", false); }
    public static void setWarnedToday(boolean v) { p().edit().putBoolean("warned", v).commit(); }

    // ---------- 今日已答题目 ----------

    public static synchronized Set<String> askedToday() {
        rollover();
        // 不能直接 getStringSet：若该键曾被按其他类型写入会抛 ClassCastException 导致应用崩溃
        Object v = p().getAll().get("asked");
        Set<String> out = new HashSet<>();
        if (v instanceof Set) {
            for (Object o : (Set<?>) v) if (o != null) out.add(String.valueOf(o));
        } else if (v instanceof String) {
            // 旧版本以字符串保存，自动迁移
            for (String s : ((String) v).split(",")) if (!s.isEmpty()) out.add(s);
            p().edit().putStringSet("asked", out).commit();
        }
        return out;
    }

    public static synchronized void markAsked(String id) {
        rollover();
        Set<String> s = askedToday();
        s.add(id);
        p().edit().putStringSet("asked", s).commit();
    }

    // ---------- 隐私政策同意状态 ----------

    /** 是否已同意当前版本（1）的隐私政策。未同意前不启动任何计时服务。 */
    public static boolean privacyAccepted() { return p().getInt("privacy_ver", 0) >= 1; }
    public static void acceptPrivacy() { p().edit().putInt("privacy_ver", 1).commit(); }

    // ---------- 家长密码 ----------

    public static boolean pinSet() { return !p().getString("pin_hash", "").isEmpty(); }

    public static boolean checkPin(String pin) {
        String h = p().getString("pin_hash", "");
        return !h.isEmpty() && h.equals(hash(pin));
    }

    public static void setPin(String pin) { p().edit().putString("pin_hash", hash(pin)).commit(); }

    private static String hash(String s) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] d = md.digest(("tvguard:" + s).getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder();
            for (byte b : d) sb.append(String.format(Locale.US, "%02x", b));
            return sb.toString();
        } catch (Exception e) {
            return String.valueOf(s.hashCode());
        }
    }
}
