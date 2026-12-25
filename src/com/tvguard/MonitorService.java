package com.tvguard;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.app.AlarmManager;
import android.graphics.PixelFormat;
import android.provider.Settings;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;

/**
 * 常驻前台服务：按亮屏时间累计"使用时长"，到达限制后把答题页弹到最前。
 */
public class MonitorService extends Service {
    private static final String CH = "monitor";
    private static final int NOTIF_ID = 1001;

    /** 答题页是否正在前台（此时不计时，也不重复弹出）。 */
    public static volatile boolean lockVisible = false;
    /** 答题页最近一次成功显示的时刻（uptimeMillis），用于判断弹出是否成功。 */
    public static volatile long lockShownAt = 0;
    /** 家长设置页是否在前台（家长操作时不计时）。 */
    public static volatile boolean settingsVisible = false;
    /** 答题页家长密码验证通过的时刻（elapsedRealtime）；设置页只认这个进程内标记，不认 Intent 参数。 */
    public static volatile long parentPassAt = 0;

    private final Handler h = new Handler(Looper.getMainLooper());
    private long lastTick;
    private long lastLaunch;
    private long firstLaunch;
    private int launchCount;
    private long lastOverlayWarn;
    private long lastNotifUpdate;
    private long lastSave;
    private boolean screenOn = true;
    private boolean receiverRegistered = false;

    /**
     * 电视在应用退到后台后会立刻被系统冻结（每秒计时循环停摆），靠后台实时计时不可靠。
     * 因此改为：记录「最后一次计时」的时刻（开机时长），进程每次被唤醒时把中间亮屏的时间补算回来。
     * 电视待机时处于深度休眠，开机时长不走，自然不会被算进去。
     */
    private static final String K_TICK = "tick_up";
    private static final String K_OFF = "screen_off_up";
    private static final String K_ON = "screen_on_up";
    /** 补算的最长时间，防止异常数据。 */
    private static final long MAX_CATCHUP = 12 * 3600 * 1000L;
    /** 正在运行的服务实例（进程还活着且服务未销毁时非空）。 */
    private static volatile MonitorService instance;
    private WindowManager windowManager;
    private View guardView;
    /**
     * 定时自启：应用被冻结后，最长隔这段时间就会被唤醒一次，把时长补算上，并检查是否该弹出答题页。
     * 每次闹钟触发时由 BootReceiver 再排下一次，形成循环。
     */
    static final long REVIVE_MS = 60 * 1000L;
    private static final String ACTION_TICK = "com.tvguard.TICK";

    private final Runnable loop = new Runnable() {
        @Override
        public void run() {
            try {
                tick();
            } catch (Throwable t) {
                // 任何异常都不能让计时循环停止
            }
            h.postDelayed(this, 1000);
        }
    };

    private final BroadcastReceiver screenReceiver = new BroadcastReceiver() {
        @Override
        public void onReceive(Context c, Intent i) {
            String a = i.getAction();
            long up = SystemClock.uptimeMillis();
            if (Intent.ACTION_SCREEN_OFF.equals(a)) {
                screenOn = false;
                Prefs.setMark(K_OFF, up);
                Prefs.flush();
                Prefs.setMark(K_TICK, up);
            } else if (Intent.ACTION_SCREEN_ON.equals(a)) {
                screenOn = true;
                Prefs.setMark(K_ON, up);
            }
        }
    };

    /** 把 [from, to) 中亮屏的时间补进今日已用。 */
    private static void catchUp(long from, long to) {
        if (to <= from || !active()) return;
        long off = Prefs.mark(K_OFF);
        long on = Prefs.mark(K_ON);
        long n;
        if (off <= 0) {
            // 从未记录过关屏：按全程亮屏算
            n = to - from;
        } else {
            // 关屏之前还在亮着的部分 + 之后重新亮屏的部分。
            // 关屏后服务还会空转一会儿才停，所以断点 from 可能已经晚于关屏时刻，此时前半段为 0。
            n = from < off ? Math.min(off, to) - from : 0;
            if (on > off && on < to) n += to - Math.max(on, from);
        }
        if (n > MAX_CATCHUP) n = MAX_CATCHUP;
        if (n > 0) {
            Prefs.addUsed(n);
            android.util.Log.i("TVGuard", "补算时长 " + n / 1000 + " 秒");
        }
    }

    /**
     * 进程刚被唤醒时立即补算并落盘。
     * 电视只会把冻结的进程解冻极短的时间，不能等计时循环慢慢确认，必须在解冻后的第一个执行点就算完。
     * 可以重复调用，不会重复计算：每次算完都会把计时断点推进到当前时刻。
     */
    static void catchUpNow(Context c) {
        try {
            Prefs.init(c);
            long now = SystemClock.uptimeMillis();
            MonitorService s = instance;
            long from;
            if (s != null) {
                // 进程和服务都还在：以内存中最后一次计时的精确时刻为准
                from = s.lastTick;
                s.lastTick = now;
            } else {
                // 服务被销毁或进程被结束过：以保存下来的断点为准
                from = Prefs.mark(K_TICK);
            }
            if (from > 0 && now - from > 5000) catchUp(from, now);
            Prefs.setMark(K_TICK, now);
            Prefs.flush();
        } catch (Throwable ignored) {
        }
    }

    public static void start(Context c) {
        if (!Prefs.privacyAccepted()) return; // 未同意隐私政策前不运行监控服务
        try {
            Intent i = new Intent(c, MonitorService.class);
            if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i);
            else c.startService(i);
        } catch (Exception ignored) {
        }
    }

    @Override
    public IBinder onBind(Intent intent) { return null; }

    @Override
    public void onCreate() {
        super.onCreate();
        PowerManager pm = (PowerManager) getSystemService(POWER_SERVICE);
        screenOn = pm == null || pm.isInteractive();
        startForeground(NOTIF_ID, buildNotification());
        IntentFilter f = new IntentFilter();
        f.addAction(Intent.ACTION_SCREEN_ON);
        f.addAction(Intent.ACTION_SCREEN_OFF);
        try {
            if (Build.VERSION.SDK_INT >= 33) registerReceiver(screenReceiver, f, Context.RECEIVER_EXPORTED);
            else registerReceiver(screenReceiver, f);
            receiverRegistered = true;
        } catch (Exception ignored) {
        }
        lastTick = SystemClock.uptimeMillis();
        // 进程重新启动：把上次停止计时到现在之间的亮屏时间补上
        long saved = Prefs.mark(K_TICK);
        if (saved > 0 && lastTick - saved > 5000) {
            try {
                catchUp(saved, lastTick);
            } catch (Throwable ignored) {
            }
        }
        Prefs.setMark(K_TICK, lastTick);
        instance = this;
        showGuard();
        scheduleRevive(this);
        h.removeCallbacks(loop);
        h.post(loop);
    }

    /** 在屏幕上放一个透明的小窗口，让系统把本应用当作「正在显示界面」，降低被清理的概率。 */
    private void showGuard() {
        if (guardView != null || !Settings.canDrawOverlays(this)) return;
        try {
            windowManager = (WindowManager) getSystemService(WINDOW_SERVICE);
            if (windowManager == null) return;
            guardView = new View(this);
            int type = Build.VERSION.SDK_INT >= 26
                    ? WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
                    : WindowManager.LayoutParams.TYPE_PHONE;
            WindowManager.LayoutParams lp = new WindowManager.LayoutParams(1, 1, type,
                    WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE,
                    PixelFormat.TRANSPARENT);
            lp.gravity = Gravity.LEFT | Gravity.TOP;
            lp.x = 0;
            lp.y = 0;
            windowManager.addView(guardView, lp);
        } catch (Throwable t) {
            guardView = null;
        }
    }

    /**
     * 排一个「不唤醒设备」的闹钟，到点后由 BootReceiver 拉起监控服务。
     * 电视待机时处于深度休眠，不能把它叫醒；这种闹钟在待机期间不会触发，电视开机后会自动补发。
     */
    static void scheduleRevive(Context c) {
        try {
            AlarmManager am = (AlarmManager) c.getSystemService(ALARM_SERVICE);
            if (am == null) return;
            Intent i = new Intent(c, BootReceiver.class).setAction(ACTION_TICK);
            int flags = PendingIntent.FLAG_UPDATE_CURRENT;
            if (Build.VERSION.SDK_INT >= 23) flags |= PendingIntent.FLAG_IMMUTABLE;
            PendingIntent pi = PendingIntent.getBroadcast(c, 2001, i, flags);
            long at = SystemClock.elapsedRealtime() + REVIVE_MS;
            try {
                // 精确闹钟不受系统对后台应用闹钟的推迟影响；ELAPSED_REALTIME 不会把待机中的电视叫醒
                am.setExact(AlarmManager.ELAPSED_REALTIME, at, pi);
            } catch (Exception e) {
                am.set(AlarmManager.ELAPSED_REALTIME, at, pi);
            }
        } catch (Throwable ignored) {
        }
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        catchUpNow(this);
        return START_STICKY;
    }

    @Override
    public void onDestroy() {
        h.removeCallbacks(loop);
        instance = null;
        Prefs.setMark(K_TICK, SystemClock.uptimeMillis());
        Prefs.flush();
        if (guardView != null) {
            try { windowManager.removeView(guardView); } catch (Exception ignored) {}
            guardView = null;
        }
        if (receiverRegistered) {
            try { unregisterReceiver(screenReceiver); } catch (Exception ignored) {}
            receiverRegistered = false;
        }
        Prefs.flush();
        super.onDestroy();
    }

    private static boolean active() {
        return Prefs.privacyAccepted() && Prefs.monitoring() && !Prefs.isDisabledToday() && !Prefs.isPaused();
    }

    private void tick() {
        long now = SystemClock.uptimeMillis();
        Prefs.rollover();

        long d = now - lastTick;
        if (d > 5000) {
            // 计时循环停摆过（进程被冻结）：立即把中间亮屏的时间补上并落盘
            long from = lastTick;
            lastTick = now;
            try {
                catchUp(from, now);
            } catch (Throwable ignored) {
            }
            Prefs.setMark(K_TICK, now);
            Prefs.flush();
            d = 0;
        } else {
            lastTick = now;
        }
        if (d < 0) d = 0;

        if (active() && screenOn && !lockVisible && !settingsVisible) {
            Prefs.addUsed(d);
        }

        if (active() && screenOn && !lockVisible) {
            if (Prefs.isExhausted()) {
                // 家长正在设置页操作时不弹出（例如刚把时长改成 0）
                if (settingsVisible) return;
                launchLock();
            } else {
                long left = Prefs.allowedMs() - Prefs.usedMs();
                if (left <= 5 * 60000L && !Prefs.warnedToday()) {
                    Prefs.setWarnedToday(true);
                    Ui.toast(this, "还有 5 分钟观看时间，时间到后需要答题才能继续");
                }
            }
        }

        saveLoop(now);
    }

    private void saveLoop(long now) {
        if (now - lastSave > 15000) {
            lastSave = now;
            Prefs.setMark(K_TICK, now);
            Prefs.flush();
        }
        if (now - lastNotifUpdate > 60000) {
            lastNotifUpdate = now;
            updateNotification();
        }
    }

    private void launchLock() {
        long now = SystemClock.uptimeMillis();
        if (now - lastLaunch < 2500) return;
        // 保护：如果答题页连续多次弹出都没有成功显示（例如程序异常），暂停约 2 分钟，避免反复闪烁
        if (lockShownAt >= lastLaunch) launchCount = 0; // 上一次弹出已成功显示，重新计数
        if (launchCount >= 6 && now - firstLaunch < 120000) {
            if (now - lastOverlayWarn > 30000) {
                lastOverlayWarn = now;
                Ui.toast(this, "电视时光卫士：答题页多次无法正常显示，已暂停弹出 2 分钟，请打开应用查看");
            }
            return;
        }
        if (now - firstLaunch > 120000) {
            firstLaunch = now;
            launchCount = 0;
        }
        launchCount++;
        lastLaunch = now;
        android.util.Log.i("TVGuard", "尝试弹出答题页 #" + launchCount + " overlay=" + Settings.canDrawOverlays(this));

        if (!Settings.canDrawOverlays(this)) {
            // Android 10 及以上，后台应用必须有"悬浮窗"权限才能直接弹出界面
            if (now - lastOverlayWarn > 30000) {
                lastOverlayWarn = now;
                Ui.toast(this, "电视时光卫士：请在应用设置中开启「悬浮窗」权限，否则无法弹出答题页");
            }
            return;
        }
        try {
            Intent i = new Intent(this, LockActivity.class);
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
            startActivity(i);
        } catch (Exception ignored) {
        }
    }

    private Notification buildNotification() {
        Intent open = new Intent(this, MainActivity.class);
        int flags = PendingIntent.FLAG_UPDATE_CURRENT;
        if (Build.VERSION.SDK_INT >= 23) flags |= PendingIntent.FLAG_IMMUTABLE;
        PendingIntent pi = PendingIntent.getActivity(this, 0, open, flags);

        Notification.Builder b;
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
            if (nm != null) {
                NotificationChannel ch = new NotificationChannel(CH, "观看时长监控", NotificationManager.IMPORTANCE_LOW);
                ch.setShowBadge(false);
                nm.createNotificationChannel(ch);
            }
            b = new Notification.Builder(this, CH);
        } else {
            b = new Notification.Builder(this).setPriority(Notification.PRIORITY_LOW);
        }
        b.setSmallIcon(R.drawable.ic_stat)
                .setContentTitle("电视时光卫士运行中")
                .setContentText("今日已用 " + Ui.minutes(Prefs.usedMs()) + "，答题页将自动弹出")
                .setContentIntent(pi)
                .setOngoing(true)
                .setAutoCancel(false);
        return b.build();
    }

    private void updateNotification() {
        try {
            NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
            if (nm != null) nm.notify(NOTIF_ID, buildNotification());
        } catch (Exception ignored) {
        }
    }
}
