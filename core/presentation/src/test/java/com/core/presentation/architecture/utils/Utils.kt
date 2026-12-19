package com.core.presentation.architecture.utils

import com.core.presentation.architecture.model.Scopes.featurePresentationModules
import com.lemonappdev.konsist.api.provider.KoPathProvider
import org.junit.Assume.assumeTrue

internal fun assumeFeaturePresentationSourcesExist() {
    assumeTrue(
        "No feature-presentation production sources are registered yet.",
        featurePresentationModules.isNotEmpty()
    )
}

internal fun KoPathProvider.featureNameFor(moduleName: String): String? {
    val pathSegments = path
        .replace('\\', '/')
        .split('/')
        .filter(String::isNotEmpty)
    val sourceIndex = pathSegments.indices.firstOrNull { index ->
        pathSegments[index] == "src" && pathSegments.getOrNull(index - 1) == moduleName
    } ?: return null

    if (sourceIndex < 2) {
        return null
    }

    return pathSegments[sourceIndex - 2].takeUnless { it == "core" }
}
