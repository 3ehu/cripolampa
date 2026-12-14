#pragma once
/*
 * Example build-time secrets for WLED (Cripolampa).
 * Przykładowe sekrety dla kompilacji WLED.
 *
 * NOT NEEDED for normal use: WLED starts its own access point "WLED-AP"
 * and you enter your Wi-Fi in the web UI. Use this only if you want
 * Wi-Fi credentials compiled into the firmware.
 *
 * Copy to <WLED>/wled00/my_config.h (that file is git-ignored by WLED).
 * NEVER commit the real my_config.h and never publish a .bin built with it:
 * the password would be readable inside the binary.
 */

// #define CLIENT_SSID "your-wifi-name"
// #define CLIENT_PASS "your-wifi-password"
// #define MDNS_NAME   "creeper"          // or "jednorozec"
