package com.saptain.quantfut

import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import android.content.Intent
import android.net.Uri
import android.app.NotificationChannel
import android.app.NotificationManager
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import com.google.android.gms.ads.identifier.AdvertisingIdClient
import com.adgem.android.AdGem
import com.adgem.android.AdGemError
import com.adgem.android.AdGemEvent
import com.adgem.android.AdGemEventListener
import com.adgem.android.FailReason
import com.adgem.android.PlayerMetadata

class MainActivity: FlutterActivity() {
    private var offerInFlight = false
    companion object {
        // El SDK retiene el listener hasta close(): nunca la Activity, solo este objeto.
        private var adGemAppId: String? = null
        private var pendingOffer: ((String?) -> Unit)? = null
        private val adGemListener = AdGemEventListener { event ->
            val reply = pendingOffer ?: return@AdGemEventListener
            when (event) {
                is AdGemEvent.OfferwallOpened -> reply(null)
                is AdGemEvent.OfferwallFailed -> reply(
                    if (event.reason == FailReason.REFUSED || event.error.kind == AdGemError.Kind.OFFERWALL_UNAVAILABLE)
                        "adgem_unavailable" else "adgem_request")
                else -> {}
            }
        }
    }
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            // Los canales de `Tipo.canal` (firebase_notificaciones.py). Los de resultados y monedas no suenan.
            val normal = NotificationManager.IMPORTANCE_DEFAULT
            getSystemService(NotificationManager::class.java).createNotificationChannels(listOf(
                Triple("quantfut_predictions", R.string.canal_general, normal),
                Triple("qf_pick_gratis", R.string.canal_pick_gratis, normal),
                Triple("qf_escalera_parley", R.string.canal_escalera_parley, normal),
                Triple("qf_vip", R.string.canal_vip, normal),
                Triple("qf_partidos", R.string.canal_partidos, NotificationManager.IMPORTANCE_HIGH),
                Triple("qf_resultados", R.string.canal_resultados, NotificationManager.IMPORTANCE_LOW),
                Triple("qf_monedas", R.string.canal_monedas, NotificationManager.IMPORTANCE_LOW),
                Triple("qf_cuenta", R.string.canal_cuenta, normal),
            ).map { (id, nombre, importancia) -> NotificationChannel(id, getString(nombre), importancia) })
        }
    }
    // AdGem (SDK 7): el App ID llega del servidor (panel /control/recompensas), asi que se
    // configura al abrir el muro y solo una vez por App ID. El user_id (uid del monedero) es el
    // player_id que vuelve en el postback S2S; el SDK nunca acredita monedas.
    private fun openAdGem(appId: String, userId: String, result: MethodChannel.Result) {
        if (appId.isEmpty() || userId.isEmpty()) { result.error("adgem_config", null, null); return }
        if (offerInFlight) { result.error("adgem_busy", null, null); return }
        offerInFlight = true
        var answered = false
        val handler = Handler(Looper.getMainLooper())
        lateinit var timeout: Runnable
        lateinit var reply: (String?) -> Unit
        // Solo cruzan el canal codigos, nunca mensajes ni cuerpos del proveedor.
        reply = { error ->
            handler.post {
                if (!answered) {
                    answered = true
                    offerInFlight = false
                    if (pendingOffer === reply) pendingOffer = null
                    handler.removeCallbacks(timeout)
                    if (error == null) result.success(true) else result.error(error, null, null)
                }
            }
        }
        timeout = Runnable { reply("adgem_timeout") }
        pendingOffer = reply
        handler.postDelayed(timeout, 45000)
        try {
            if (adGemAppId != appId) {
                if (adGemAppId != null) AdGem.close()
                AdGem.configure(applicationContext, appId, adGemListener)
                adGemAppId = appId
            }
            AdGem.showOfferwall(this, PlayerMetadata.Builder(userId).build())
        } catch (e: Exception) { reply("adgem_config") }
    }

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "quantfut/offers").setMethodCallHandler { call, result ->
            if (call.method == "adgem") {
                openAdGem(call.argument("app_id") ?: "", call.argument("user_id") ?: "", result)
            } else if (call.method != "open") { result.notImplemented() } else {
                val uri = Uri.parse(call.argument<String>("url") ?: "")
                if (uri.scheme != "https" || uri.host !in setOf("wall.revenueuniverse.com", "web.bitlabs.ai")) {
                    result.error("invalid_url", "Proveedor no autorizado", null)
                } else {
                    try { startActivity(Intent(Intent.ACTION_VIEW, uri)); result.success(true) }
                    catch (e: Exception) { result.error("no_browser", "No se pudo abrir el navegador", null) }
                }
            }
        }
        // ID de publicidad para Meta (madid). Nunca en el hilo principal. Si la persona limito o
        // borro el ID en los ajustes del telefono, no se devuelve (politica de Google Play).
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "quantfut/device").setMethodCallHandler { call, result ->
            if (call.method == "timezone") {
                result.success(java.util.TimeZone.getDefault().id); return@setMethodCallHandler
            }
            if (call.method != "advertising") { result.notImplemented(); return@setMethodCallHandler }
            Thread {
                val info = try { AdvertisingIdClient.getAdvertisingIdInfo(applicationContext) } catch (e: Exception) { null }
                val limited = info?.isLimitAdTrackingEnabled ?: true
                val id = info?.id?.takeIf { !limited && it != "00000000-0000-0000-0000-000000000000" }
                runOnUiThread {
                    result.success(mapOf("id" to id, "limited" to limited,
                        "model" to Build.MODEL, "os" to Build.VERSION.RELEASE))
                }
            }.start()
        }
    }
}
