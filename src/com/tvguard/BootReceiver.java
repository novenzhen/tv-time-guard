package com.tvguard;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/** 开机后、以及定时唤醒时启动监控服务。电视会在应用退到后台后结束它，需要定时拉起。 */
public class BootReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        String a = intent.getAction();
        if (Intent.ACTION_BOOT_COMPLETED.equals(a) || "com.tvguard.TICK".equals(a)) {
            Prefs.init(context);
            if (!Prefs.privacyAccepted()) return; // 未同意隐私政策前不启动、不排定时任务
            // 先排好下一次闹钟再启动服务：即使服务启动失败，循环也不会断
            MonitorService.scheduleRevive(context);
            if ("com.tvguard.TICK".equals(a)) {
                // 被冻结的进程只会被解冻极短的时间，必须在这里（解冻后的第一个执行点）立即把时长补上
                android.util.Log.i("TVGuard", "定时唤醒");
                MonitorService.catchUpNow(context);
            }
            MonitorService.start(context);
        }
    }
}
