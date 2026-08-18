# `gradle-wrapper.jar` is NOT committed

For licensing / size reasons, `gradle-wrapper.jar` (≈ 60 KB) is not checked
into the repository. Generating a fresh Android Studio / Gradle project will
create it automatically. If you have Android Studio installed:

1. Open `android/` in Android Studio.
2. The IDE prompts: *"Gradle wrapper not found, create a default?"* → click **OK**.
3. The IDE downloads `gradle-wrapper.jar` and writes `.gradle/` files.

Alternatively, generate the wrapper manually from a system that has Gradle ≥ 7.5:

```bash
cd android/
gradle wrapper --gradle-version 7.5 --distribution-type bin
```

This produces:

```
gradle/wrapper/gradle-wrapper.jar   ← 60 KB
gradle/wrapper/gradle-wrapper.properties   ← already present
```

---

## Why is it excluded?

- It's a binary built from Gradle's upstream.
- All it does is *download* `gradle-7.5-bin.zip` from `services.gradle.org`.
- Re-including the binary in every Android repo is unnecessary boilerplate.

If your fork REALLY needs the binary committed, drop it at:
`android/gradle/wrapper/gradle-wrapper.jar`
from any standard Android Studio installation.
