---
name: npm-package-publishing
description: Standard Operating Procedure for packaging, validating, and publishing NPM libraries via GitHub Actions CI/CD and Android Termux PTY automation with 2FA handling.
---

# NPM Package Publishing Standard Operating Procedure

Use this skill when preparing, validating, versioning, or publishing NPM packages from Android Termux or GitHub Actions CI/CD pipelines.

---

## 1. Pre-Publish Validation Gate

Before publishing or tagging a release:

1. **Verify Clean Syntax & Integrity**:
   ```bash
   python ~/.gemini/config/skills/qa-analyzer/scripts/analyzer.py <project_dir>
   npm test
   ```
2. **Audit Tarball Contents & Dry Run**:
   Ensure `.npmignore` excludes development artifacts (`bench*.js`, `test/`, `.jsagent/`, `.env`, markdown scratchpads):
   ```bash
   npm publish --dry-run
   ```
   Inspect the emitted package size, file count, and tarball contents.

---

## 2. Authentication & 2FA Matrix

| Auth Method | Suitable Environment | 2FA Handling | Configuration Requirement |
|---|---|---|---|
| **Automation Token** | GitHub Actions CI/CD | Bypasses 2FA prompts | npmjs.com ➔ Settings ➔ Tokens ➔ Classic Token ➔ Type: **Automation** |
| **Standard Publish Token** | Headless CI | ❌ Fails with `EOTP` | Requires interactive OTP; not usable in non-interactive CI |
| **Direct Browser Web Auth** | Android Termux Terminal | Interactive approval | Requires a **PTY** (not raw pipe) to capture URL and stream input |
| **Authenticator OTP Flag** | Direct Shell Command | Manual 6-digit code | `npm publish --access public --otp=123456` |

> [!IMPORTANT]
> If a package has **"Require two-factor authentication to publish"** checked in its package settings (`npmjs.com/package/<pkg>/access`), even Automation tokens will fail in CI unless that setting is unchecked.

---

## 3. Automated GitHub Actions CI Workflow

Create `.github/workflows/npm-publish.yml` triggered on version tags:

```yaml
name: Publish to NPM

on:
  push:
    tags:
      - 'v*.*.*'

jobs:
  build-and-publish:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write # Required for NPM provenance

    steps:
      - name: Checkout Code
        uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '20.x'
          registry-url: 'https://registry.npmjs.org'

      - name: Publish to NPM
        run: npm publish --provenance --access public
        env:
          NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

---

## 4. Android Termux PTY Web-Auth Automation

Modern `npm login` and `npm publish` require a TTY to render the web authorization prompt. When executing via background tools, use this native Python PTY runner to capture the URL, copy it to the Android clipboard, and launch the browser:

```python
import pty, os, subprocess, select, re

master, slave = pty.openpty()
proc = subprocess.Popen(
    ['npm', 'publish', '--access', 'public'],
    cwd=os.getcwd(),
    stdin=slave,
    stdout=slave,
    stderr=slave,
    close_fds=True
)
os.close(slave)

buffer = ''
url_found = None

while True:
    r, _, _ = select.select([master], [], [], 3)
    if not r:
        if proc.poll() is not None:
            break
        continue
    try:
        data = os.read(master, 1024)
        if not data:
            break
        text = data.decode('utf-8', errors='ignore')
        buffer += text
        print(text, end='', flush=True)

        m = re.search(r'(https://www\.npmjs\.com/(?:auth/cli|login\?next=/login/cli)/[a-zA-Z0-9_?=-]+)', buffer)
        if m and not url_found:
            url_found = m.group(1)
            subprocess.run(['termux-clipboard-set'], input=url_found, text=True)
            subprocess.run(['termux-open-url', url_found])
            os.write(master, b'\n') # Send Enter to begin polling
    except OSError:
        break

os.close(master)
```
