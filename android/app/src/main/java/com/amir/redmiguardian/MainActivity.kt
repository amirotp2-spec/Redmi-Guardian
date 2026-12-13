package com.amir.redmiguardian

import android.app.ActivityManager
import android.content.Context
import android.os.BatteryManager
import android.os.Bundle
import android.os.StatFs
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import java.text.DecimalFormat

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { GuardianScreen(this) }
    }
}

data class HealthSnapshot(
    val battery: String,
    val storage: String,
    val memory: String,
    val model: String,
    val android: String
)

private fun bytes(value: Long): String {
    val gb = value / (1024.0 * 1024.0 * 1024.0)
    return "${DecimalFormat("0.0").format(gb)} GB"
}

private fun readHealth(context: Context): HealthSnapshot {
    val batteryManager = context.getSystemService(Context.BATTERY_SERVICE) as BatteryManager
    val level = batteryManager.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY)
    val batteryStatus = if (level in 0..100) "$level%" else "Not available"

    val stat = StatFs(context.filesDir.absolutePath)
    val total = stat.totalBytes
    val free = stat.availableBytes
    val storage = "${bytes(free)} free / ${bytes(total)} total"

    val activityManager = context.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager
    val memoryInfo = ActivityManager.MemoryInfo()
    activityManager.getMemoryInfo(memoryInfo)
    val memory = "${bytes(memoryInfo.availMem)} available / ${bytes(memoryInfo.totalMem)} total"

    return HealthSnapshot(
        battery = batteryStatus,
        storage = storage,
        memory = memory,
        model = android.os.Build.MODEL ?: "Unknown",
        android = android.os.Build.VERSION.RELEASE ?: "Unknown"
    )
}

@Composable
private fun GuardianScreen(context: Context) {
    var snapshot by remember { mutableStateOf(readHealth(context)) }
    MaterialTheme(colorScheme = darkColorScheme(
        primary = androidx.compose.ui.graphics.Color(0xFF42A5F5),
        background = androidx.compose.ui.graphics.Color(0xFF0B1220),
        surface = androidx.compose.ui.graphics.Color(0xFF142238)
    )) {
        Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            Column(
                modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp)
            ) {
                Text("REDMI GUARDIAN", style = MaterialTheme.typography.headlineMedium,
                    color = MaterialTheme.colorScheme.primary)
                Text("Device health dashboard", color = MaterialTheme.colorScheme.onBackground)
                InfoCard("Device", "${snapshot.model} • Android ${snapshot.android}")
                InfoCard("Battery", snapshot.battery)
                InfoCard("Storage", snapshot.storage)
                InfoCard("Memory", snapshot.memory)
                Button(onClick = { snapshot = readHealth(context) }, modifier = Modifier.fillMaxWidth()) {
                    Text("Refresh health data")
                }
                Text(
                    "This is a basic local health dashboard, not a full antivirus. Android limits access to other apps and protected system data. No files or settings are changed.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onBackground
                )
            }
        }
    }
}

@Composable
private fun InfoCard(title: String, value: String) {
    Card(modifier = Modifier.fillMaxWidth(), colors = CardDefaults.cardColors(
        containerColor = MaterialTheme.colorScheme.surface
    )) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(title, style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.primary)
            Text(value, style = MaterialTheme.typography.bodyLarge)
        }
    }
}
