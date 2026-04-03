#!/usr/bin/env python3
import argparse
import sys
import psutil

def check_temp(warning, critical):
    temps = psutil.sensors_temperatures()

    if not temps:
        print("UNKNOWN: No temperature sensors found.")
        sys.exit(3)

    # Use 'coretemp' for Intel or 'k10temp' for AMD; falls back to first available
    sensor_name = 'coretemp' if 'coretemp' in temps else list(temps.keys())[0]
    current_temp = temps[sensor_name][0].current

    status_str = f"CPU Temp: {current_temp}°C | temp={current_temp};{warning};{critical};0;100"

    if current_temp >= critical:
        print(f"CRITICAL: {status_str}")
        sys.exit(2)
    elif current_temp >= warning:
        print(f"WARNING: {status_str}")
        sys.exit(1)
    else:
        print(f"OK: {status_str}")
        sys.exit(0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Monitor CPU temperature.")
    parser.add_argument("-w", "--warning", type=int, default=70, help="Warning threshold (default 70)")
    parser.add_argument("-c", "--critical", type=int, default=80, help="Critical threshold (default 80)")

    args = parser.parse_args()
    try:
        check_temp(args.warning, args.critical)
    except Exception as e:
        print(f"UNKNOWN: Error reading sensors: {e}")
        sys.exit(3)