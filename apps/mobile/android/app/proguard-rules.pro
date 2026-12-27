# AdGem SDK 7.0.0 trae sus reglas de consumo dentro del AAR: no hace falta ninguna aqui.
# ID de publicidad (Meta madid y AdGem).
-keep class com.google.android.gms.ads.identifier.** { *; }

# Room instancia sus bases por reflexion (WorkManager, via google_mobile_ads): R8 conservaba la clase
# pero eliminaba el constructor vacio y la app de release moria al arrancar (androidx.startup).
-keep class * extends androidx.room.RoomDatabase { <init>(); }
