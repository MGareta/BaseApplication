package com.core.presentation.architecture.model

import com.core.presentation.architecture.utils.featureNameFor
import com.lemonappdev.konsist.api.Konsist

internal object Scopes {

    val featurePresentationScope by lazy {
        Konsist.scopeFromProduction().slice { file ->
            file.featureNameFor(moduleName = "presentation") != null
        }
    }

    val featurePresentationModules by lazy {
        Konsist.scopeFromProduction().files
            .mapNotNull { it.featureNameFor(moduleName = "presentation") }
            .toSet()
    }

    val featureDataModules by lazy {
        Konsist.scopeFromProduction().files
            .mapNotNull { it.featureNameFor(moduleName = "data") }
            .toSet()
    }

    val featureNames by lazy {
        featurePresentationModules + featureDataModules
    }
}
