import yaml
import mkdocs_gen_files
import re
import io
import zipfile
from pathlib import Path

# Configuration
PLUGINS_SRC = Path("plugins")
DOCS_DEST = Path("plugins")
MKDOCS_CONFIG_PATH = Path("mkdocs.yml")
ASSETS_ZIPS_DEST = Path("assets/zips")

nav = mkdocs_gen_files.Nav()
tag_index = {}
plugins_list = []


def load_repo_url():
    if not MKDOCS_CONFIG_PATH.exists():
        return ""

    mkdocs_text = MKDOCS_CONFIG_PATH.read_text(encoding="utf-8")

    # BaseLoader avoids constructor errors for MkDocs python/name tags.
    try:
        config = yaml.load(mkdocs_text, Loader=yaml.BaseLoader) or {}
        repo_url = str(config.get("repo_url") or "").strip().rstrip("/")
        if repo_url:
            return repo_url
    except yaml.YAMLError:
        pass

    match = re.search(r"^\s*repo_url\s*:\s*(.+?)\s*$", mkdocs_text, flags=re.MULTILINE)
    if not match:
        return ""

    value = match.group(1).strip().strip('"').strip("'")
    return value.rstrip("/")


REPO_URL = load_repo_url()


def slugify_tag(value):
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "tag"


def normalize_script_text(value):
    lines = [line.rstrip() for line in str(value).splitlines() if line.strip()]
    return "\n".join(lines)


def script_language_for_os(os_name):
    return "powershell" if os_name.lower() in {"windows", "win", "win32"} else "bash"


def normalize_preinstall_blocks(pre_install):
    blocks = []

    # Backward-compatible single script definition
    if isinstance(pre_install, str):
        script = normalize_script_text(pre_install)
        return [("", script)] if script else []

    # Backward-compatible list of command lines
    if isinstance(pre_install, list) and all(not isinstance(item, dict) for item in pre_install):
        script = normalize_script_text("\n".join(str(item) for item in pre_install))
        return [("", script)] if script else []

    # New format: list of OS-specific blocks
    if isinstance(pre_install, list):
        for item in pre_install:
            if not isinstance(item, dict):
                continue

            os_name = str(item.get("operating_system") or item.get("os") or "").strip()
            script_value = item.get("script") or item.get("commands")
            script = normalize_script_text(script_value) if script_value is not None else ""
            if script:
                blocks.append((os_name, script))
        return blocks

    # Optional map format: { linux: "...", windows: "..." }
    if isinstance(pre_install, dict):
        for os_name, script_value in pre_install.items():
            script = normalize_script_text(script_value)
            if script:
                blocks.append((str(os_name).strip(), script))
        return blocks

    return []


def build_plugin_zip_bytes(plugin_dir):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in sorted(plugin_dir.rglob("*")):
            if not file_path.is_file():
                continue

            archive.write(file_path, file_path.relative_to(plugin_dir).as_posix())

    return buffer.getvalue()

for plugin_dir in PLUGINS_SRC.iterdir():
    if not plugin_dir.is_dir():
        continue

    metadata_path = plugin_dir / "plugin.yaml"
    readme_path = plugin_dir / "README.md"

    if not metadata_path.exists():
        continue

    # 1. Load Metadata
    with open(metadata_path, "r") as f:
        meta = yaml.safe_load(f)
    
    plugin_id = plugin_dir.name

    # 2. Create the ZIP file as a virtual docs asset
    zip_name = f"{plugin_id}.zip"
    zip_asset_path = ASSETS_ZIPS_DEST / zip_name
    source_url = f"{REPO_URL}/tree/main/plugins/{plugin_dir.name}" if REPO_URL else ""

    with mkdocs_gen_files.open(zip_asset_path, "wb") as zip_file:
        zip_file.write(build_plugin_zip_bytes(plugin_dir))

    # 3. Generate the Markdown Page content
    full_doc_path = DOCS_DEST / f"{plugin_id}.md"
    name = meta.get('name', plugin_id.replace('_', ' ').title())
    icon = str(meta.get('icon', '')).strip()
    display_name = f"{icon} {name}" if icon else name

    # Capture tags for the generated tags index page.
    seen_tag_keys = set()
    plugin_tag_links = []
    for raw_tag in meta.get('tags', []):
        tag_text = str(raw_tag).strip()
        if not tag_text:
            continue

        tag_key = tag_text.lower()
        tag_slug = slugify_tag(tag_key)
        if tag_key in seen_tag_keys:
            continue

        seen_tag_keys.add(tag_key)
        plugin_tag_links.append(f"[#{tag_text}](tags.md#tag-{tag_slug})")
        tag_entry = tag_index.setdefault(tag_key, {"display": tag_text, "slug": tag_slug, "plugins": []})
        tag_entry["plugins"].append({"name": display_name, "doc": f"{plugin_id}.md"})

    with mkdocs_gen_files.open(full_doc_path, "w") as fd:
        # Title & Description
        fd.write(f"# {display_name}\n\n")
        fd.write(f"**Version:** {meta.get('version', '1.0.0')} | ")
        fd.write(f"**Tags:** {', '.join(plugin_tag_links)}\n\n")

        # Download Button (Material for MkDocs style)
        fd.write(
            f'[:octicons-download-24: Download {zip_name}](../assets/zips/{zip_name}){{ .md-button .md-button--primary }}')
        if source_url:
            fd.write(
                f' [:fontawesome-brands-github: Source code]({source_url}){{ .md-button }}')
        fd.write("\n\n")

        # Requirements/Dependencies
        if "dependencies" in meta:
            fd.write("### Dependencies\n")
            for dep in meta['dependencies']:
                fd.write(f"- `{dep}`\n")
            fd.write("\n")

        pre_install_blocks = normalize_preinstall_blocks(meta.get("pre-install"))
        if pre_install_blocks:
            fd.write('??? info "Pre-install"\n')
            for os_name, script in pre_install_blocks:
                if os_name:
                    fd.write(f"    **{os_name}**\n\n")

                fd.write(f"    ```{script_language_for_os(os_name)}\n")
                for script_line in script.splitlines():
                    fd.write(f"    {script_line}\n")
                fd.write("    ```\n\n")
            fd.write("\n")

        # Commands
        if "commands" in meta:
            fd.write("### Usage\n")
            for cmd in meta['commands']:
                fd.write(f"**{cmd['name']}**\n")
                fd.write(f"```bash\n{cmd['usage']}\n```\n")
                fd.write(f"*{cmd['description']}*\n\n")

        # Append original README content
        if readme_path.exists():
            fd.write("---\n")
            fd.write(readme_path.read_text())

    # Track plugins for nav building
    plugins_list.append((plugin_id, display_name, f"{plugin_id}.md"))

with mkdocs_gen_files.open(DOCS_DEST / "tags.md", "w") as tags_file:
    tags_file.write("# Tags\n\n")

    if not tag_index:
        tags_file.write("No tags found in plugin metadata.\n")
    else:
        for tag_key in sorted(tag_index):
            tag_entry = tag_index[tag_key]
            tags_file.write(f"<a id=\"tag-{tag_entry['slug']}\"></a>\n")
            tags_file.write(f"## #{tag_entry['display']}\n\n")

            for plugin in sorted(tag_entry["plugins"], key=lambda p: p["name"].lower()):
                tags_file.write(f"- [{plugin['name']}]({plugin['doc']})\n")

            tags_file.write("\n")


# Generate plugins index page with custom layout
with mkdocs_gen_files.open(f"{DOCS_DEST}/index.md", "w") as index_file:
    index_file.write("# Monitoring Plugins\n\n")
    index_file.write("Browse our collection of monitoring plugins for NSClient.\n\n")
    
    for plugin_id, plugin_name, plugin_path in sorted(plugins_list, key=lambda x: x[1].lower()):
        # Find the original plugin directory to read README
        plugin_dir = PLUGINS_SRC / next(d.name for d in PLUGINS_SRC.iterdir() if d.is_dir() and (d / "plugin.yaml").exists() and 
                                       yaml.safe_load((d / "plugin.yaml").open()).get('id', d.name) == plugin_id)
        readme_path = plugin_dir / "README.md"
        
        # Extract description from README (first 100 chars, excluding lines starting with #)
        description = ""
        if readme_path.exists():
            readme_content = readme_path.read_text()
            for line in readme_content.split('\n'):
                stripped_line = line.strip()
                # Skip empty lines and lines starting with #
                if stripped_line and not stripped_line.startswith('#'):
                    description += stripped_line + " "
                    if len(description) >= 100:
                        break
            description = description[:100].strip()
        
        # Load metadata to get icon
        metadata_path = plugin_dir / "plugin.yaml"
        with open(metadata_path, "r") as f:
            meta = yaml.safe_load(f)
        icon = str(meta.get('icon', '')).strip()
        
        # Write plugin card
        index_file.write(f"## [{icon} {meta.get('name', plugin_id)}]({plugin_path})\n\n")
        if description:
            index_file.write(f"{description}...\n\n")
        index_file.write("\n")
