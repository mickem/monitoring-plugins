# 🚀 Welcome to the Monitoring Plugin Gallery

Welcome to the central repository for browsing, downloading, and managing monitoring plugins. 
Whether you are tracking CPU temperatures, database lag, or API latency, this gallery provides standardized, ready-to-install packages for your monitoring agents (like Nagios, Zabbix, Telegraf, or Sensu).

---

## 🛠️ How to Use This Site

### 1. Browse and Download

Use the search bar or the navigation menu to find the plugin you need. 
Every plugin page is automatically generated from its source code and includes:

* **A Downloadable ZIP:** A pre-packaged file containing the script and its assets.
* **Dependencies:** Exactly what you need installed on your target machine (e.g., Python packages, OS libraries).
* **Usage Commands:** Copy-pasteable examples of how to execute the plugin and configure its thresholds.

### 2. Use the cli to automatically install scripts

If you have the `monitoring-plugin-cli` installed, you can directly install any plugin from this gallery to your monitoring agent with a single command:

```bash
monitoring-plugin install check_example_service
```

### 3. Add Your Favorite Plugins (Fork & Contribute)
Have a custom script that you use everywhere? You can easily add it to this public gallery! 

1. **Fork** this repository on GitHub.
2. Create a new folder under the `/plugins` directory (e.g., `/plugins/check_my_service`).
3. Add your script, a `README.md`, and a `metadata.yaml` file.
4. Open a **Pull Request**.
5. Once merged, the CI/CD pipeline will automatically package your ZIP file, index your metadata, and publish the new page to this site.

### 4. Create Your Own Private Gallery (Clone & Host)
Need an internal "App Store" for your company's proprietary monitoring scripts? You can use this exact architecture for yourself.

1. **Clone** this repository.
2. Delete the contents of the `/plugins` directory and add your own internal plugins.
3. Push to your own GitHub/GitLab repository.
4. The included GitHub Actions will automatically generate and host your private plugin gallery on GitHub Pages. 
5. No database or backend infrastructure required!

---

## 📂 Repository Structure

If you are exploring the code or building your own, here is how the magic works:

* `/plugins/`: The core directory. Every sub-folder here is treated as an independent plugin.
* `metadata.yaml`: The brain of each plugin. This file defines the version, tags, and commands. The site generator reads this to build the UI and search index.
* `generate_plugin_docs.py`: The Python script that runs during the MkDocs build process to zip the folders and dynamically generate the Markdown pages.

## 📝 Quick Start: Adding a New Plugin

To add a new plugin to this repository, create a new folder under `/plugins` named after your plugin (e.g., `check_memory`). Inside that folder, you need exactly three things: your script, a `README.md`, and a `metadata.yaml` file.

### The `metadata.yaml` Template

Copy and paste this template into your new plugin folder and update the values. Our build system uses this file to generate the download links, usage instructions, and search tags on the website.

```yaml
# -------------------------------------------------------------------
# Plugin Metadata Template
# -------------------------------------------------------------------

# (Required) Unique identifier for the plugin. Use lowercase and underscores.
id: check_example_service

# (Required) Human-readable name displayed on the website.
name: "Example Service Monitor"

# (Required) Semantic versioning (e.g., 1.0.0).
version: "1.0.0"

# (Optional) List of tags for the website's search and filtering.
tags: 
  - linux
  - network
  - api

# (Optional) System or package requirements needed to run the script.
dependencies:
  - python3 >= 3.8
  - python3-requests
  - curl

# (Required) At least one command showing how to use the plugin.
commands:
  - name: Basic Check
    usage: "./check_example_service.py --host api.example.com"
    description: "Pings the API and returns an OK status if the latency is under 500ms."
  - name: Check with Custom Thresholds
    usage: "./check_example_service.py --host api.example.com -w 200 -c 500"
    description: "Sets custom warning (200ms) and critical (500ms) thresholds."

# (Optional) Available configuration arguments for the script.
config_options:
  - key: warning
    type: integer
    default: 200
  - key: critical
    type: integer
    default: 500
```

The Folder Structure
Before opening a Pull Request, ensure your new plugin folder looks exactly like this:

```Plaintext
/plugins
  /check_example_service
    ├── check_example_service.py   # Your actual monitoring script
    ├── metadata.yaml              # The filled-out template above
    └── README.md                  # Any deep-dive documentation (auto-appended to the web page)
```