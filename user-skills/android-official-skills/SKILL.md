---
name: android-official-skills
description: Master router and index for Google's 30 official Android development skills covering Jetpack Compose, AGP 9 upgrade, CameraX, LiteRT runtime, Android CLI, Permissions & Security, Navigation3, Edge-to-edge, R8 analyzer, and Play Store policies. Use when working on official Android standards, Google Play SDKs, or on-device AI integration.
compatibility: JDK 17+, Android Studio, Termux Android SDK, aarch64.
license: Apache-2.0
metadata:
  author: Google LLC / Android Team
  version: "1.0.15"
  tags: android, compose, agp, camerax, litert, navigation, play, security, cli
---

# Google Official Android Skills Suite

Comprehensive index of official, AI-optimized Android skills developed by the Google Android team.

## Official Skills Directory

| Skill Name | Capability & Use Case | Reference |
|---|---|---|
| `adaptive` | Instructions to make or update an app's UI so that it adapts to different Android devices including phones, tablets, fol... | [adaptive](../adaptive/SKILL.md) |
| `agp-9-upgrade` | Upgrades, or migrates, an Android project to use Android Gradle Plugin (AGP) version 9. Do not use this skill for migrat... | [agp-9-upgrade](../agp-9-upgrade/SKILL.md) |
| `android-cli` | Provides instructions for installing and using the `android` CLI. The `android` command-line tool is a critical tool for... | [android-cli](../android-cli/SKILL.md) |
| `android-for-cars-parked-apps` | Adapt existing Android video streaming apps, games, and web browsers to run as parked apps on Android Auto and Android A... | [android-for-cars-parked-apps](../android-for-cars-parked-apps/SKILL.md) |
| `android-intent-security` | Best practices for Android Intent security. Use this skill when auditing component configurations in AndroidManifest.xml... | [android-intent-security](../android-intent-security/SKILL.md) |
| `android-permissions-security` | Audits, detects gaps, and remediates Android permissions and IPC component security vulnerabilities. Use when reviewing ... | [android-permissions-security](../android-permissions-security/SKILL.md) |
| `android-profiler` | 'Records and analyzes Android performance data and diagnoses performance bottlenecks across user apps, system apps, and ... | [android-profiler](../android-profiler/SKILL.md) |
| `appfunctions` | Analyzes Android apps to identify key user workflows for AppFunctions such as creating a note, playing media, or sending... | [appfunctions](../appfunctions/SKILL.md) |
| `camerax` | Provide technical guidance for Android camera development with CameraX. Use when implementing camera features, handling ... | [camerax](../camerax/SKILL.md) |
| `display-glasses-with-jetpack-compose-glimmer` | Provides guidelines for developing projected Android XR apps for display glasses using the Jetpack Compose Glimmer UI to... | [display-glasses-with-jetpack-compose-glimmer](../display-glasses-with-jetpack-compose-glimmer/SKILL.md) |
| `edge-to-edge` | Use this skill to migrate your Jetpack Compose app to add adaptive edge-to-edge support and troubleshoot common issues. ... | [edge-to-edge](../edge-to-edge/SKILL.md) |
| `engage-sdk-integration` | Helps developers integrate, debug, and resolve Play Engage SDK implementation issues. Use when adding Engage SDK support... | [engage-sdk-integration](../engage-sdk-integration/SKILL.md) |
| `glance-canonical-layouts` | Use this skill to create home screen widgets using Jetpack Glance Canonical Layouts from the Android Platform Samples pr... | [glance-canonical-layouts](../glance-canonical-layouts/SKILL.md) |
| `jetpack-compose-performance` | Diagnose and optimize Android Jetpack Compose UI code. Use this skill when analyzing performance bottlenecks of existing... | [jetpack-compose-performance](../jetpack-compose-performance/SKILL.md) |
| `leanback-to-compose-tv-migration` | Provides instructions and architectural patterns for migrating Android TV applications from legacy Leanback UI Toolkit, ... | [leanback-to-compose-tv-migration](../leanback-to-compose-tv-migration/SKILL.md) |
| `litert-runtime` | Configures and implements LiteRT (.tflite) on-device inference on Android in Kotlin using the CompiledModel API on CPU a... | [litert-runtime](../litert-runtime/SKILL.md) |
| `media3-cast-integration` | Implements Google Cast support in Android apps using Jetpack Media3. Handles adding build dependencies, updating manifes... | [media3-cast-integration](../media3-cast-integration/SKILL.md) |
| `migrate-xml-views-to-jetpack-compose` | Provides a structured workflow for migrating an Android XML View to Jetpack Compose. This skill details the step-by-step... | [migrate-xml-views-to-jetpack-compose](../migrate-xml-views-to-jetpack-compose/SKILL.md) |
| `ml-kit-genai-prompt-api` | Analyzes Android codebases to implement ML Kit GenAI Prompt API. Use this skill to send natural language requests on-dev... | [ml-kit-genai-prompt-api](../ml-kit-genai-prompt-api/SKILL.md) |
| `navigation-3` | Learn how to install and migrate to Jetpack Navigation 3, and how to implement features and patterns such as deep links,... | [navigation-3](../navigation-3/SKILL.md) |
| `navigation-event` | Intercept back gestures and run Predictive Back animations using the NavigationEvent (androidx.navigationevent) library ... | [navigation-event](../navigation-event/SKILL.md) |
| `play-billing-library-version-upgrade` | Use this skill when upgrading or migrating an Android project from any legacy Google Play Billing Library (PBL) version ... | [play-billing-library-version-upgrade](../play-billing-library-version-upgrade/SKILL.md) |
| `play-policy-insights` | Automated auditor designed to verify Android applications against Google Play Policy domains. It cross-references static... | [play-policy-insights](../play-policy-insights/SKILL.md) |
| `r8-analyzer` | Analyzes Android build files and R8 keep rules to identify redundancies, broad package-wide rules, and rules that subsum... | [r8-analyzer](../r8-analyzer/SKILL.md) |
| `restore-credentials` | Provides knowledge and workflows to implement Android's Restore Credentials feature using the androidx.credentials libra... | [restore-credentials](../restore-credentials/SKILL.md) |
| `styles` | Use this skill to integrate the Jetpack Compose Styles API into an Android project. This skill guides you through upgrad... | [styles](../styles/SKILL.md) |
| `testing-setup` | Analyze and create a testing strategy for Android apps - install testing libraries, set up test infrastructure, create h... | [testing-setup](../testing-setup/SKILL.md) |
| `verified-email` | Provides a complete workflow for implementing verified email retrieval on Android Credential Manager API. Use this skill... | [verified-email](../verified-email/SKILL.md) |
| `wear-compose-m3` | Guidance for Wear OS Compose Material3 (Wear Compose Material 3 / Wear Compose Material3) watch and wearable apps. Cover... | [wear-compose-m3](../wear-compose-m3/SKILL.md) |
| `wear-widgets` | Create, migrate, update, and verify Wear OS widgets using Glance Wear and Remote Compose in an Android project. Use this... | [wear-widgets](../wear-widgets/SKILL.md) |

## Quick Command & CLI Workflow
- Use `android-cli` for creating projects, running apps, SDK component management, and AVD inspection.
- Use `android-permissions-security` for runtime permission requests and API 37 location/photo picker requirements.
- Use `jetpack-compose-performance` for analyzing recompositions, stability, and UI jank.
- Use `edge-to-edge` for API 35+ edge-to-edge system bar compliance.
- Use `litert-runtime` for on-device machine learning inference (Mali-G610 GPU / LiteRT-LM).
