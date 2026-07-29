"""Catalog navigation service — stub implementation, full coverage in Phase 2."""

from __future__ import annotations

from typing import Any

from tecdoc_client.enums import LinkageTargetType
from tecdoc_client.models.catalog import AssemblyGroupNode
from tecdoc_client.services.base import AsyncBaseService, BaseService


class CatalogService(BaseService):
    """Synchronous service for TecdocToCat catalog navigation operations."""

    def get_assembly_group_tree(
        self,
        linking_target_id: int,
        *,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        short_cut_id: int | None = None,
        linked: bool = True,
        child_nodes: bool = True,
    ) -> list[AssemblyGroupNode]:
        """Get the assembly group tree for a linkage target (vehicle).

        Args:
            linking_target_id: The linkage target ID (e.g. ``car_id`` from vehicle search).
            linking_target_type: Linkage target type filter (default: PC/LCV).
            short_cut_id: Optional shortcut ID to start from a specific node.
            linked: If ``True``, only return nodes linked to the target.
            child_nodes: If ``True``, include child nodes in the tree.

        Returns:
            List of :class:`AssemblyGroupNode` models.
        """
        params: dict[str, Any] = {
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
            "linked": linked,
            "childNodes": child_nodes,
        }
        if short_cut_id is not None:
            params["shortCutId"] = short_cut_id
        result = self._request("getChildNodesAllLinkingTarget2", params)
        return self._map_results(result, AssemblyGroupNode)


class AsyncCatalogService(AsyncBaseService):
    """Asynchronous service for TecdocToCat catalog navigation operations."""

    async def get_assembly_group_tree(
        self,
        linking_target_id: int,
        *,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        short_cut_id: int | None = None,
        linked: bool = True,
        child_nodes: bool = True,
    ) -> list[AssemblyGroupNode]:
        """Get the assembly group tree for a linkage target (vehicle).

        Args:
            linking_target_id: The linkage target ID (e.g. ``car_id`` from vehicle search).
            linking_target_type: Linkage target type filter (default: PC/LCV).
            short_cut_id: Optional shortcut ID to start from a specific node.
            linked: If ``True``, only return nodes linked to the target.
            child_nodes: If ``True``, include child nodes in the tree.

        Returns:
            List of :class:`AssemblyGroupNode` models.
        """
        params: dict[str, Any] = {
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
            "linked": linked,
            "childNodes": child_nodes,
        }
        if short_cut_id is not None:
            params["shortCutId"] = short_cut_id
        result = await self._request("getChildNodesAllLinkingTarget2", params)
        return self._map_results(result, AssemblyGroupNode)
