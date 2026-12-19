package com.core.data.architecture.model

import com.core.data.architecture.utils.featureNameFor
import com.lemonappdev.konsist.api.Konsist

internal object Scopes {
    val featureDataScope by lazy {
        Konsist.scopeFromProduction().slice { file ->
            file.featureNameFor(
                moduleName = "data"
            ) != null
        }
    }

    val featureDataModules by lazy {
        Konsist.scopeFromProduction().files
            .mapNotNull {
                it.featureNameFor(
                    moduleName = "data"
                )
            }
            .toSet()
    }

    val featureDataTestScope by lazy {
        Konsist.scopeFromTest().slice { file ->
            file.featureNameFor(
                moduleName = "data"
            ) != null
        }
    }
}
