"""Server-selected scope for product-specific MCP endpoints."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class MCPProductScope:
    product_id: str
    language: str
    title: str
    product_aliases: frozenset[str]
    language_aliases: frozenset[str]

    def apply(self, arguments: dict[str, Any]) -> dict[str, Any]:
        """Supply omitted scope and reject overrides before any retrieval runs."""
        scoped = dict(arguments)
        for field, expected, aliases in (
            ("product_id", self.product_id, self.product_aliases),
            ("language", self.language, self.language_aliases),
        ):
            value = scoped.get(field)
            if value is not None and (
                not isinstance(value, str) or value.strip().casefold() not in aliases
            ):
                raise ValueError(f"This endpoint requires {field}={expected!r}.")
            scoped[field] = expected
        return scoped


WORDS_NET_SCOPE = MCPProductScope(
    product_id="aspose.words",
    language="net",
    title="Aspose.Words for .NET",
    product_aliases=frozenset({"aspose.words", "words", "aspose words"}),
    language_aliases=frozenset(
        {
            "net",
            ".net",
            "dotnet",
            "c#",
            "csharp",
            "cs",
            "netcore",
            "net-core",
            "net core",
        }
    ),
)


WORDS_CPP_SCOPE = MCPProductScope(
    product_id="aspose.words",
    language="cpp",
    title="Aspose.Words for C++",
    product_aliases=WORDS_NET_SCOPE.product_aliases,
    language_aliases=frozenset({"cpp", "c++"}),
)


CELLS_CPP_SCOPE = MCPProductScope(
    product_id="aspose.cells",
    language="cpp",
    title="Aspose.Cells for C++",
    product_aliases=frozenset({"aspose.cells", "cells", "aspose cells"}),
    language_aliases=WORDS_CPP_SCOPE.language_aliases,
)


TEX_NET_SCOPE = MCPProductScope(
    product_id="aspose.tex",
    language="net",
    title="Aspose.TeX for .NET",
    product_aliases=frozenset({"aspose.tex", "tex", "aspose tex"}),
    language_aliases=WORDS_NET_SCOPE.language_aliases,
)


TEX_CPP_SCOPE = MCPProductScope(
    product_id="aspose.tex",
    language="cpp",
    title="Aspose.TeX for C++",
    product_aliases=TEX_NET_SCOPE.product_aliases,
    language_aliases=WORDS_CPP_SCOPE.language_aliases,
)


CELLS_NET_SCOPE = MCPProductScope(
    product_id="aspose.cells",
    language="net",
    title="Aspose.Cells for .NET",
    product_aliases=frozenset({"aspose.cells", "cells", "aspose cells"}),
    language_aliases=WORDS_NET_SCOPE.language_aliases,
)


WORDS_JAVA_SCOPE = MCPProductScope(
    product_id="aspose.words",
    language="java",
    title="Aspose.Words for Java",
    product_aliases=WORDS_NET_SCOPE.product_aliases,
    language_aliases=frozenset({"java", "jvm"}),
)


TEX_JAVA_SCOPE = MCPProductScope(
    product_id="aspose.tex",
    language="java",
    title="Aspose.TeX for Java",
    product_aliases=TEX_NET_SCOPE.product_aliases,
    language_aliases=WORDS_JAVA_SCOPE.language_aliases,
)


CELLS_JAVA_SCOPE = MCPProductScope(
    product_id="aspose.cells",
    language="java",
    title="Aspose.Cells for Java",
    product_aliases=frozenset({"aspose.cells", "cells", "aspose cells"}),
    language_aliases=WORDS_JAVA_SCOPE.language_aliases,
)


@dataclass(frozen=True, slots=True)
class MCPProductGroup:
    """An endpoint grouping; its identity is never sent to retrieval stores."""

    product_id: str
    language: str
    title: str
    members: tuple[MCPProductScope, ...]

    def select(self, arguments: dict[str, Any]) -> tuple[MCPProductScope, ...]:
        product = arguments.get("product_id")
        selected = self.members
        if product is not None:
            selected = tuple(
                member
                for member in self.members
                if isinstance(product, str) and product.strip().casefold() in member.product_aliases
            )
            if not selected:
                raise ValueError("This endpoint allows only " + " and ".join(
                    member.product_id for member in self.members
                ) + ".")
        # Validate language even for resolve_product and empty data partitions.
        for member in selected:
            member.apply({**arguments, "product_id": member.product_id})
        return selected


TOTAL_NET_SCOPE = MCPProductGroup(
    product_id="aspose.total",
    language="net",
    title="Aspose.Total for .NET (Words and TeX)",
    members=(WORDS_NET_SCOPE, TEX_NET_SCOPE),
)


TOTAL_CPP_SCOPE = MCPProductGroup(
    product_id="aspose.total",
    language="cpp",
    title="Aspose.Total for C++ (Words and TeX)",
    members=(WORDS_CPP_SCOPE, TEX_CPP_SCOPE),
)


TOTAL_JAVA_SCOPE = MCPProductGroup(
    product_id="aspose.total",
    language="java",
    title="Aspose.Total for Java (Words and TeX)",
    members=(WORDS_JAVA_SCOPE, TEX_JAVA_SCOPE),
)


# Opt-in catalog-driven serving; legacy images need not contain extractor packages.
_catalog_path = os.environ.get("ADCS_PRODUCT_PLUGIN_CATALOG")
if _catalog_path:
    from adcs.plugins.catalog import PluginCatalog

    _catalog = PluginCatalog(_catalog_path)
    _composition = _catalog.compositions.get("aspose.total.net")
    if _composition is not None and _composition.language != "net":
        raise ValueError("The Total/.NET endpoint requires a .NET composition")
    _members = []
    for _plugin_id in (_composition.members if _composition is not None else []):
        _plugin = _catalog.extractor(_plugin_id)
        _name = _plugin.product_id.removeprefix("aspose.")
        _members.append(
            MCPProductScope(
                product_id=_plugin.product_id,
                language=_plugin.language,
                title=_plugin.title,
                product_aliases=frozenset({_plugin.product_id, _name, f"aspose {_name}"}),
                language_aliases=WORDS_NET_SCOPE.language_aliases,
            )
        )
    TOTAL_NET_SCOPE = MCPProductGroup(
        product_id="aspose.total",
        language="net",
        title="Aspose.Total for .NET",
        members=tuple(_members),
    )

    _cpp_composition = _catalog.compositions.get("aspose.total.cpp")
    if _cpp_composition is not None and _cpp_composition.language != "cpp":
        raise ValueError("The Total/C++ endpoint requires a C++ composition")
    _cpp_members = []
    for _plugin_id in (_cpp_composition.members if _cpp_composition is not None else []):
        _plugin = _catalog.extractor(_plugin_id)
        _name = _plugin.product_id.removeprefix("aspose.")
        _cpp_members.append(MCPProductScope(
            product_id=_plugin.product_id,
            language=_plugin.language,
            title=_plugin.title,
            product_aliases=frozenset({_plugin.product_id, _name, f"aspose {_name}"}),
            language_aliases=WORDS_CPP_SCOPE.language_aliases,
        ))
    TOTAL_CPP_SCOPE = MCPProductGroup(
        product_id="aspose.total", language="cpp", title="Aspose.Total for C++",
        members=tuple(_cpp_members),
    )

    # Total/Java: members come from the deployment's aspose.total.java composition.
    _java_composition = _catalog.compositions.get("aspose.total.java")
    if _java_composition is not None and _java_composition.language != "java":
        raise ValueError("The Total/Java endpoint requires a Java composition")
    _java_members = []
    for _plugin_id in (_java_composition.members if _java_composition is not None else []):
        _plugin = _catalog.extractor(_plugin_id)
        _name = _plugin.product_id.removeprefix("aspose.")
        _java_members.append(
            MCPProductScope(
                product_id=_plugin.product_id,
                language=_plugin.language,
                title=_plugin.title,
                product_aliases=frozenset({_plugin.product_id, _name, f"aspose {_name}"}),
                language_aliases=WORDS_JAVA_SCOPE.language_aliases,
            )
        )
    TOTAL_JAVA_SCOPE = MCPProductGroup(
        product_id="aspose.total",
        language="java",
        title="Aspose.Total for Java",
        members=tuple(_java_members),
    )
