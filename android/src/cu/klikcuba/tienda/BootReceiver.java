package cu.klikcuba.tienda;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.os.Build;

/** Al encender el teléfono vuelve a arrancar el servicio de avisos,
 *  así las notificaciones de la tienda siguen llegando sin abrir la app. */
public class BootReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        if (intent == null || !Intent.ACTION_BOOT_COMPLETED.equals(intent.getAction())) return;
        try {
            Intent si = new Intent(context, NotifService.class);
            if (Build.VERSION.SDK_INT >= 26) context.startForegroundService(si);
            else context.startService(si);
        } catch (Exception e) { /* nunca romper el arranque */ }
    }
}
