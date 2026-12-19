package com.core.data.architecture

import com.core.data.architecture.model.Declarations
import com.core.data.architecture.model.Layers
import com.core.data.architecture.model.Scopes
import com.core.data.architecture.utils.assumeFeatureDataSourcesExist
import com.core.data.architecture.utils.featureNameFor
import com.core.data.architecture.utils.isInstalledInSingletonComponent
import com.core.data.architecture.utils.toFeatureTypeName
import com.lemonappdev.konsist.api.architecture.KoArchitectureCreator.assertArchitecture
import com.lemonappdev.konsist.api.architecture.Layer
import com.lemonappdev.konsist.api.ext.list.functions
import com.lemonappdev.konsist.api.ext.list.withAllAnnotationsNamed
import com.lemonappdev.konsist.api.ext.list.withAllAnnotationsOf
import com.lemonappdev.konsist.api.verify.assertFalse
import com.lemonappdev.konsist.api.verify.assertTrue
import dagger.Module
import dagger.Provides
import kotlinx.serialization.Serializable
import org.junit.Test
import javax.inject.Singleton

class FeatureDataArchitectureTest {

    @Test
    fun featureDataModulesDependOnlyOnCoreData() {
        assumeFeatureDataSourcesExist()

        Scopes.featureDataScope.assertArchitecture {
            val coreData = Layer(
                name = "Core data",
                rootPackage = "com.core.data..",
                optional = true
            )
            val corePresentation = Layer(
                name = "Core presentation",
                rootPackage = "com.core.presentation..",
                optional = true
            )
            val commonNavigation = Layer(
                name = "Common navigation",
                rootPackage = "com.common.navigation..",
                optional = true
            )
            val app = Layer(
                name = "Application",
                rootPackage = "com.baseapplication..",
                optional = true
            )

            coreData.include()
            corePresentation.include()
            commonNavigation.include()
            app.include()

            Layers.featurePresentationLayers
                .forEach {
                    it.include()
                }

            Layers.featureDataLayers
                .forEach {
                    it.dependsOn(
                        layer = coreData
                    )
                }
        }
    }

    @Test
    fun apiServicesResideInApiPackage() {
        assumeFeatureDataSourcesExist()

        val apiServices = Declarations.apiServices
        apiServices.assertTrue {
            it.residesInPackage(
                name = "..data.api"
            ) && it.hasInternalModifier
        }

        apiServices.assertTrue {
            it.functions().isNotEmpty()
        }

        apiServices.functions()
            .assertTrue {
                it.hasSuspendModifier && it.returnType?.name == "ApiResult"
            }
    }

    @Test
    fun dtoClassesResideInDtoPackage() {
        assumeFeatureDataSourcesExist()

        Declarations.dtoClasses
            .assertTrue { dto ->
                dto.residesInPackage(name = "..data.model.dto") &&
                        dto.hasInternalModifier &&
                        dto.hasAnnotationOf(name = Serializable::class) &&
                        (dto.name.endsWith("RequestDto") || dto.name.endsWith("ResponseDto"))
        }
    }

    @Test
    fun managerDeclarationsResideInManagerPackage() {
        assumeFeatureDataSourcesExist()

        val managerInterfaces = Declarations.managerInterfaces
        managerInterfaces.assertTrue {
            it.residesInPackage(
                name = "..data.manager"
            ) && it.hasPublicOrDefaultModifier
        }

        managerInterfaces.assertTrue { manager ->
            manager.containingFile
                .imports
                .none { import ->
                    import.name.contains(
                        other = ".data.model.dto"
                    )
                }
        }

        managerInterfaces.functions()
            .assertTrue {
                it.returnType?.name == "ApiResult"
            }

        Declarations.managerImplementations
            .assertTrue {
                it.residesInPackage(
                    name = "..data.manager"
                ) && it.hasInternalModifier
            }
    }

    @Test
    fun appFacingModelsResideInModelPackageAndHaveExpectedVisibility() {
        assumeFeatureDataSourcesExist()

        Declarations.appFacingModelClasses.assertTrue {
            it.residesInPackage(name = "..data.model..") &&
                !it.residesInPackage(name = "..data.model.dto..")
        }
    }

    @Test
    fun appFacingModelsArePublicAndOtherDataClassesAreInternal() {
        assumeFeatureDataSourcesExist()

        val appFacingModels = Declarations.appFacingModelClasses
        appFacingModels.assertTrue { it.hasPublicOrDefaultModifier }

        Scopes.featureDataScope.classes()
            .filterNot { it in appFacingModels }
            .assertTrue { it.hasInternalModifier }

        Scopes.featureDataScope.interfaces()
            .filterNot { it in Declarations.managerInterfaces }
            .assertTrue { it.hasInternalModifier }

        Scopes.featureDataScope.objects()
            .filterNot { it.name in Declarations.managerModuleNames }
            .assertTrue { it.hasInternalModifier }
    }

    @Test
    fun topLevelDataDeclarationsAreInternal() {
        assumeFeatureDataSourcesExist()

        Scopes.featureDataScope.functions()
            .filter { it.isTopLevel }
            .assertTrue { it.hasInternalModifier }

        Scopes.featureDataScope.properties()
            .filter { it.isTopLevel }
            .assertTrue { it.hasInternalModifier }

        Scopes.featureDataScope.typeAliases
            .assertTrue { it.hasInternalModifier }
    }

    @Test
    fun hiltModulesResideInDiPackage() {
        assumeFeatureDataSourcesExist()

        val hiltModuleClasses = Scopes.featureDataScope.classes()
            .withAllAnnotationsOf(Module::class)
        check(hiltModuleClasses.isEmpty()) {
            "Feature data Hilt modules must be objects."
        }

        val hiltModules = Declarations.hiltModuleObjects
        hiltModules.assertTrue {
            it.residesInPackage(name = "..data.di") && it.isInstalledInSingletonComponent()
        }

        val actualModuleNames = hiltModules.map { it.name }.toSet()
        val missingManagerModules = Declarations.managerModuleNames - actualModuleNames
        check(missingManagerModules.isEmpty()) {
            "Manager interfaces require their feature Hilt module(s): $missingManagerModules"
        }
        val missingNetworkModules = Declarations.networkModuleNames - actualModuleNames
        check(missingNetworkModules.isEmpty()) {
            "API services require their network Hilt module(s): $missingNetworkModules"
        }

        hiltModules
            .filter { it.name in Declarations.managerModuleNames }
            .assertTrue { it.hasPublicOrDefaultModifier }
        hiltModules
            .filterNot { it.name in Declarations.managerModuleNames }
            .assertTrue { it.hasInternalModifier }

        val providers = hiltModules.functions()
            .filter { it.hasAnnotationOf(Provides::class) }
        providers.assertTrue { it.hasAnnotationOf(Singleton::class) }

        hiltModules
            .filter { it.name in Declarations.managerModuleNames }
            .functions()
            .filter { it.hasAnnotationOf(Provides::class) }
            .assertTrue { it.hasInternalModifier }

        Declarations.managerInterfaces.forEach { manager ->
            val featureName = manager.featureNameFor(moduleName = "data") ?: return@forEach
            val moduleName = "${featureName.toFeatureTypeName()}Module"
            val module = hiltModules.first { it.name == moduleName }
            val providesManager = module.functions()
                .filter { it.hasAnnotationOf(Provides::class) }
                .any { it.returnType?.name == manager.name }
            check(providesManager) {
                "$moduleName must provide ${manager.name}."
            }
        }

        Declarations.apiServices.forEach { apiService ->
            val featureName = apiService.featureNameFor(moduleName = "data") ?: return@forEach
            val moduleName = "${featureName.toFeatureTypeName()}NetworkModule"
            val module = hiltModules.first { it.name == moduleName }
            val providesApiService = module.functions()
                .filter { it.hasAnnotationOf(Provides::class) }
                .any { it.returnType?.name == apiService.name }
            check(providesApiService) {
                "$moduleName must provide ${apiService.name}."
            }
        }
    }

    @Test
    fun testReplacementsAreInternalObjects() {
        assumeFeatureDataSourcesExist()

        val testInstallInObjects = Scopes.featureDataTestScope.objects()
            .withAllAnnotationsNamed("TestInstallIn")
        testInstallInObjects.assertTrue {
            it.hasInternalModifier && it.hasAnnotationOf(Module::class)
        }

        val testInstallInClasses = Scopes.featureDataTestScope.classes()
            .withAllAnnotationsNamed("TestInstallIn")
        check(testInstallInClasses.isEmpty()) {
            "@TestInstallIn replacements must be internal objects."
        }

        Scopes.featureDataTestScope.classesAndInterfacesAndObjects()
            .filter { it.residesInPackage(name = "..fake..") }
            .assertTrue { it.hasInternalModifier }

        val forbiddenTestPackages = listOf(
            "okhttp3.mockwebserver",
            "com.google.common.truth",
            "org.mockito"
        )
        Scopes.featureDataTestScope.imports.assertFalse { import ->
            forbiddenTestPackages.any { packageName ->
                import.name == packageName || import.name.startsWith("$packageName.")
            }
        }
    }
}