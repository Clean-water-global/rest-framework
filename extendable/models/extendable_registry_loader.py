# Copyright 2022 ACSONE SA/NV
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl.html)

"""

Extendale classes Loader
========================

Load the extendable classes at the build of a registry.

"""

from odoo import api, models
from odoo.modules.module_graph import ModuleGraph

from extendable.registry import ExtendableClassesRegistry

from ..registry import _extendable_registries_database


class OdooExtendableRegistry(ExtendableClassesRegistry):
    def load_extendable_class_def(self, cls_def):
        # Python 3.14 defers annotations. Reuse the original class's types
        # when rebuilding, even if a module global has since changed.
        if "__annotate_func__" in cls_def.namespace:
            import annotationlib

            cls_def.namespace = cls_def.namespace.copy()
            cls_def.namespace.pop("__annotate_func__")
            cls_def.namespace["__annotations__"] = annotationlib.get_annotations(
                cls_def.original_cls, format=annotationlib.Format.FORWARDREF
            )
        return super().load_extendable_class_def(cls_def)


class ExtendableRegistryLoader(models.AbstractModel):
    _name = "extendable.registry.loader"
    _description = "Extendable Registry Loader"

    def _register_hook(self):
        # This method is called by Odoo when the registry is built,
        # so in case the registry is rebuilt (cache invalidation, ...),
        # we have to to rebuild the extendable classes. We use a new
        # registry so we have an empty cache and we'll add extendable classes
        # in it.
        registry = self._init_global_registry()
        self.build_registry(registry)

    @api.model
    def _init_global_registry(self):
        registry = OdooExtendableRegistry()
        _extendable_registries_database[self.env.cr.dbname] = registry
        return registry

    @api.model
    def build_registry(
        self,
        registry: ExtendableClassesRegistry,
        states: list[str] | None = None,
        exclude_addons: list[str] | None = None,
    ):
        if not states:
            states = ("installed", "to upgrade")
        # lookup all the installed (or about to be) addons and generate
        # the graph, so we can load the components following the order
        # of the addons' dependencies
        graph = ModuleGraph(self.env.cr)

        query = "SELECT name " "FROM ir_module_module " "WHERE state IN %s "
        params = [tuple(states)]
        if exclude_addons:
            query += " AND name NOT IN %s "
            params.append(tuple(exclude_addons))
        self.env.cr.execute(query, params)

        module_list = [name for (name,) in self.env.cr.fetchall() if name not in graph]
        graph.extend(module_list)
        module_matchings = []
        for m in graph:
            module_matchings.append(f"odoo.addons.{m.name}.*")
        registry.init_registry(module_matchings)
