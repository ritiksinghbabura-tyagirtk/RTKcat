package com.rtk.telegrammanager

import android.content.Context
import android.graphics.Color as AndroidColor
import androidx.compose.ui.graphics.Color
import org.json.JSONObject

data class SetupUiConfig(
    val brand: String,
    val subtitle: String,
    val step1Heading: String,
    val step1Description: String,
    val step1Field: String,
    val step1Button: String,
    val step2Heading: String,
    val step2Description: String,
    val permissionHeading: String,
    val permissionDescription: String,
    val permissionButton: String,
    val deviceHeading: String,
    val deviceDescription: String,
    val deviceRefresh: String,
    val deviceCheck: String,
    val notificationHeading: String,
    val notificationDescription: String,
    val notificationButton: String,
    val completeButton: String,
    val background: Color,
    val surface: Color,
    val primary: Color,
    val secondary: Color,
    val text: Color,
    val muted: Color
) {
    companion object {
        fun load(context: Context): SetupUiConfig {
            val json = runCatching {
                context.assets.open("setup_ui.json").bufferedReader().use {
                    JSONObject(it.readText())
                }
            }.getOrElse { JSONObject() }

            val step1 = json.optJSONObject("step1") ?: JSONObject()
            val step2 = json.optJSONObject("step2") ?: JSONObject()
            val theme = json.optJSONObject("theme") ?: JSONObject()

            fun root(key: String, fallback: String) =
                json.optString(key, fallback).takeIf { it.isNotBlank() } ?: fallback

            fun s(obj: JSONObject, key: String, fallback: String) =
                obj.optString(key, fallback).takeIf { it.isNotBlank() } ?: fallback

            fun color(key: String, fallback: Long): Color {
                val value = theme.optString(key, "")
                return runCatching {
                    Color(AndroidColor.parseColor(value))
                }.getOrDefault(Color(fallback))
            }

            return SetupUiConfig(
                brand = root("brand", "RTK TELEGRAM MANAGER"),
                subtitle = root("subtitle", "Secure device management"),
                step1Heading = s(step1, "heading", "Developer Authentication"),
                step1Description = s(step1, "description", "Enter your authorized developer key to continue."),
                step1Field = s(step1, "field", "Developer Key"),
                step1Button = s(step1, "button", "VERIFY & CONTINUE"),
                step2Heading = s(step2, "heading", "Set Up Your Environment"),
                step2Description = s(step2, "description", "Review the permissions required by the features you choose to use."),
                permissionHeading = s(step2, "permission_heading", "Permission Management"),
                permissionDescription = s(step2, "permission_description", "Review and grant permissions for the features you choose."),
                permissionButton = s(step2, "permission_button", "GRANT ALL PERMISSIONS"),
                deviceHeading = s(step2, "device_heading", "Device Management Status"),
                deviceDescription = s(step2, "device_description", "Device management requires authorized Android provisioning."),
                deviceRefresh = s(step2, "device_refresh", "REFRESH MANAGEMENT STATUS"),
                deviceCheck = s(step2, "device_check", "CHECK DEVICE MANAGEMENT"),
                notificationHeading = s(step2, "notification_heading", "Notification Access"),
                notificationDescription = s(step2, "notification_description", "Configure notification access through Android system settings."),
                notificationButton = s(step2, "notification_button", "OPEN NOTIFICATION SETTINGS"),
                completeButton = s(step2, "complete_button", "COMPLETE SETUP"),
                background = color("background", 0xFF050807),
                surface = color("surface", 0xFF101915),
                primary = color("primary", 0xFF39FF88),
                secondary = color("secondary", 0xFF12B76A),
                text = color("text", 0xFFF2FFF7),
                muted = color("muted", 0xFF9CB5A5)
            )
        }
    }
}
