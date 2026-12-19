package com.core.dependencies.plugins

import com.android.build.api.dsl.LibraryExtension
import com.core.dependencies.utils.api
import com.core.dependencies.utils.configureBuildTypes
import com.core.dependencies.utils.configureDetekt
import com.core.dependencies.utils.configurePackaging
import com.core.dependencies.utils.configureTests
import com.core.dependencies.utils.coreLibs
import com.core.dependencies.utils.debugImplementation
import com.core.dependencies.utils.defaultConfiguration
import com.core.dependencies.utils.detektPlugins
import com.core.dependencies.utils.implementation
import com.core.dependencies.utils.ksp
import com.core.dependencies.utils.kspTest
import com.core.dependencies.utils.testFixturesApi
import com.core.dependencies.utils.testImplementation
import org.gradle.api.Plugin
import org.gradle.api.Project
import org.gradle.kotlin.dsl.dependencies
import org.gradle.kotlin.dsl.getByType
import org.gradle.kotlin.dsl.kotlin

class CorePresentationPlugin : Plugin<Project> {
    override fun apply(target: Project) {
        with(target) {
            val androidLibraryPlugin = coreLibs.findPlugin("android-library").get().get()
            val kotlinComposePlugin = coreLibs.findPlugin("kotlin-compose").get().get()
            val kotlinSerializablePlugin = coreLibs.findPlugin("kotlin-serializable").get().get()
            val googleKspPlugin = coreLibs.findPlugin("google-ksp").get().get()
            val googleHiltPlugin = coreLibs.findPlugin("google-hilt").get().get()
            val detektPlugin = coreLibs.findPlugin("detekt").get().get()

            val kotlinMetadataDependency = coreLibs.findLibrary("kotlin-metadata").get()
            val kotlinSerializationDependency = coreLibs.findLibrary("kotlin-serialization").get()
            val androidXComposeBomDependency = coreLibs.findLibrary("androidx-compose").get()
            val androidXComposeFoundationDependency = coreLibs.findLibrary("androidx-compose-foundation").get()
            val androidXComposePreviewDependency = coreLibs.findLibrary("androidx-compose-preview").get()
            val androidXComposePreviewDebugDependency = coreLibs.findLibrary("androidx-compose-preview-debug").get()
            val androidXMaterial3Dependency = coreLibs.findLibrary("androidx-compose-material3").get()
            val androidXLifecycleViewModelDependency = coreLibs.findLibrary("androidx-lifecycle-viewModel").get()
            val androidXNavigationDependency = coreLibs.findLibrary("androidx-navigation").get()
            val androidXNavigationHiltDependency = coreLibs.findLibrary("androidx-navigation-hilt").get()
            val androidXNavigation3RuntimeDependency = coreLibs.findLibrary("androidx-navigation3-runtime").get()
            val androidXNavigation3UiDependency = coreLibs.findLibrary("androidx-navigation3-ui").get()
            val androidXPagingDependency = coreLibs.findLibrary("androidx-paging").get()
            val androidXBrowserDependency = coreLibs.findLibrary("androidx-browser").get()
            val hiltAndroidDependency = coreLibs.findLibrary("google-hilt-android").get()
            val hiltCompilerDependency = coreLibs.findLibrary("google-hilt-compiler").get()
            val detektKtlintDependency = coreLibs.findLibrary("detekt-ktlint").get()
            val detektLibraryDependency = coreLibs.findLibrary("detekt-library").get()

            val testUnitBundle = coreLibs.findBundle("test-unit").get()
            val konsistDependency = coreLibs.findLibrary("konsist").get()

            with(pluginManager) {
                apply(androidLibraryPlugin.pluginId)
                apply(kotlinComposePlugin.pluginId)
                apply(kotlinSerializablePlugin.pluginId)
                apply(googleKspPlugin.pluginId)
                apply(googleHiltPlugin.pluginId)
                apply(detektPlugin.pluginId)
            }

            with(extensions.getByType<LibraryExtension>()) {
                defaultConfiguration(extension = this)
                configureBuildTypes()
                configurePackaging()
                configureTests()

                buildFeatures {
                    compose = true
                }
            }

            configureDetekt()

            dependencies {
                implementation(dependencyNotation = project(":core:data"))

                // Kotlin
                ksp(dependencyNotation = kotlinMetadataDependency)
                implementation(dependencyNotation = kotlin("reflect"))
                api(dependencyNotation = kotlinSerializationDependency)

                // AndroidX
                implementation(dependencyNotation = platform(androidXComposeBomDependency))
                api(dependencyNotation = androidXComposeFoundationDependency)
                api(dependencyNotation = androidXComposePreviewDependency)
                debugImplementation(dependencyNotation = androidXComposePreviewDebugDependency)
                api(dependencyNotation = androidXMaterial3Dependency)
                api(dependencyNotation = androidXLifecycleViewModelDependency)
                api(dependencyNotation = androidXNavigationDependency)
                api(dependencyNotation = androidXNavigationHiltDependency)
                api(dependencyNotation = androidXNavigation3RuntimeDependency)
                api(dependencyNotation = androidXNavigation3UiDependency)
                api(dependencyNotation = androidXPagingDependency)
                api(dependencyNotation = androidXBrowserDependency)

                // Hilt
                implementation(dependencyNotation = hiltAndroidDependency)
                ksp(dependencyNotation = hiltCompilerDependency)

                // Test
                testFixturesApi(dependencyNotation = testUnitBundle)
                testFixturesApi(dependencyNotation = project(":core:data"))
                testImplementation(dependencyNotation = konsistDependency)
                kspTest(dependencyNotation = hiltCompilerDependency)

                // Detekt
                detektPlugins(dependencyNotation = detektKtlintDependency)
                detektPlugins(dependencyNotation = detektLibraryDependency)
            }
        }
    }
}
