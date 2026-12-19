package com.core.data.architecture.model

import com.core.data.architecture.utils.featureNameFor
import com.lemonappdev.konsist.api.Konsist
import com.lemonappdev.konsist.api.architecture.Layer

internal object Layers {
    val featureDataLayers by lazy {
        Scopes.featureDataModules
            .sorted()
            .map { feature ->
                Layer(
                    name = "Feature $feature data",
                    rootPackage = "com.$feature.data.."
                )
            }
    }

    val featurePresentationLayers by lazy {
        Konsist.scopeFromProduction().files
            .mapNotNull {
                it.featureNameFor(
                    moduleName = "presentation"
                )
            }
            .distinct()
            .sorted()
            .map { feature ->
                Layer(
                    name = "Feature $feature presentation",
                    rootPackage = "com.$feature.presentation..",
                    optional = true
                )
            }
    }
}