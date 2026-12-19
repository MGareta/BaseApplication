package com.core.presentation.architecture.model

import com.lemonappdev.konsist.api.architecture.Layer

internal object Layers {
    val featurePresentationLayers by lazy {
        Scopes.featurePresentationModules
            .sorted()
            .associateWith { feature ->
                Layer(
                    name = "Feature $feature presentation",
                    rootPackage = "com.$feature.presentation.."
                )
            }
    }

    val featureDataManagerLayers by lazy {
        Scopes.featureNames.associateWith { feature ->
            Layer(
                name = "Feature $feature data manager",
                rootPackage = "com.$feature.data.manager..",
                optional = true
            )
        }
    }

    val featureDataModelLayers by lazy {
        Scopes.featureNames.associateWith { feature ->
            Layer(
                name = "Feature $feature data model",
                rootPackage = "com.$feature.data.model..",
                optional = true
            )
        }
    }

    val featureDataOtherLayers by lazy {
        Scopes.featureNames.associateWith { feature ->
            Layer(
                name = "Other feature $feature data",
                rootPackage = "com.$feature.data..",
                optional = true
            )
        }
    }
}
