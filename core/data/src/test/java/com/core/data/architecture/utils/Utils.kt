package com.core.data.architecture.utils

import com.core.data.architecture.model.Scopes.featureDataModules
import com.lemonappdev.konsist.api.provider.KoAnnotationProvider
import com.lemonappdev.konsist.api.provider.KoPathProvider
import org.junit.Assume.assumeTrue

internal fun KoPathProvider.featureNameFor(moduleName: String): String? {
    val pathSegments = path
        .replace(
            oldChar = '\\',
            newChar = '/')
        .split(
            '/'
        )
        .filter(
            predicate = String::isNotEmpty
        )

    val sourceIndex = pathSegments.indices
        .firstOrNull { index ->
            pathSegments[index] == "src" && pathSegments.getOrNull(index - 1) == moduleName
        } ?: return null

    if (sourceIndex < 2) {
        return null
    }

    return pathSegments[sourceIndex - 2].takeUnless {
        it == "core"
    }
}

internal fun String.toFeatureTypeName(): String = replaceFirstChar {
    it.uppercase()
}

internal fun assumeFeatureDataSourcesExist() {
    assumeTrue(
        "No feature-data production sources are registered yet.",
        featureDataModules.isNotEmpty()
    )
}

internal fun KoAnnotationProvider.isInstalledInSingletonComponent(): Boolean =
    hasAnnotation { annotation ->
        annotation.name
            .endsWith(
                suffix = "InstallIn"
            ) && annotation.arguments.any { argument ->
                    argument.value?.contains(
                        other = "SingletonComponent::class"
                    ) == true
            }
    }
