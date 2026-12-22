package app.phone.sms;

import android.Manifest;
import android.content.ContentResolver;
import android.content.Context;
import android.content.pm.PackageManager;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.NetworkRequest;
import android.provider.Settings;

final class WirelessAdb extends ConnectivityManager.NetworkCallback {
    private static final String SETTING = "adb_wifi_enabled";

    private final ContentResolver resolver;
    private final ConnectivityManager connectivity;

    private WirelessAdb(Context context) {
        resolver = context.getContentResolver();
        connectivity = context.getSystemService(ConnectivityManager.class);
    }

    static WirelessAdb start(Context context) {
        if (context.checkSelfPermission(Manifest.permission.WRITE_SECURE_SETTINGS)
                != PackageManager.PERMISSION_GRANTED) {
            return null;
        }
        WirelessAdb callback = new WirelessAdb(context);
        NetworkRequest wifi = new NetworkRequest.Builder()
                .addTransportType(NetworkCapabilities.TRANSPORT_WIFI)
                .build();
        callback.connectivity.registerNetworkCallback(wifi, callback);
        return callback;
    }

    static void enable(ContentResolver resolver) {
        if (Settings.Global.getInt(resolver, SETTING, 0) != 1) {
            Settings.Global.putInt(resolver, SETTING, 1);
        }
    }

    void stop() {
        connectivity.unregisterNetworkCallback(this);
    }

    @Override
    public void onAvailable(Network network) {
        enable(resolver);
    }
}
