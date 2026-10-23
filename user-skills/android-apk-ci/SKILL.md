---
name: android-apk-ci
description: Standard Operating Procedure for bootstrapping Gradle Wrapper and creating automated GitHub Actions CI/CD workflows to build and publish Android APK artifacts.
---

# Android APK CI/CD Workflow & Gradle Wrapper Bootstrapping

Use this skill whenever an Android application needs an automated APK compilation pipeline, GitHub Actions workflow, or Gradle wrapper setup in Termux or sandboxed environments.

---

## 1. Inspection & Compatibility Mapping

Before creating the workflow, determine the Android Gradle Plugin (AGP) version and Java target:

1. **Extract AGP & Kotlin Versions**:
   Check `gradle/libs.versions.toml` or `build.gradle.kts`:
   - `agp` (e.g., `8.7.3`)
   - `kotlin` (e.g., `2.1.0`)
   - `jvmTarget` / `sourceCompatibility` (typically `JavaVersion.VERSION_17`)

2. **Map AGP to Required Gradle Distribution**:
   | AGP Version | Compatible Gradle Version | Distribution URL |
   |---|---|---|
   | **8.7.x** | Gradle 8.9 – 8.11 | `https\://services.gradle.org/distributions/gradle-8.9-bin.zip` |
   | **8.5.x** | Gradle 8.7 | `https\://services.gradle.org/distributions/gradle-8.7-bin.zip` |
   | **8.2.x – 8.4.x** | Gradle 8.2 – 8.6 | `https\://services.gradle.org/distributions/gradle-8.2-bin.zip` |

---

## 2. Gradle Wrapper Bootstrapping

In offline or sandboxed environments where running `gradle wrapper` is unavailable:

1. **Locate or Copy Wrapper Binary**:
   Copy `gradlew` and `gradle-wrapper.jar` from a known working workspace project (e.g. `polymath-filesystem`):
   ```bash
   cp <source_project>/gradlew ./gradlew && chmod +x ./gradlew
   mkdir -p gradle/wrapper
   cp <source_project>/gradle/wrapper/gradle-wrapper.jar gradle/wrapper/
   ```

2. **Configure `gradle-wrapper.properties`**:
   Write `gradle/wrapper/gradle-wrapper.properties`:
   ```properties
   distributionBase=GRADLE_USER_HOME
   distributionPath=wrapper/dists
   distributionUrl=https\://services.gradle.org/distributions/gradle-8.9-bin.zip
   networkTimeout=10000
   validateDistributionUrl=true
   zipStoreBase=GRADLE_USER_HOME
   zipStorePath=wrapper/dists
   ```

3. **Verify Compiler Prerequisites**:
   If Room KSP schema export is configured in `app/build.gradle.kts`:
   ```bash
   mkdir -p app/schemas && touch app/schemas/.gitkeep
   ```

---

## 3. GitHub Actions APK Build Workflow

Create `.github/workflows/build_apk.yml`:

```yaml
name: Build Android APK

on:
  push:
    branches: [ main, master ]
  pull_request:
    branches: [ main, master ]
  workflow_dispatch:

permissions:
  contents: read

jobs:
  build-apk:
    name: Assemble Android APK
    runs-on: ubuntu-latest
    timeout-minutes: 30

    steps:
      - name: Checkout Source Code
        uses: actions/checkout@v4

      - name: Set up Java Development Kit (JDK 17)
        uses: actions/setup-java@v4
        with:
          java-version: '17'
          distribution: 'temurin'
          cache: gradle

      - name: Grant Execute Permission to Gradle Wrapper
        run: chmod +x gradlew

      - name: Assemble Debug APK with Gradle
        run: ./gradlew assembleDebug --stacktrace --no-daemon

      - name: Verify Debug APK Output
        run: |
          echo "Listing generated APK artifacts:"
          ls -la app/build/outputs/apk/debug/

      - name: Upload Debug APK Artifact
        uses: actions/upload-artifact@v4
        with:
          name: <ProjectName>-Debug-APK
          path: app/build/outputs/apk/debug/*.apk
          if-no-files-found: error
          retention-days: 14
```

---

## 4. Verification Checklist

1. Verify `gradlew` has executable bit (`chmod +x gradlew`).
2. Verify `gradle/wrapper/gradle-wrapper.properties` matches the AGP version.
3. Verify `.github/workflows/build_apk.yml` triggers on `push`, `pull_request`, and `workflow_dispatch`.
4. Run Universal QA Analyzer across the project to ensure clean syntax.
5. Commit wrapper and workflow together in git.
