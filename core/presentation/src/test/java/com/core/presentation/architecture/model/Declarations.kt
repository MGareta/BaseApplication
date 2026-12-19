package com.core.presentation.architecture.model

import com.lemonappdev.konsist.api.Konsist
import com.lemonappdev.konsist.api.ext.list.withNameEndingWith

internal object Declarations {

    val contracts by lazy {
        Scopes.featurePresentationScope.classes().withNameEndingWith(suffix = "Contract")
    }

    val viewModels by lazy {
        Scopes.featurePresentationScope.classes().withNameEndingWith(suffix = "ViewModel")
    }

    val uiModels by lazy {
        Scopes.featurePresentationScope.classes().withNameEndingWith(suffix = "UiModel")
    }

    val navigationEntries by lazy {
        Scopes.featurePresentationScope.classes().withNameEndingWith(suffix = "Entry")
    }

    val navigationGraphs by lazy {
        Scopes.featurePresentationScope.classes().withNameEndingWith(suffix = "NavGraph")
    }

    val navigationModules by lazy {
        Scopes.featurePresentationScope.classes().withNameEndingWith(suffix = "NavigationModule")
    }

    val navigationModuleObjects by lazy {
        Scopes.featurePresentationScope.objects().withNameEndingWith(suffix = "NavigationModule")
    }

    val navigationDestinations by lazy {
        Konsist.scopeFromProduction(moduleName = ":common:navigation")
            .classesAndObjects()
            .withNameEndingWith(suffix = "ScreenNavDestination")
    }

    val screens by lazy {
        Scopes.featurePresentationScope.functions().withNameEndingWith(suffix = "Screen")
    }

    val viewComponentFiles by lazy {
        Scopes.featurePresentationScope.files.filter { file ->
            file.path.replace('\\', '/').contains("/presentation/view/components/")
        }
    }

    val analyticsFacades by lazy {
        Scopes.featurePresentationScope.classes().withNameEndingWith(suffix = "Analytics")
    }

    val analyticsFacadeObjects by lazy {
        Scopes.featurePresentationScope.objects().withNameEndingWith(suffix = "Analytics")
    }

    val analyticsEvents by lazy {
        Scopes.featurePresentationScope.classes().withNameEndingWith(suffix = "Event")
    }

    val analyticsViews by lazy {
        Scopes.featurePresentationScope.classes().withNameEndingWith(suffix = "View")
    }
}
