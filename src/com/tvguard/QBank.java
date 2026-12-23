package com.tvguard;

import android.content.Context;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** 题库：从 assets/questions.json 加载。 */
public final class QBank {
    public static final class Question {
        public final String id;
        public final int grade;
        public final String subject;
        public final int level;
        public final String q;
        public final String[] options;
        public final int answer;
        public final String exp;

        Question(String id, int grade, String subject, int level, JSONObject o, JSONArray opts) {
            this.id = id;
            this.grade = grade;
            this.subject = subject;
            this.level = level;
            this.q = o.optString("q", "");
            this.options = new String[opts.length()];
            for (int i = 0; i < opts.length(); i++) this.options[i] = opts.optString(i, "");
            this.answer = o.optInt("answer", 0);
            this.exp = o.optString("exp", "");
        }
    }

    private static final List<Question> all = new ArrayList<>();
    private static final Random rnd = new Random();

    private QBank() {}

    public static void load(Context c) {
        if (loaded) return;
        error = 0;
        errorText = "";
        try {
            InputStream is = c.getAssets().open("questions.json");
            ByteArrayOutputStream bos = new ByteArrayOutputStream();
            byte[] tmp = new byte[65536];
            int n;
            while ((n = is.read(tmp)) > 0) bos.write(tmp, 0, n);
            is.close();
            byte[] buf = bos.toByteArray();
            JSONObject root = new JSONObject(new String(buf, StandardCharsets.UTF_8));
            JSONObject bank = root.getJSONObject("bank");
            for (String subject : Prefs.SUBJECTS) {
                JSONObject byGrade = bank.optJSONObject(subject);
                if (byGrade == null) continue;
                for (int grade = 4; grade <= 6; grade++) {
                    JSONObject byLevel = byGrade.optJSONObject(String.valueOf(grade));
                    if (byLevel == null) continue;
                    for (int level = 1; level <= 3; level++) {
                        JSONArray arr = byLevel.optJSONArray(String.valueOf(level));
                        if (arr == null) continue;
                        for (int i = 0; i < arr.length(); i++) {
                            JSONObject o = arr.getJSONObject(i);
                            JSONArray opts = o.getJSONArray("options");
                            if (opts.length() < 2) continue;
                            int ans = o.optInt("answer", 0);
                            if (ans < 0 || ans >= opts.length()) continue;
                            all.add(new Question(subject + grade + "-" + level + "-" + i, grade, subject, level, o, opts));
                        }
                    }
                }
            }
            loaded = true;
        } catch (Exception e) {
            error = 1;
            errorText = String.valueOf(e);
        }
        android.util.Log.i("TVGuard", "题库加载：" + all.size() + " 题，error=" + errorText);
    }

    public static int error = 0; // 0 正常
    public static String errorText = "";
    public static volatile boolean loaded = false;

    public static int size() { return all.size(); }

    /** 随机抽一题，优先选择今天没答过的。 */
    public static Question pick(int grade, String subject, int level, Set<String> exclude) {
        List<Question> pool = new ArrayList<>();
        List<Question> fallback = new ArrayList<>();
        for (Question q : all) {
            if (q.grade != grade || !q.subject.equals(subject) || q.level != level) continue;
            fallback.add(q);
            if (!exclude.contains(q.id)) pool.add(q);
        }
        if (pool.isEmpty()) pool = fallback;
        if (pool.isEmpty()) return null;
        return pool.get(rnd.nextInt(pool.size()));
    }

    public static int count(int grade, String subject, int level) {
        int n = 0;
        for (Question q : all)
            if (q.grade == grade && q.subject.equals(subject) && q.level == level) n++;
        return n;
    }

    public static List<Question> all() { return Collections.unmodifiableList(all); }
}
