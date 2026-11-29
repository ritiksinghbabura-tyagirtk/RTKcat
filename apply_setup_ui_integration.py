from pathlib import Path
from datetime import datetime
import shutil
import sys

ROOT = Path.cwd()
MAIN = ROOT / "app/src/main/java/com/rtk/telegrammanager/MainActivity.kt"
STUDIO = ROOT / "rtk_setup_studio.py"
ASSETS = ROOT / "app/src/main/assets"
CONFIG = ROOT / "setup_ui.json"
HELPER = ROOT / "app/src/main/java/com/rtk/telegrammanager/SetupUiConfig.kt"

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = ROOT / f".rtk_integration_patch_backup_{stamp}"

for p in (MAIN, STUDIO, CONFIG):
    if not p.is_file():
        sys.exit(f"STOP: required file missing: {p}")

original_main = MAIN.read_text(encoding="utf-8")
original_studio = STUDIO.read_text(encoding="utf-8")

if "fun RTKTelegramManagerApp()" not in original_main:
    sys.exit("STOP: MainActivity source does not match expected structure.")
if 'self.path != "/save"' not in original_studio:
    sys.exit("STOP: Studio save handler does not match expected structure.")
if 'ASSETS_CONFIG' in original_studio:
    sys.exit("STOP: Studio appears to be already integrated.")

# Fail-closed exact replacements.
replacements = [
    (
        'SetupScreen(\n                    onSetupComplete = {',
        'SetupScreen(\n                    uiConfig = uiConfig,\n                    onSetupComplete = {',
    ),
    (
        '    var setupComplete by remember { mutableStateOf(storage.isSetupComplete()) }\n\n    MaterialTheme(\n        colorScheme = lightColorScheme(\n            primary = Color(0xFF6750A4),\n            secondary = Color(0xFF625B71),\n            background = Color(0xFFF9F7FC),\n            surface = Color.White\n        )\n    ) {',
        '''    var setupComplete by remember { mutableStateOf(storage.isSetupComplete()) }
    val uiConfig = remember { SetupUiConfig.load(context.applicationContext) }

    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = uiConfig.primary,
            secondary = uiConfig.secondary,
            background = uiConfig.background,
            surface = uiConfig.surface,
            onSurface = uiConfig.text,
            onSurfaceVariant = uiConfig.muted
        )
    ) {''',
    ),
    (
        'fun SetupScreen(onSetupComplete: () -> Unit) {',
        'fun SetupScreen(uiConfig: SetupUiConfig, onSetupComplete: () -> Unit) {',
    ),
    ('"RTK Telegram Manager",', 'uiConfig.brand,'),
    ('"Secure remote device management",', 'uiConfig.subtitle,'),
    ('"Developer Authentication",', 'uiConfig.step1Heading,'),
    ('Text("Enter Developer Key to load configuration.")',
     'Text(uiConfig.step1Description)'),
    ('label = { Text("Developer Key") }',
     'label = { Text(uiConfig.step1Field) }'),
    ('Text("VERIFY & CONTINUE")', 'Text(uiConfig.step1Button)'),
    ('"Required Permissions",', 'uiConfig.step2Heading,'),
    ('Text("Grant all necessary permissions for full service functionality.")',
     'Text(uiConfig.step2Description)'),
    ('Text("GRANT ALL PERMISSIONS ⚡")',
     'Text(uiConfig.permissionButton)'),
    ('text = "🛡️ DEVICE MANAGEMENT",',
     'text = uiConfig.deviceHeading,'),
    ('Text("REFRESH MANAGEMENT STATUS")',
     'Text(uiConfig.deviceRefresh)'),
    ('Text("CHECK DEVICE MANAGEMENT")',
     'Text(uiConfig.deviceCheck)'),
    ('Text("ENABLE NOTIFICATION ACCESS")',
     'Text(uiConfig.notificationButton)'),
    ('Text("COMPLETE SETUP")', 'Text(uiConfig.completeButton)'),
]

updated_main = original_main
for old, new in replacements:
    count = updated_main.count(old)
    if count != 1:
        sys.exit(f"STOP: expected exactly one occurrence ({count}) of: {old[:90]!r}")
    updated_main = updated_main.replace(old, new, 1)

# Add editable permission section heading and description.
old = '''                Spacer(Modifier.height(18.dp))

                Button(
                    onClick = {
                        allPermissionsLauncher.launch(permissionsToRequest)
                    },'''
new = '''                Spacer(Modifier.height(18.dp))

                Text(
                    uiConfig.permissionHeading,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold
                )
                Spacer(Modifier.height(6.dp))
                Text(uiConfig.permissionDescription)
                Spacer(Modifier.height(12.dp))

                Button(
                    onClick = {
                        allPermissionsLauncher.launch(permissionsToRequest)
                    },'''
if updated_main.count(old) != 1:
    sys.exit("STOP: permission section insertion anchor mismatch.")
updated_main = updated_main.replace(old, new, 1)

# Add editable device-management explanatory copy.
old = '''                        Spacer(Modifier.height(8.dp))

                        Text(
                            text = if (deviceManagementStatus.isDeviceOwner) {'''
new = '''                        Spacer(Modifier.height(8.dp))
                        Text(uiConfig.deviceDescription)
                        Spacer(Modifier.height(8.dp))

                        Text(
                            text = if (deviceManagementStatus.isDeviceOwner) {'''
if updated_main.count(old) != 1:
    sys.exit("STOP: device description insertion anchor mismatch.")
updated_main = updated_main.replace(old, new, 1)

# Add editable notification section heading and description.
old = '''                OutlinedButton(
                    onClick = {
                        runCatching {
                            context.startActivity('''
new = '''                Text(
                    uiConfig.notificationHeading,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold
                )
                Spacer(Modifier.height(6.dp))
                Text(uiConfig.notificationDescription)
                Spacer(Modifier.height(10.dp))

                OutlinedButton(
                    onClick = {
                        runCatching {
                            context.startActivity('''
if updated_main.count(old) != 1:
    sys.exit("STOP: notification section insertion anchor mismatch.")
updated_main = updated_main.replace(old, new, 1)

helper_source = r'''package com.rtk.telegrammanager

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
'''

# Patch Studio save handler to write both copies atomically.
old_save = '''            temp = CONFIG.with_suffix(".json.tmp")
            temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
            os.replace(temp, CONFIG)
            self.send_json({"ok": True, "message": "Saved successfully: setup_ui.json"})'''
new_save = '''            payload = json.dumps(data, indent=2, ensure_ascii=False) + "\\n"
            assets_config = ROOT / "app" / "src" / "main" / "assets" / "setup_ui.json"
            assets_config.parent.mkdir(parents=True, exist_ok=True)

            root_temp = CONFIG.with_suffix(".json.tmp")
            assets_temp = assets_config.with_suffix(".json.tmp")

            root_temp.write_text(payload, encoding="utf-8")
            assets_temp.write_text(payload, encoding="utf-8")

            os.replace(root_temp, CONFIG)
            os.replace(assets_temp, assets_config)

            self.send_json({
                "ok": True,
                "message": "Saved setup_ui.json and Android assets successfully."
            })'''

if original_studio.count(old_save) != 1:
    sys.exit("STOP: Studio save handler exact anchor mismatch.")

# Do not overwrite an existing helper unexpectedly.
if HELPER.exists():
    sys.exit(f"STOP: helper already exists: {HELPER}")

backup.mkdir()
shutil.copy2(MAIN, backup / MAIN.name)
shutil.copy2(STUDIO, backup / STUDIO.name)
shutil.copy2(CONFIG, backup / CONFIG.name)

try:
    MAIN.write_text(updated_main, encoding="utf-8")
    STUDIO.write_text(original_studio.replace(old_save, new_save, 1), encoding="utf-8")
    HELPER.write_text(helper_source, encoding="utf-8")
    ASSETS.mkdir(parents=True, exist_ok=True)
    shutil.copy2(CONFIG, ASSETS / "setup_ui.json")
except Exception:
    MAIN.write_text(original_main, encoding="utf-8")
    STUDIO.write_text(original_studio, encoding="utf-8")
    HELPER.unlink(missing_ok=True)
    raise

print("INTEGRATION PATCH APPLIED")
print("Backup:", backup)
print("Created:", HELPER.relative_to(ROOT))
print("Updated: MainActivity.kt")
print("Updated: rtk_setup_studio.py")
print("Copied: setup_ui.json -> app/src/main/assets/setup_ui.json")
