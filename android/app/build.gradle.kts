plugins { id("com.android.application") version "9.5.3" }

val arm64Only = providers.gradleProperty("sporaArm64").orNull == "true"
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
        versionCode = 5
        versionName = "1.4"
        if (arm64Only) ndk { abiFilters += "arm64-v8a" }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    androidResources { noCompress += "mp3" }
    sourceSets["main"].assets.directories.add(offlineAssets.get().asFile.path)
}

dependencies {
    implementation("androidx.activity:activity:1.13.0")
    implementation("androidx.camera:camera-camera2:1.7.0")
    implementation("androidx.camera:camera-lifecycle:1.7.0")
    implementation("androidx.camera:camera-view:1.7.0")
    implementation("com.microsoft.onnxruntime:onnxruntime-android:1.23.2")
}

tasks.named("preBuild") { dependsOn(copyOfflineAssets) }
