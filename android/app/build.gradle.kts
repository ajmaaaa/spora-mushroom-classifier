plugins { id("com.android.application") version "9.5.3" }

val offlineAssets = layout.buildDirectory.dir("generated/offlineAssets")
val copyOfflineAssets = tasks.register<Sync>("copyOfflineAssets") {
    from(rootProject.layout.projectDirectory.dir("../shared")) { into("shared") }
    into(offlineAssets)
}

android {
    namespace = "com.spora.app"
    compileSdk { version = release(37) { minorApiLevel = 1 } }
    defaultConfig {
        applicationId = "com.spora.app"
        minSdk = 26
        targetSdk = 36
        versionCode = 1
        versionName = "1.0"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    androidResources { noCompress += "mp3" }
    sourceSets["main"].assets.directories.add(offlineAssets.get().asFile.path)
}

tasks.named("preBuild") { dependsOn(copyOfflineAssets) }
