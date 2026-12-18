import os

FILES = {}

FILES["settings.gradle.kts"] = r'''pluginManagement {
    repositories { google(); mavenCentral(); gradlePluginPortal() }
}
dependencyResolutionManagement {
    repositories { google(); mavenCentral() }
}
rootProject.name = "MeSMS"
include(":app")
'''

FILES["build.gradle.kts"] = r'''plugins {
    id("com.android.application") version "8.5.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
}
'''

FILES["gradle.properties"] = r'''org.gradle.jvmargs=-Xmx2g
android.nonTransitiveRClass=true
'''

FILES["app/build.gradle.kts"] = r'''plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.mesms.app"
    compileSdk = 34
    defaultConfig {
        applicationId = "com.mesms.app"
        minSdk = 24
        targetSdk = 34
        versionCode = 1
        versionName = "1.0"
    }
    buildTypes {
        release { isMinifyEnabled = false }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
'''

FILES["app/src/main/res/drawable/ic_app.xml"] = r'''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="48dp" android:height="48dp" android:viewportWidth="48" android:viewportHeight="48">
    <path android:fillColor="#6A1B9A" android:pathData="M24,2a22,22 0,1 0,0.1 0z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M10,23L39,11L31,37L23,29z"/>
</vector>
'''

FILES["app/src/main/AndroidManifest.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.READ_SMS" />
    <uses-permission android:name="android.permission.SEND_SMS" />
    <uses-permission android:name="android.permission.RECEIVE_SMS" />
    <uses-permission android:name="android.permission.RECEIVE_MMS" />
    <uses-permission android:name="android.permission.RECEIVE_WAP_PUSH" />
    <uses-permission android:name="android.permission.READ_CONTACTS" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <uses-permission android:name="android.permission.VIBRATE" />

    <uses-feature android:name="android.hardware.telephony" android:required="false" />

    <application
        android:label="MeSMS"
        android:icon="@drawable/ic_app"
        android:supportsRtl="true"
        android:theme="@android:style/Theme.DeviceDefault.NoActionBar">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTop"
            android:windowSoftInputMode="adjustResize"
            android:configChanges="orientation|screenSize|keyboardHidden|uiMode">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.intent.action.SEND" />
                <action android:name="android.intent.action.SENDTO" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="sms" />
                <data android:scheme="smsto" />
                <data android:scheme="mms" />
                <data android:scheme="mmsto" />
            </intent-filter>
        </activity>

        <receiver
            android:name=".SmsReceiver"
            android:exported="true"
            android:permission="android.permission.BROADCAST_SMS">
            <intent-filter>
                <action android:name="android.provider.Telephony.SMS_DELIVER" />
            </intent-filter>
        </receiver>

        <receiver
            android:name=".MmsReceiver"
            android:exported="true"
            android:permission="android.permission.BROADCAST_WAP_PUSH">
            <intent-filter>
                <action android:name="android.provider.Telephony.WAP_PUSH_DELIVER" />
                <data android:mimeType="application/vnd.wap.mms-message" />
            </intent-filter>
        </receiver>

        <receiver android:name=".SentReceiver" android:exported="false" />

        <service
            android:name=".RespondService"
            android:exported="true"
            android:permission="android.permission.SEND_RESPOND_VIA_MESSAGE">
            <intent-filter>
                <action android:name="android.intent.action.RESPOND_VIA_MESSAGE" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:scheme="sms" />
                <data android:scheme="smsto" />
                <data android:scheme="mms" />
                <data android:scheme="mmsto" />
            </intent-filter>
        </service>
    </application>
</manifest>
'''

FILES["app/src/main/java/com/mesms/app/Prefs.kt"] = r'''package com.mesms.app

import android.content.Context

object Prefs {
    private fun p(c: Context) = c.getSharedPreferences("mesms", Context.MODE_PRIVATE)

    fun sound(c: Context) = p(c).getBoolean("sound", true)
    fun setSound(c: Context, v: Boolean) = p(c).edit().putBoolean("sound", v).apply()

    fun vibrate(c: Context) = p(c).getBoolean("vibrate", true)
    fun setVibrate(c: Context, v: Boolean) = p(c).edit().putBoolean("vibrate", v).apply()

    // 0 = تلقائي، 1 = فاتح، 2 = داكن
    fun theme(c: Context) = p(c).getInt("theme", 0)
    fun setTheme(c: Context, v: Int) = p(c).edit().putInt("theme", v).apply()

    // 0 = صغير، 1 = متوسط، 2 = كبير
    fun font(c: Context) = p(c).getInt("font", 1)
    fun setFont(c: Context, v: Int) = p(c).edit().putInt("font", v).apply()

    fun blocked(c: Context): List<String> =
        (p(c).getStringSet("blocked", emptySet()) ?: emptySet()).toList().sorted()

    fun block(c: Context, a: String) {
        if (Sms.key(a).isEmpty()) return
        val s = HashSet(p(c).getStringSet("blocked", emptySet()) ?: emptySet())
        s.add(a)
        p(c).edit().putStringSet("blocked", s).apply()
    }

    fun unblock(c: Context, a: String) {
        val k = Sms.key(a)
        val s = HashSet(p(c).getStringSet("blocked", emptySet()) ?: emptySet())
        s.removeAll { Sms.key(it) == k }
        p(c).edit().putStringSet("blocked", s).apply()
    }

    fun isBlocked(c: Context, a: String): Boolean {
        val k = Sms.key(a)
        return k.isNotEmpty() && blocked(c).any { Sms.key(it) == k }
    }
}
'''

FILES["app/src/main/java/com/mesms/app/Sms.kt"] = r'''package com.mesms.app

import android.app.PendingIntent
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.provider.ContactsContract
import android.provider.Telephony
import android.telephony.SmsManager

data class Msg(
    val id: Long,
    val addr: String,
    val body: String,
    val date: Long,
    val sent: Boolean,
    val failed: Boolean = false
)

data class Thr(
    val addr: String,
    val name: String,
    val last: String,
    val date: Long,
    val unread: Int
)

object Sms {
    val localSent = ArrayList<Msg>()
    private val names = HashMap<String, String>()
    private var reqCode = 100

    fun isDefault(c: Context): Boolean = Telephony.Sms.getDefaultSmsPackage(c) == c.packageName

    fun key(a: String): String {
        if (a.any { it.isLetter() }) return a.lowercase()
        return a.filter { it.isDigit() }.takeLast(9)
    }

    private fun where(a: String): Pair<String, Array<String>> =
        if (a.any { it.isLetter() } || key(a).isEmpty()) Pair("address = ?", arrayOf(a))
        else Pair("address LIKE ?", arrayOf("%" + key(a)))

    fun threads(c: Context): List<Thr> {
        val map = LinkedHashMap<String, Thr>()
        try {
            c.contentResolver.query(
                Telephony.Sms.CONTENT_URI,
                arrayOf("address", "body", "date", "type", "read"),
                null, null, "date DESC"
            )?.use { q ->
                while (q.moveToNext()) {
                    val a = q.getString(0) ?: continue
                    val k = key(a)
                    val unread = if (q.getInt(4) == 0 && q.getInt(3) == 1) 1 else 0
                    val ex = map[k]
                    if (ex == null) {
                        map[k] = Thr(a, "", q.getString(1) ?: "", q.getLong(2), unread)
                    } else if (unread > 0) {
                        map[k] = ex.copy(unread = ex.unread + unread)
                    }
                }
            }
        } catch (e: Exception) {
        }
        Prefs.blocked(c).forEach { map.remove(key(it)) }
        var n = 0
        return map.values.map { t ->
            if (n++ < 300) t.copy(name = contactName(c, t.addr) ?: "") else t
        }
    }

    fun messages(c: Context, a: String): List<Msg> {
        val out = ArrayList<Msg>()
        val (sel, args) = where(a)
        try {
            c.contentResolver.query(
                Telephony.Sms.CONTENT_URI,
                arrayOf("_id", "address", "body", "date", "type"),
                sel, args, "date ASC"
            )?.use { q ->
                while (q.moveToNext()) {
                    val t = q.getInt(4)
                    out.add(Msg(q.getLong(0), q.getString(1) ?: "", q.getString(2) ?: "", q.getLong(3), t != 1, t == 5))
                }
            }
        } catch (e: Exception) {
        }
        val k = key(a)
        localSent.filter { key(it.addr) == k }.forEach { out.add(it) }
        out.sortBy { it.date }
        return out
    }

    fun markRead(c: Context, a: String) {
        if (!isDefault(c)) return
        val (sel, args) = where(a)
        val v = ContentValues()
        v.put("read", 1)
        try {
            c.contentResolver.update(Telephony.Sms.CONTENT_URI, v, "read = 0 AND ($sel)", args)
        } catch (e: Exception) {
        }
    }

    fun delete(c: Context, a: String): Boolean {
        if (!isDefault(c)) return false
        val (sel, args) = where(a)
        try {
            c.contentResolver.delete(Telephony.Sms.CONTENT_URI, sel, args)
        } catch (e: Exception) {
            return false
        }
        val k = key(a)
        localSent.removeAll { key(it.addr) == k }
        return true
    }

    fun send(c: Context, addr: String, text: String) {
        val sm: SmsManager =
            if (Build.VERSION.SDK_INT >= 31) c.getSystemService(SmsManager::class.java)
            else @Suppress("DEPRECATION") SmsManager.getDefault()
        val parts = sm.divideMessage(text)
        val now = System.currentTimeMillis()
        var uri: Uri? = null
        if (isDefault(c)) {
            val v = ContentValues()
            v.put(Telephony.Sms.ADDRESS, addr)
            v.put(Telephony.Sms.BODY, text)
            v.put(Telephony.Sms.DATE, now)
            v.put(Telephony.Sms.READ, 1)
            uri = c.contentResolver.insert(Telephony.Sms.Sent.CONTENT_URI, v)
        } else {
            localSent.add(Msg(-1, addr, text, now, true))
        }
        val i = Intent(c, SentReceiver::class.java)
        i.data = uri
        val pi = PendingIntent.getBroadcast(
            c, reqCode++, i, PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        val sentList = ArrayList<PendingIntent>()
        for (p in parts) sentList.add(pi)
        sm.sendMultipartTextMessage(addr, null, parts, sentList, null)
    }

    fun contacts(c: Context): List<Pair<String, String>> {
        val out = LinkedHashMap<String, Pair<String, String>>()
        try {
            c.contentResolver.query(
                ContactsContract.CommonDataKinds.Phone.CONTENT_URI,
                arrayOf(
                    ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME,
                    ContactsContract.CommonDataKinds.Phone.NUMBER
                ),
                null, null,
                ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME + " COLLATE LOCALIZED ASC"
            )?.use { q ->
                while (q.moveToNext()) {
                    val n = q.getString(1) ?: continue
                    val k = key(n)
                    if (k.isNotEmpty() && !out.containsKey(k)) out[k] = Pair(q.getString(0) ?: n, n)
                }
            }
        } catch (e: Exception) {
        }
        return out.values.toList()
    }

    fun contactName(c: Context, a: String): String? {
        if (a.any { it.isLetter() }) return null
        val k = key(a)
        val cached = names[k]
        if (cached != null) return if (cached.isEmpty()) null else cached
        if (c.checkSelfPermission(android.Manifest.permission.READ_CONTACTS) != PackageManager.PERMISSION_GRANTED) return null
        var r = ""
        try {
            val u = Uri.withAppendedPath(ContactsContract.PhoneLookup.CONTENT_FILTER_URI, Uri.encode(a))
            c.contentResolver.query(u, arrayOf(ContactsContract.PhoneLookup.DISPLAY_NAME), null, null, null)
                ?.use { q -> if (q.moveToFirst()) r = q.getString(0) ?: "" }
        } catch (e: Exception) {
        }
        names[k] = r
        return if (r.isEmpty()) null else r
    }
}
'''

FILES["app/src/main/java/com/mesms/app/Receivers.kt"] = r'''package com.mesms.app

import android.app.Activity
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.BroadcastReceiver
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.IBinder
import android.provider.Telephony
import android.widget.Toast

class SmsReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val msgs = Telephony.Sms.Intents.getMessagesFromIntent(intent)
        if (msgs == null || msgs.isEmpty()) return
        val addr = msgs[0].originatingAddress ?: return
        val body = msgs.joinToString("") { it.messageBody ?: "" }
        val blocked = Prefs.isBlocked(context, addr)
        val v = ContentValues()
        v.put(Telephony.Sms.ADDRESS, addr)
        v.put(Telephony.Sms.BODY, body)
        v.put(Telephony.Sms.DATE, System.currentTimeMillis())
        v.put(Telephony.Sms.DATE_SENT, msgs[0].timestampMillis)
        v.put(Telephony.Sms.READ, if (blocked) 1 else 0)
        try {
            context.contentResolver.insert(Telephony.Sms.Inbox.CONTENT_URI, v)
        } catch (e: Exception) {
        }
        if (!blocked) Notifier.show(context, addr, body)
    }
}

class MmsReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        Notifier.show(context, "MMS", "وصلت رسالة وسائط لا يدعم التطبيق عرضها")
    }
}

class SentReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (resultCode == Activity.RESULT_OK) return
        intent.data?.let {
            val v = ContentValues()
            v.put(Telephony.Sms.TYPE, Telephony.Sms.MESSAGE_TYPE_FAILED)
            try {
                context.contentResolver.update(it, v, null, null)
            } catch (e: Exception) {
            }
        }
        Toast.makeText(context, "فشل إرسال الرسالة", Toast.LENGTH_LONG).show()
    }
}

class RespondService : Service() {
    override fun onBind(intent: Intent?): IBinder? = null
}

object Notifier {
    @Suppress("DEPRECATION")
    fun show(c: Context, addr: String, body: String) {
        val nm = c.getSystemService(NotificationManager::class.java) ?: return
        val sound = Prefs.sound(c)
        val vib = Prefs.vibrate(c)
        val ch = "sms_" + (if (sound) "1" else "0") + (if (vib) "1" else "0")
        if (Build.VERSION.SDK_INT >= 26 && nm.getNotificationChannel(ch) == null) {
            val n = NotificationChannel(ch, "الرسائل", NotificationManager.IMPORTANCE_HIGH)
            if (!sound) n.setSound(null, null)
            n.enableVibration(vib)
            nm.createNotificationChannel(n)
        }
        val open = Intent(c, MainActivity::class.java)
        open.putExtra("addr", addr)
        open.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)
        val pi = PendingIntent.getActivity(
            c, addr.hashCode(), open, PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        val b = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(c, ch) else Notification.Builder(c)
        b.setSmallIcon(R.drawable.ic_app)
        b.setContentTitle(Sms.contactName(c, addr) ?: addr)
        b.setContentText(body)
        b.setStyle(Notification.BigTextStyle().bigText(body))
        b.setContentIntent(pi)
        b.setAutoCancel(true)
        if (Build.VERSION.SDK_INT < 26) {
            b.setPriority(Notification.PRIORITY_HIGH)
            var d = 0
            if (sound) d = d or Notification.DEFAULT_SOUND
            if (vib) d = d or Notification.DEFAULT_VIBRATE
            b.setDefaults(d)
        }
        try {
            nm.notify(addr.hashCode(), b.build())
        } catch (e: Exception) {
        }
    }
}
'''

FILES["app/src/main/java/com/mesms/app/MainActivity.kt"] = r'''package com.mesms.app

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.app.role.RoleManager
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.Configuration
import android.database.ContentObserver
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Telephony
import android.text.Editable
import android.text.InputType
import android.text.TextUtils
import android.text.TextWatcher
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class MainActivity : Activity() {
    private val WRAP = ViewGroup.LayoutParams.WRAP_CONTENT
    private val MATCH = ViewGroup.LayoutParams.MATCH_PARENT

    // 0 قائمة، 1 محادثة، 2 جديدة، 3 جهات، 4 إعدادات، 5 محظورون
    private var screen = 0
    private var addr = ""
    private var presetBody = ""
    private var query = ""
    private var threads: List<Thr> = emptyList()
    private var loading = false
    private var contacts: List<Pair<String, String>>? = null
    private var listBox: LinearLayout? = null
    private var chatBox: LinearLayout? = null
    private var chatScroll: ScrollView? = null

    private val obs = object : ContentObserver(Handler(Looper.getMainLooper())) {
        override fun onChange(selfChange: Boolean) {
            if (screen == 0) loadAsync() else if (screen == 1) fillChat()
        }
    }

    // ---------- الألوان والأدوات ----------
    private val dark: Boolean
        get() = when (Prefs.theme(this)) {
            1 -> false
            2 -> true
            else -> (resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES
        }

    private fun bg() = if (dark) 0xFF121212.toInt() else Color.WHITE
    private fun fg() = if (dark) 0xFFEEEEEE.toInt() else 0xFF111111.toInt()
    private fun fg3() = if (dark) 0xFF9A9A9A.toInt() else 0xFF666666.toInt()
    private fun accent() = 0xFF6A1B9A.toInt()
    private fun bubbleIn() = if (dark) 0xFF2A2A2A.toInt() else 0xFFEDEDED.toInt()
    private fun line() = if (dark) 0xFF2A2A2A.toInt() else 0xFFE4E4E4.toInt()

    private fun dp(v: Int) = (v * resources.displayMetrics.density + 0.5f).toInt()
    private fun scale() = floatArrayOf(0.85f, 1f, 1.25f)[Prefs.font(this).coerceIn(0, 2)]
    private fun toast(s: String) = Toast.makeText(this, s, Toast.LENGTH_SHORT).show()
    private fun fmt(ms: Long) = SimpleDateFormat("HH:mm dd/MM", Locale.US).format(Date(ms))
    private fun disp(s: String) =
        if (s.isNotEmpty() && (s[0] == '+' || s[0].isDigit())) "\u200E" + s else s

    private fun round(color: Int, r: Int): GradientDrawable {
        val g = GradientDrawable()
        g.setColor(color)
        g.cornerRadius = dp(r).toFloat()
        return g
    }

    private fun tv(t: String, sp: Float, color: Int, bold: Boolean = false): TextView {
        val v = TextView(this)
        v.text = t
        v.textSize = sp * scale()
        v.setTextColor(color)
        if (bold) v.setTypeface(null, Typeface.BOLD)
        return v
    }

    private fun pill(label: String, bgColor: Int, onClick: () -> Unit): TextView {
        val t = tv(label, 15f, Color.WHITE, true)
        t.gravity = Gravity.CENTER
        t.setPadding(dp(14), dp(8), dp(14), dp(8))
        t.background = round(bgColor, 20)
        t.setOnClickListener { onClick() }
        return t
    }

    private fun field(hint: String, text: String, multi: Boolean = false, phone: Boolean = false): EditText {
        val e = EditText(this)
        e.hint = hint
        e.setText(text)
        e.setTextColor(fg())
        e.setHintTextColor(fg3())
        e.textSize = 16f * scale()
        e.background = round(bubbleIn(), 12)
        e.setPadding(dp(12), dp(10), dp(12), dp(10))
        e.inputType = when {
            phone -> InputType.TYPE_CLASS_PHONE
            multi -> InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE or InputType.TYPE_TEXT_FLAG_CAP_SENTENCES
            else -> InputType.TYPE_CLASS_TEXT
        }
        return e
    }

    private fun lp(top: Int = 0) = LinearLayout.LayoutParams(MATCH, WRAP).apply { topMargin = dp(top) }

    private fun dlg() = AlertDialog.Builder(
        this,
        if (dark) android.R.style.Theme_DeviceDefault_Dialog_Alert
        else android.R.style.Theme_DeviceDefault_Light_Dialog_Alert
    )

    // ---------- دورة الحياة ----------
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = 0xFF4A148C.toInt()
        askPerms()
        handleIntent(intent)
        render()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        handleIntent(intent)
        render()
        if (screen == 0) loadAsync()
    }

    override fun onStart() {
        super.onStart()
        try {
            contentResolver.registerContentObserver(Telephony.Sms.CONTENT_URI, true, obs)
        } catch (e: Exception) {
        }
    }

    override fun onStop() {
        super.onStop()
        try {
            contentResolver.unregisterContentObserver(obs)
        } catch (e: Exception) {
        }
    }

    override fun onResume() {
        super.onResume()
        if (screen == 0) loadAsync() else if (screen == 1) fillChat()
    }

    override fun onConfigurationChanged(newConfig: Configuration) {
        super.onConfigurationChanged(newConfig)
        render()
        if (screen == 0) fillList()
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        when (screen) {
            0 -> super.onBackPressed()
            5 -> { screen = 4; render() }
            else -> { screen = 0; query = ""; render(); loadAsync() }
        }
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        render()
        if (screen == 0) loadAsync()
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        contacts = null
        render()
        if (screen == 0) loadAsync()
    }

    private fun askPerms() {
        val need = mutableListOf(
            Manifest.permission.READ_SMS,
            Manifest.permission.SEND_SMS,
            Manifest.permission.RECEIVE_SMS,
            Manifest.permission.READ_CONTACTS
        )
        if (Build.VERSION.SDK_INT >= 33) need.add(Manifest.permission.POST_NOTIFICATIONS)
        val missing = need.filter { checkSelfPermission(it) != PackageManager.PERMISSION_GRANTED }
        if (missing.isNotEmpty()) requestPermissions(missing.toTypedArray(), 1)
    }

    private fun handleIntent(i: Intent?) {
        if (i == null) return
        val a = i.getStringExtra("addr")
        if (a != null) {
            i.removeExtra("addr")
            open(a)
            return
        }
        if (i.action == Intent.ACTION_SENDTO || i.action == Intent.ACTION_SEND) {
            val d = i.data
            if (d != null && (d.scheme == "sms" || d.scheme == "smsto" || d.scheme == "mms" || d.scheme == "mmsto")) {
                addr = Uri.decode(d.schemeSpecificPart ?: "").substringBefore('?')
                presetBody = i.getStringExtra("sms_body") ?: ""
                screen = 2
            }
        }
    }

    private fun open(a: String) {
        addr = a
        screen = 1
        Sms.markRead(this, a)
    }

    private fun requestDefault() {
        try {
            if (Build.VERSION.SDK_INT >= 29) {
                val rm = getSystemService(RoleManager::class.java)
                if (rm != null && rm.isRoleAvailable(RoleManager.ROLE_SMS)) {
                    startActivityForResult(rm.createRequestRoleIntent(RoleManager.ROLE_SMS), 2)
                    return
                }
            }
            val i = Intent(Telephony.Sms.Intents.ACTION_CHANGE_DEFAULT)
            i.putExtra(Telephony.Sms.Intents.EXTRA_PACKAGE_NAME, packageName)
            startActivityForResult(i, 2)
        } catch (e: Exception) {
            toast("تعذر فتح إعدادات التطبيق الافتراضي")
        }
    }

    private fun doSend(to: String, text: String): Boolean {
        if (checkSelfPermission(Manifest.permission.SEND_SMS) != PackageManager.PERMISSION_GRANTED) {
            askPerms()
            toast("اسمح للتطبيق بإرسال الرسائل")
            return false
        }
        return try {
            Sms.send(this, to, text)
            true
        } catch (e: Exception) {
            toast("تعذر الإرسال")
            false
        }
    }

    private fun loadAsync() {
        loading = true
        fillList()
        Thread {
            val t = Sms.threads(this)
            runOnUiThread {
                threads = t
                loading = false
                if (screen == 0) fillList()
            }
        }.start()
    }

    // ---------- بناء الشاشات ----------
    private fun render() {
        listBox = null
        chatBox = null
        chatScroll = null
        val col = LinearLayout(this)
        col.orientation = LinearLayout.VERTICAL
        col.setBackgroundColor(bg())
        col.layoutDirection = View.LAYOUT_DIRECTION_RTL
        when (screen) {
            0 -> buildList(col)
            1 -> buildChat(col)
            2 -> buildNew(col)
            3 -> buildContacts(col)
            4 -> buildSettings(col)
            else -> buildBlocked(col)
        }
        setContentView(col, ViewGroup.LayoutParams(MATCH, MATCH))
    }

    private fun bar(col: LinearLayout, title: String, back: Boolean, vararg acts: Pair<String, () -> Unit>) {
        val h = LinearLayout(this)
        h.gravity = Gravity.CENTER_VERTICAL
        h.setBackgroundColor(accent())
        h.setPadding(dp(12), dp(10), dp(12), dp(10))
        if (back) {
            h.addView(pill("→", 0x33FFFFFF) { onBackPressed() },
                LinearLayout.LayoutParams(WRAP, WRAP).apply { marginEnd = dp(10) })
        }
        val t = tv(title, 20f, Color.WHITE, true)
        t.maxLines = 1
        t.ellipsize = TextUtils.TruncateAt.END
        h.addView(t, LinearLayout.LayoutParams(0, WRAP, 1f))
        for (a in acts) {
            h.addView(pill(a.first, 0x33FFFFFF) { a.second() },
                LinearLayout.LayoutParams(WRAP, WRAP).apply { marginStart = dp(8) })
        }
        col.addView(h, LinearLayout.LayoutParams(MATCH, WRAP))
    }

    private fun scrollBody(col: LinearLayout, pad: Int = 16): LinearLayout {
        val sv = ScrollView(this)
        val box = LinearLayout(this)
        box.orientation = LinearLayout.VERTICAL
        box.setPadding(dp(pad), dp(8), dp(pad), dp(24))
        sv.addView(box, ViewGroup.LayoutParams(MATCH, WRAP))
        col.addView(sv, LinearLayout.LayoutParams(MATCH, 0, 1f))
        return box
    }

    private fun refill() {
        if (screen == 3) fillContacts() else fillList()
    }

    private fun searchBox(col: LinearLayout, hint: String) {
        val et = field(hint, query)
        et.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, st: Int, c: Int, a: Int) {}
            override fun onTextChanged(s: CharSequence?, st: Int, b: Int, c: Int) {}
            override fun afterTextChanged(s: Editable?) {
                query = s?.toString() ?: ""
                refill()
            }
        })
        val p = LinearLayout.LayoutParams(MATCH, WRAP)
        p.setMargins(dp(12), dp(10), dp(12), dp(6))
        col.addView(et, p)
    }

    private fun row(
        title: String, sub: String, right: String, bold: Boolean,
        onClick: () -> Unit, onLong: (() -> Unit)? = null
    ): View {
        val wrap = LinearLayout(this)
        wrap.orientation = LinearLayout.VERTICAL
        val r = LinearLayout(this)
        r.gravity = Gravity.CENTER_VERTICAL
        r.setPadding(dp(14), dp(10), dp(14), dp(10))
        val first = title.trimStart('\u200E', ' ', '●').take(1)
        val letter = if (first.isNotEmpty() && first[0].isLetterOrDigit()) first.uppercase() else "#"
        val av = tv(letter, 18f, Color.WHITE, true)
        av.gravity = Gravity.CENTER
        av.background = round(accent(), 24)
        r.addView(av, LinearLayout.LayoutParams(dp(48), dp(48)))
        val mid = LinearLayout(this)
        mid.orientation = LinearLayout.VERTICAL
        mid.setPadding(dp(12), 0, dp(12), 0)
        val tt = tv(title, 17f, fg(), bold)
        tt.maxLines = 1
        tt.ellipsize = TextUtils.TruncateAt.END
        mid.addView(tt)
        if (sub.isNotEmpty()) {
            val ss = tv(sub, 14f, fg3())
            ss.maxLines = 1
            ss.ellipsize = TextUtils.TruncateAt.END
            mid.addView(ss)
        }
        r.addView(mid, LinearLayout.LayoutParams(0, WRAP, 1f))
        if (right.isNotEmpty()) r.addView(tv(right, 12f, fg3()))
        wrap.addView(r)
        val d = View(this)
        d.setBackgroundColor(line())
        wrap.addView(d, LinearLayout.LayoutParams(MATCH, 1))
        wrap.setOnClickListener { onClick() }
        if (onLong != null) wrap.setOnLongClickListener { onLong(); true }
        return wrap
    }

    // ----- القائمة -----
    private fun buildList(col: LinearLayout) {
        bar(
            col, "MeSMS", false,
            "جهات" to { screen = 3; query = ""; render() },
            "+ جديدة" to { addr = ""; presetBody = ""; screen = 2; render() },
            "⚙" to { screen = 4; render() }
        )
        if (!Sms.isDefault(this)) {
            val ban = tv("اضغط هنا لجعل التطبيق هو الافتراضي (للاستقبال والحذف والإشعارات)", 14f, 0xFF5C4300.toInt())
            ban.setBackgroundColor(0xFFFFF1B8.toInt())
            ban.setPadding(dp(14), dp(10), dp(14), dp(10))
            ban.setOnClickListener { requestDefault() }
            col.addView(ban, LinearLayout.LayoutParams(MATCH, WRAP))
        }
        searchBox(col, "ابحث بالاسم أو الرقم أو نص الرسالة")
        listBox = scrollBody(col, 0)
        fillList()
    }

    private fun fillList() {
        val box = listBox ?: return
        box.removeAllViews()
        val q = query.trim().lowercase()
        val shown = threads.filter {
            q.isEmpty() || it.name.lowercase().contains(q) || it.addr.contains(q) || it.last.lowercase().contains(q)
        }.take(400)
        if (shown.isEmpty()) {
            val m = tv(
                if (loading) "جارٍ التحميل…" else if (q.isEmpty()) "لا توجد رسائل" else "لا توجد نتائج",
                16f, fg3()
            )
            m.gravity = Gravity.CENTER
            m.setPadding(0, dp(40), 0, 0)
            box.addView(m, LinearLayout.LayoutParams(MATCH, WRAP))
            return
        }
        for (t in shown) {
            val title = if (t.name.isNotEmpty()) t.name else disp(t.addr)
            box.addView(
                row(
                    (if (t.unread > 0) "● " else "") + title, t.last, fmt(t.date), t.unread > 0,
                    { open(t.addr); render() },
                    { threadMenu(t) }
                )
            )
        }
    }

    private fun threadMenu(t: Thr) {
        dlg().setTitle(if (t.name.isNotEmpty()) t.name else disp(t.addr))
            .setItems(arrayOf("حذف المحادثة", "حظر الرقم")) { _, w ->
                if (w == 0) {
                    if (!Sms.isDefault(this)) {
                        toast("اجعل التطبيق هو الافتراضي أولاً")
                    } else {
                        dlg().setMessage("حذف هذه المحادثة نهائياً؟")
                            .setPositiveButton("حذف") { _, _ -> Sms.delete(this, t.addr); loadAsync() }
                            .setNegativeButton("إلغاء", null).show()
                    }
                } else {
                    Prefs.block(this, t.addr)
                    toast("تم حظر الرقم")
                    loadAsync()
                }
            }.show()
    }

    // ----- المحادثة -----
    private fun buildChat(col: LinearLayout) {
        val name = Sms.contactName(this, addr)
        bar(col, name ?: disp(addr), true, "حظر" to { confirmBlock() })
        val sv = ScrollView(this)
        val box = LinearLayout(this)
        box.orientation = LinearLayout.VERTICAL
        box.setPadding(0, dp(8), 0, dp(8))
        sv.addView(box, ViewGroup.LayoutParams(MATCH, WRAP))
        col.addView(sv, LinearLayout.LayoutParams(MATCH, 0, 1f))
        chatBox = box
        chatScroll = sv

        val h = LinearLayout(this)
        h.gravity = Gravity.CENTER_VERTICAL
        h.setPadding(dp(8), dp(6), dp(8), dp(6))
        val et = field("اكتب رسالة", "", multi = true)
        et.maxLines = 4
        val send = pill("إرسال", accent()) {
            val t = et.text.toString().trim()
            if (t.isNotEmpty() && doSend(addr, t)) {
                et.setText("")
                fillChat()
            }
        }
        h.addView(et, LinearLayout.LayoutParams(0, WRAP, 1f))
        h.addView(send, LinearLayout.LayoutParams(WRAP, WRAP).apply { marginStart = dp(8) })
        col.addView(h, LinearLayout.LayoutParams(MATCH, WRAP))
        fillChat()
    }

    private fun fillChat() {
        val box = chatBox ?: return
        box.removeAllViews()
        for (m in Sms.messages(this, addr)) box.addView(bubble(m))
        val sv = chatScroll
        sv?.post { sv.fullScroll(View.FOCUS_DOWN) }
    }

    private fun bubble(m: Msg): View {
        val w = LinearLayout(this)
        w.orientation = LinearLayout.VERTICAL
        w.setPadding(dp(12), dp(4), dp(12), dp(4))
        val g = if (m.sent) Gravity.START else Gravity.END
        val b = tv(m.body, 16f, if (m.sent) Color.WHITE else fg())
        b.background = round(if (m.sent) accent() else bubbleIn(), 16)
        b.setPadding(dp(12), dp(8), dp(12), dp(8))
        b.maxWidth = (resources.displayMetrics.widthPixels * 0.78f).toInt()
        b.setTextIsSelectable(true)
        w.addView(b, LinearLayout.LayoutParams(WRAP, WRAP).apply { gravity = g })
        val tm = tv(fmt(m.date) + (if (m.failed) " · فشل الإرسال" else ""), 11f, if (m.failed) Color.RED else fg3())
        w.addView(tm, LinearLayout.LayoutParams(WRAP, WRAP).apply { gravity = g })
        return w
    }

    private fun confirmBlock() {
        dlg().setMessage("حظر هذا الرقم؟ لن تصلك إشعاراته وستختفي محادثته.")
            .setPositiveButton("حظر") { _, _ ->
                Prefs.block(this, addr)
                screen = 0
                render()
                loadAsync()
            }
            .setNegativeButton("إلغاء", null).show()
    }

    // ----- رسالة جديدة -----
    private fun buildNew(col: LinearLayout) {
        bar(col, "رسالة جديدة", true)
        val box = scrollBody(col)
        val to = field("الرقم", addr, phone = true)
        val body = field("نص الرسالة", presetBody, multi = true)
        body.minLines = 4
        body.gravity = Gravity.TOP
        box.addView(to, lp())
        box.addView(body, lp(10))
        val go = pill("إرسال", accent()) {
            val n = to.text.toString().trim()
            val t = body.text.toString().trim()
            if (n.isEmpty() || t.isEmpty()) {
                toast("اكتب الرقم والرسالة")
            } else if (doSend(n, t)) {
                presetBody = ""
                addr = n
                screen = 1
                render()
            }
        }
        box.addView(go, LinearLayout.LayoutParams(WRAP, WRAP).apply { topMargin = dp(14); gravity = Gravity.END })
    }

    // ----- جهات الاتصال -----
    private fun buildContacts(col: LinearLayout) {
        bar(col, "جهات", true)
        searchBox(col, "ابحث في جهات الاتصال")
        listBox = scrollBody(col, 0)
        fillContacts()
    }

    private fun fillContacts() {
        val box = listBox ?: return
        box.removeAllViews()
        if (checkSelfPermission(Manifest.permission.READ_CONTACTS) != PackageManager.PERMISSION_GRANTED) {
            val m = tv("اسمح للتطبيق بقراءة جهات الاتصال", 16f, fg3())
            m.gravity = Gravity.CENTER
            m.setPadding(0, dp(40), 0, dp(16))
            box.addView(m, LinearLayout.LayoutParams(MATCH, WRAP))
            box.addView(
                pill("السماح", accent()) { requestPermissions(arrayOf(Manifest.permission.READ_CONTACTS), 1) },
                LinearLayout.LayoutParams(WRAP, WRAP).apply { gravity = Gravity.CENTER_HORIZONTAL }
            )
            return
        }
        val all = contacts ?: Sms.contacts(this).also { contacts = it }
        val q = query.trim().lowercase()
        val shown = all.filter { q.isEmpty() || it.first.lowercase().contains(q) || it.second.contains(q) }.take(400)
        if (shown.isEmpty()) {
            val m = tv("لا توجد جهات", 16f, fg3())
            m.gravity = Gravity.CENTER
            m.setPadding(0, dp(40), 0, 0)
            box.addView(m, LinearLayout.LayoutParams(MATCH, WRAP))
            return
        }
        for (p in shown) {
            box.addView(row(p.first, disp(p.second), "", false, { open(p.second); render() }))
        }
    }

    // ----- الإعدادات -----
    private fun section(box: LinearLayout, title: String) {
        val t = tv(title, 14f, accent(), true)
        box.addView(t, lp(18))
    }

    private fun seg(opts: List<String>, sel: Int, cb: (Int) -> Unit): LinearLayout {
        val h = LinearLayout(this)
        opts.forEachIndexed { i, o ->
            val t = tv(o, 15f, if (i == sel) Color.WHITE else fg(), i == sel)
            t.gravity = Gravity.CENTER
            t.setPadding(dp(6), dp(10), dp(6), dp(10))
            t.background = round(if (i == sel) accent() else bubbleIn(), 12)
            t.setOnClickListener { cb(i) }
            val p = LinearLayout.LayoutParams(0, WRAP, 1f)
            p.marginEnd = dp(8)
            h.addView(t, p)
        }
        return h
    }

    private fun switchRow(label: String, on: Boolean, cb: (Boolean) -> Unit): View {
        val h = LinearLayout(this)
        h.gravity = Gravity.CENTER_VERTICAL
        h.setPadding(0, dp(8), 0, dp(8))
        h.addView(tv(label, 16f, fg()), LinearLayout.LayoutParams(0, WRAP, 1f))
        val s = Switch(this)
        s.isChecked = on
        s.setOnCheckedChangeListener { _, v -> cb(v) }
        h.addView(s)
        return h
    }

    private fun buildSettings(col: LinearLayout) {
        bar(col, "الإعدادات", true)
        val box = scrollBody(col)

        section(box, "الإشعارات")
        box.addView(switchRow("صوت الإشعار", Prefs.sound(this)) { Prefs.setSound(this, it) })
        box.addView(switchRow("الاهتزاز", Prefs.vibrate(this)) { Prefs.setVibrate(this, it) })

        section(box, "المظهر")
        box.addView(seg(listOf("تلقائي", "فاتح", "داكن"), Prefs.theme(this)) {
            Prefs.setTheme(this, it)
            render()
        }, lp(6))

        section(box, "حجم الخط")
        box.addView(seg(listOf("صغير", "متوسط", "كبير"), Prefs.font(this)) {
            Prefs.setFont(this, it)
            render()
        }, lp(6))

        section(box, "الأرقام المحظورة")
        val bl = tv("إدارة الأرقام المحظورة (" + Prefs.blocked(this).size + ")", 16f, fg())
        bl.background = round(bubbleIn(), 12)
        bl.setPadding(dp(14), dp(14), dp(14), dp(14))
        bl.setOnClickListener { screen = 5; render() }
        box.addView(bl, lp(6))

        section(box, "التطبيق الافتراضي")
        if (Sms.isDefault(this)) {
            box.addView(tv("✓ التطبيق هو الافتراضي لإدارة الرسائل", 16f, fg()), lp(6))
        } else {
            box.addView(
                pill("اجعله التطبيق الافتراضي", accent()) { requestDefault() },
                LinearLayout.LayoutParams(WRAP, WRAP).apply { topMargin = dp(6) }
            )
        }
    }

    private fun buildBlocked(col: LinearLayout) {
        bar(col, "الأرقام المحظورة", true)
        val box = scrollBody(col)
        val h = LinearLayout(this)
        h.gravity = Gravity.CENTER_VERTICAL
        val et = field("رقم للحظر", "", phone = true)
        h.addView(et, LinearLayout.LayoutParams(0, WRAP, 1f))
        h.addView(
            pill("حظر", accent()) {
                val n = et.text.toString().trim()
                if (Sms.key(n).isEmpty()) {
                    toast("اكتب رقماً صحيحاً")
                } else {
                    Prefs.block(this, n)
                    render()
                }
            },
            LinearLayout.LayoutParams(WRAP, WRAP).apply { marginStart = dp(8) }
        )
        box.addView(h, lp())
        val list = Prefs.blocked(this)
        if (list.isEmpty()) {
            val m = tv("لا توجد أرقام محظورة", 16f, fg3())
            m.gravity = Gravity.CENTER
            m.setPadding(0, dp(30), 0, 0)
            box.addView(m, lp())
            return
        }
        for (n in list) {
            val r = LinearLayout(this)
            r.gravity = Gravity.CENTER_VERTICAL
            r.setPadding(0, dp(10), 0, dp(10))
            r.addView(tv(disp(n), 17f, fg()), LinearLayout.LayoutParams(0, WRAP, 1f))
            r.addView(pill("إلغاء الحظر", 0xFF666666.toInt()) {
                Prefs.unblock(this, n)
                render()
            })
            box.addView(r, lp(4))
        }
    }
}
'''

for path, text in FILES.items():
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

print("MeSMS project generated:", len(FILES), "files")
