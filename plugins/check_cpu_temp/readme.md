## 📖 Overview

The `check_cpu_temp` plugin is a lightweight, cross-platform Python script designed to monitor the package temperature of your CPU. It reads hardware sensors directly and outputs a standardized status string with performance data (perf-data) suitable for graphing.

Unlike bash scripts that rely on parsing `sensors` output (which can vary wildly between Linux distributions), this plugin uses the `psutil` library to safely and consistently query hardware temperatures across different architectures (Intel `coretemp`, AMD `k10temp`, etc.).

## 🔧 Installation & Prerequisites

While Python 3 is standard on most modern operating systems, this script requires the `psutil` library to read hardware sensors. 

You can install it system-wide or within the user space of your monitoring agent (see above for instructions). If you are using a monitoring agent that supports Python plugins, ensure that the agent's Python environment has access to `psutil`.

```bash
# Debian/Ubuntu
sudo apt-get install python3-psutil

# RHEL/CentOS/Rocky
sudo dnf install python3-psutil

# Via pip (if OS packages are not available)
pip3 install psutil
```

## 🚦 Exit Codes
This plugin strictly adheres to the standard nagios exit code conventions, allowing your monitoring system to automatically trigger the correct alert states.

| Exit Code | Status   | Condition                                                                    |
|-----------|----------|------------------------------------------------------------------------------|
| 0         | OK       | Temperature is below the warning threshold.                                  |
| 1         | WARNING  | Temperature has exceeded the warning threshold but is below critical.        |
| 2         | CRITICAL | Temperature has exceeded the critical threshold. Risk of thermal throttling. |
| 3         | UNKNOWN  | The script could not read the hardware sensors or psutil is missing.         |

## 📊 Performance Data

The script outputs data in standard Nagios plugin format, including performance data appended after the | pipe character.

Example Output:`OK: CPU Temp: 45.0°C | temp=45.0;70;80;0;100`
