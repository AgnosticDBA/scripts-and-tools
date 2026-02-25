# 📚 Manning & Humble Bundle Batch Downloader Guide

Use this guide to batch-download PDFs from your Manning library after purchasing a new Humble Bundle.

---

## 🚀 Quick Steps

### 1. Generate Download Links
1. Open your browser and log into your **Manning Dashboard**.
2. Open the **Browser Console** (`Cmd + Option + J` in Chrome, `Cmd + Option + I` then click 'Console' in Safari).
3. If prompted, type `allow pasting` and hit Enter.
4. Paste the following code to save your unique PDF links:

```javascript
(function() {
    let uniqueLinks = new Set();
    document.querySelectorAll('a[href*="downloadFormat=PDF"]').forEach(a => {
        uniqueLinks.add(a.href);
    });
    const blob = new Blob([Array.from(uniqueLinks).join("\n")], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.style.display = 'none';
    a.href = url;
    a.download = 'manning_links.txt';
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    console.log(`✅ Found ${uniqueLinks.size} unique PDF links. File saved to Downloads.`);
})();
```

### 2. Get your Session Cookie
This is required to allow the terminal script to bypass the login page.
1. In the same browser tab, stay on the Manning Dashboard.
2. Right-click anywhere -> **Inspect** -> go to the **Network** tab.
3. Refresh the page (`Cmd + R`).
4. Click on the first entry in the list (usually named `index` or `dashboard`).
5. Look for **Headers** -> **Request Headers**.
6. Find the field named `cookie:`. 
7. **Copy the entire huge string of text** following the colon.

### 3. Prepare the Workspace
1. Move the downloaded `manning_links.txt` file into your OpenClaw workspace:
   ```bash
   mv ~/Downloads/manning_links.txt /Users/peter.hg/.openclaw/workspace/scripts/
   ```

### 4. Run the Downloader
1. Open your terminal and navigate to the workspace:
   ```bash
   cd /Users/peter.hg/.openclaw/workspace
   ```
2. Run the downloader script (provide a folder name and paste your cookie in quotes):
   ```bash
   ./scripts/download_manning.sh scripts/manning_links.txt My_New_Books "PASTE_YOUR_COOKIE_STRING_HERE"
   ```

---

## 🛠️ Smart Features in the Script
The `download_manning.sh` script now includes:
- ✅ **Duplicate Detection**: It checks if the Product ID is already in the folder and skips it.
- ✅ **Anti-Corruption**: It checks file sizes. If a download is too small (e.g., < 100KB), it assumes it hit a login wall, deletes the file, and stops to save your bandwidth.
- ✅ **Polite Speed**: It waits 4 seconds between files to avoid IP blocks.

---

## 🛠️ Troubleshooting

- **"Downloaded file is too small"**: Your session cookie has likely expired. Log out of Manning, log back in, and grab a fresh cookie string from the Network tab.
- **Wrong File Types**: The JavaScript code above is filtered for `PDF`. For other formats, change `downloadFormat=PDF` to `downloadFormat=EPUB` or `downloadFormat=KINDLE`.
- **IP Block**: If the site stops responding, wait 15-30 minutes or switch to a VPN/Hotspot.

---
*Created by Fred 🦀 - Updated Feb 2026*
