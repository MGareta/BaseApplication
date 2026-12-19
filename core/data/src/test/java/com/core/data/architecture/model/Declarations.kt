package com.core.data.architecture.model

import com.core.data.architecture.utils.featureNameFor
import com.core.data.architecture.utils.toFeatureTypeName
import com.lemonappdev.konsist.api.ext.list.withAllAnnotationsOf
import com.lemonappdev.konsist.api.ext.list.withNameEndingWith
import com.lemonappdev.konsist.api.provider.KoPathProvider
import dagger.Module

internal object Declarations {
    val apiServices by lazy {
        Scopes.featureDataScope
            .interfaces()
            .withNameEndingWith(
                suffix = "ApiService"
            )
    }

    val managerInterfaces by lazy {
        Scopes.featureDataScope
            .interfaces()
            .withNameEndingWith(
                suffix = "Manager"
            )
    }

    val managerImplementations by lazy {
        Scopes.featureDataScope
            .classes()
            .withNameEndingWith(
                suffix = "ManagerImpl"
            )
    }

    val dtoClasses by lazy {
        Scopes.featureDataScope
            .classes()
            .withNameEndingWith(
                suffix = "Dto"
            )
    }

    val appFacingModelClasses by lazy {
        Scopes.featureDataScope
            .classes()
            .filter {
                it.isInAppFacingModelDirectory()
            }
    }

    val hiltModuleObjects by lazy {
        Scopes.featureDataScope
            .objects()
            .withAllAnnotationsOf(
                kClass = Module::class
            )
    }

    val managerModuleNames by lazy {
        managerInterfaces
            .mapNotNull {
                it.featureNameFor(
                    moduleName = "data"
                )
            }
            .map {
                "${it.toFeatureTypeName()}Module"
            }
            .toSet()
    }

    val networkModuleNames by lazy {
        apiServices
            .mapNotNull {
                it.featureNameFor(moduleName = "data")
            }
            .map {
                "${it.toFeatureTypeName()}NetworkModule"
            }
            .toSet()
    }
}

private fun KoPathProvider.isInAppFacingModelDirectory(): Boolean {
    val pathSegments = path
        .replace(
            oldChar = '\\',
            newChar = '/'
        )
        .split(
            '/'
        )
        .filter(
            predicate = String::isNotEmpty
        )

    val sourceIndex = pathSegments.indices
        .firstOrNull { index ->
            pathSegments[index] == "src"
                    && pathSegments.getOrNull(index = index - 1) == "data"
    } ?: return false

    val modelIndex = sourceIndex + 6

    return pathSegments.getOrNull(index = modelIndex) == "model"
            && pathSegments.getOrNull(index = modelIndex + 1) != "dto"
}
