package com.core.presentation.architecture

import androidx.compose.runtime.Composable
import com.core.presentation.architecture.model.Declarations
import com.core.presentation.architecture.model.Layers
import com.core.presentation.architecture.model.Scopes
import com.core.presentation.architecture.utils.assumeFeaturePresentationSourcesExist
import com.core.presentation.architecture.utils.featureNameFor
import com.lemonappdev.konsist.api.architecture.KoArchitectureCreator.assertArchitecture
import com.lemonappdev.konsist.api.architecture.Layer
import com.lemonappdev.konsist.api.verify.assertTrue
import dagger.Module
import dagger.hilt.InstallIn
import kotlinx.serialization.Serializable
import org.junit.Test

class FeaturePresentationArchitectureTest {

    @Test
    fun featurePresentationModulesDependOnlyOnAllowedLayers() {
        assumeFeaturePresentationSourcesExist()

        Scopes.featurePresentationScope.assertArchitecture {
            val corePresentation = Layer(
                name = "Core presentation",
                rootPackage = "com.core.presentation..",
                optional = true
            )

            val commonDestinations = Layer(
                name = "Common navigation destinations",
                rootPackage = "com.common.navigation.destination..",
                optional = true
            )

            val commonNavigationOther = Layer(
                name = "Other common navigation",
                rootPackage = "com.common.navigation..",
                optional = true
            )

            val application = Layer(
                name = "Application",
                rootPackage = "com.baseapplication..",
                optional = true
            )

            val coreDataOther = Layer(
                name = "Other core data",
                rootPackage = "com.core.data..",
                optional = true
            )

            val coreDataAnalytics = Layer(
                name = "Core data analytics",
                rootPackage = "com.core.data.analytics..",
                optional = true
            )

            val coreDataNetworkModel = Layer(
                name = "Core data network model",
                rootPackage = "com.core.data.network.model..",
                optional = true
            )

            val coreDataNetworkUtils = Layer(
                name = "Core data network utilities",
                rootPackage = "com.core.data.network.utils..",
                optional = true
            )

            corePresentation.include()
            commonNavigationOther.include()
            application.include()
            coreDataOther.include()
            coreDataAnalytics.include()
            coreDataNetworkModel.include()
            coreDataNetworkUtils.include()
            Layers.featureDataOtherLayers.values.forEach { it.include() }

            val presentationFeatures = Scopes.featurePresentationModules
            val dataOnlyFeatures = Scopes.featureDataModules - presentationFeatures
            dataOnlyFeatures.forEach { feature ->
                Layers.featureDataManagerLayers.getValue(feature).include()
                Layers.featureDataModelLayers.getValue(feature).include()
            }

            Layers.featurePresentationLayers.forEach { (feature, presentationLayer) ->
                presentationLayer.dependsOn(
                    corePresentation,
                    commonDestinations,
                    coreDataAnalytics,
                    coreDataNetworkModel,
                    coreDataNetworkUtils,
                    Layers.featureDataManagerLayers.getValue(feature),
                    Layers.featureDataModelLayers.getValue(feature)
                )
            }
        }
    }

    @Test
    fun viewModelFolderDeclarationsResideInViewModelPackage() {
        assumeFeaturePresentationSourcesExist()

        Declarations.contracts.assertTrue {
            it.residesInPackage(name = "..presentation.viewModel") && it.hasInternalModifier
        }
        Declarations.viewModels.assertTrue {
            it.residesInPackage(name = "..presentation.viewModel") && it.hasInternalModifier
        }
    }

    @Test
    fun modelUiDeclarationsResideInModelUiPackage() {
        assumeFeaturePresentationSourcesExist()

        Declarations.uiModels.assertTrue {
            it.residesInPackage(name = "..presentation.model.ui") && it.hasInternalModifier
        }
    }

    @Test
    fun navigationFolderDeclarationsResideInNavigationPackage() {
        assumeFeaturePresentationSourcesExist()

        Declarations.navigationEntries.assertTrue {
            it.residesInPackage(name = "..presentation.navigation") && it.hasInternalModifier
        }
        Declarations.navigationGraphs.assertTrue {
            it.residesInPackage(name = "..presentation.navigation") && it.hasInternalModifier
        }
    }

    @Test
    fun navigationModuleResidesInDiPackageAndIsAnInternalClass() {
        assumeFeaturePresentationSourcesExist()

        Declarations.navigationModules.assertTrue {
            it.residesInPackage(name = "..presentation.di") &&
                it.hasAnnotationOf(Module::class) &&
                it.hasAnnotationOf(InstallIn::class) &&
                it.hasInternalModifier
        }
        check(Declarations.navigationModuleObjects.isEmpty()) {
            "Feature navigation modules must be classes."
        }
    }

    @Test
    fun viewDeclarationsResideInViewPackages() {
        assumeFeaturePresentationSourcesExist()

        Declarations.screens.assertTrue {
            it.residesInPackage(name = "..presentation.view") &&
                it.hasAnnotationOf(Composable::class) &&
                it.hasInternalModifier
        }
        Declarations.viewComponentFiles.assertTrue {
            it.hasPackage("..presentation.view.components..")
        }
    }

    @Test
    fun analyticsDeclarationsResideInTheirRolePackages() {
        assumeFeaturePresentationSourcesExist()

        Declarations.analyticsFacades.assertTrue {
            it.residesInPackage(name = "..presentation.analytics") && it.hasInternalModifier
        }
        check(Declarations.analyticsFacadeObjects.isEmpty()) {
            "The feature analytics facade must be a class, not an object."
        }
        Declarations.analyticsEvents.assertTrue {
            it.residesInPackage(name = "..presentation.analytics.events") && it.hasInternalModifier
        }
        Declarations.analyticsViews.assertTrue {
            it.residesInPackage(name = "..presentation.analytics.views") && it.hasInternalModifier
        }
    }

    @Test
    fun commonNavigationDestinationsArePublicAndSerializable() {
        assumeFeaturePresentationSourcesExist()

        Declarations.navigationDestinations.assertTrue {
            it.residesInPackage(name = "com.common.navigation.destination..") &&
                it.hasPublicOrDefaultModifier &&
                it.hasAnnotationOf(Serializable::class)
        }
    }

    @Test
    fun featurePresentationDeclarationsAreInternal() {
        assumeFeaturePresentationSourcesExist()

        val scope = Scopes.featurePresentationScope
        scope.classesAndInterfacesAndObjects()
            .filter { it.isTopLevel }
            .assertTrue { it.hasInternalModifier }
        scope.functions()
            .filter { it.isTopLevel }
            .assertTrue { it.hasInternalModifier }
        scope.properties()
            .filter { it.isTopLevel }
            .assertTrue { it.hasInternalModifier }
    }

    @Test
    fun presentationImportsRespectL1AndAnalyticsBoundaries() {
        assumeFeaturePresentationSourcesExist()

        val violations = mutableListOf<String>()
        Scopes.featurePresentationScope.files.forEach { file ->
            val feature = file.featureNameFor(moduleName = "presentation") ?: return@forEach
            val packageName = file.packagee?.name.orEmpty()
            val inAnalytics = packageName == "com.$feature.presentation.analytics" ||
                packageName.startsWith("com.$feature.presentation.analytics.")
            val inViewModel = packageName == "com.$feature.presentation.viewModel" ||
                packageName.startsWith("com.$feature.presentation.viewModel.")

            file.imports.forEach { imported ->
                val name = imported.name
                val segments = name.split('.')
                val importedFeature = segments.getOrNull(1)
                val dataIndex = segments.indexOf("data")
                val dataArea = segments.getOrNull(dataIndex + 1)
                val importsDisallowedDataArea =
                    segments.firstOrNull() == "com" &&
                        dataIndex == 2 &&
                        importedFeature == feature &&
                        (dataArea == "api" || dataArea == "di" || dataArea == "repository")
                val importsManagerImplementation = segments.any { it.endsWith("ManagerImpl") }
                val importsDto = name.contains(".data.model.dto")
                val importsOtherFeature =
                    segments.firstOrNull() == "com" &&
                        importedFeature != null &&
                        importedFeature != feature &&
                        (segments.getOrNull(2) == "data" || segments.getOrNull(2) == "presentation")
                val importsRestrictedCoreData =
                    name.startsWith("com.core.data.") &&
                        !name.startsWith("com.core.data.analytics.") &&
                        !name.startsWith("com.core.data.network.model.") &&
                        !name.startsWith("com.core.data.network.utils.")
                val importsAnalyticsOutsideAnalytics =
                    name.startsWith("com.core.data.analytics.") && !inAnalytics
                val importsViewModelAnalyticsDetails = inViewModel && (
                    name.contains(".presentation.analytics.events.") ||
                        name.contains(".presentation.analytics.views.") ||
                        name.endsWith("IAnalyticsManager") ||
                        name.endsWith("AnalyticsFramework") ||
                        name.endsWith("BaseFirebaseTrackEvent") ||
                        name.endsWith("BaseFirebaseTrackView")
                    )
                val importsForbiddenNavigation =
                    name.startsWith("com.core.presentation.navigation.") ||
                        name.startsWith("androidx.navigation.compose.") ||
                        name.startsWith("androidx.navigation.ui.") ||
                        (name.startsWith("com.common.navigation.") &&
                            !name.startsWith("com.common.navigation.destination."))

                if (importsDisallowedDataArea || importsManagerImplementation || importsDto ||
                    importsOtherFeature || importsRestrictedCoreData || importsAnalyticsOutsideAnalytics ||
                    importsViewModelAnalyticsDetails || importsForbiddenNavigation
                ) {
                    violations += "${file.path}: forbidden import $name"
                }
            }
        }

        check(violations.isEmpty()) {
            "Feature presentation imports violate L-1/navigation/analytics boundaries:\n" +
                violations.joinToString("\n")
        }
    }
}
