"""Catalog navigation service — shortcuts, child nodes, criteria, key values."""

from __future__ import annotations

from typing import Any

from tecdoc_client.enums import FavoredList, LinkageTargetType
from tecdoc_client.models.catalog import (
    AssemblyGroupNode,
    CriteriaRecord,
    KeyValuePair,
    ShortCutGroup,
)
from tecdoc_client.services.base import AsyncBaseService, BaseService
from tecdoc_client.utils import build_array_param


def _optional_int_param(
    params: dict[str, Any],
    key: str,
    value: int | None,
) -> None:
    """Set a camelCase key in *params* when *value* is not ``None``."""
    if value is not None:
        params[key] = value


def _optional_str_param(
    params: dict[str, Any],
    key: str,
    value: str | None,
) -> None:
    """Set a camelCase key in *params* when *value* is not ``None``."""
    if value is not None:
        params[key] = value


def _optional_bool_param(
    params: dict[str, Any],
    key: str,
    *,
    value: bool | None,
) -> None:
    """Set a camelCase key in *params* when *value* is not ``None``."""
    if value is not None:
        params[key] = value


def _set_favoured_list(
    params: dict[str, Any],
    favoured_list: FavoredList | None,
) -> None:
    """Add ``favouredList`` to *params* when not ``None``."""
    if favoured_list is not None:
        params["favouredList"] = favoured_list.value


class CatalogService(BaseService):
    """Synchronous service for TecdocToCat catalog navigation operations."""

    # ------------------------------------------------------------------
    # getAssemblyGroupTree (existing — kept for compat)
    # ------------------------------------------------------------------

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

    # ------------------------------------------------------------------
    # getShortCuts2
    # ------------------------------------------------------------------

    def get_short_cuts(
        self,
        *,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[ShortCutGroup]:
        """Get catalog shortcuts (quick navigation links) for a linkage target.

        Args:
            linking_target_id: The linkage target ID (e.g. ``car_id``).
            linking_target_type: Linkage target type filter (default: PC/LCV).
            country: Optional country override.

        Returns:
            List of :class:`ShortCutGroup` models with nested assembly group nodes.
        """
        params: dict[str, Any] = {
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        result = self._request("getShortCuts2", params)
        return self._map_results(result, ShortCutGroup)

    # ------------------------------------------------------------------
    # getChildNodesAllLinkingTarget2 → get_child_nodes
    # ------------------------------------------------------------------

    def get_child_nodes(
        self,
        parent_node_id: int | None = None,
        *,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        linked: bool = True,
        child_nodes: bool = True,
        short_cut_id: int | None = None,
    ) -> list[AssemblyGroupNode]:
        """Get child assembly group nodes for a given parent.

        When *parent_node_id* is ``None``, returns the root-level tree
        for the linkage target.

        Args:
            parent_node_id: Parent assembly group node ID (``None`` for root).
            linking_target_id: The linkage target ID.
            linking_target_type: Linkage target type filter.
            linked: If ``True``, only linked nodes.
            child_nodes: If ``True``, include child nodes.
            short_cut_id: Optional shortcut ID to scope results.

        Returns:
            List of :class:`AssemblyGroupNode` models.
        """
        params: dict[str, Any] = {
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
            "linked": linked,
            "childNodes": child_nodes,
        }
        if parent_node_id is not None:
            params["parentNodeId"] = parent_node_id
        if short_cut_id is not None:
            params["shortCutId"] = short_cut_id
        result = self._request("getChildNodesAllLinkingTarget2", params)
        return self._map_results(result, AssemblyGroupNode)

    # ------------------------------------------------------------------
    # getChildNodesPattern
    # ------------------------------------------------------------------

    def get_child_nodes_pattern(
        self,
        pattern: str,
        *,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        linked: bool = True,
        child_nodes: bool = True,
    ) -> list[AssemblyGroupNode]:
        """Get child nodes matching a name pattern.

        Args:
            pattern: Search pattern for assembly group name.
            linking_target_id: The linkage target ID.
            linking_target_type: Linkage target type filter.
            linked: If ``True``, only linked nodes.
            child_nodes: If ``True``, include child nodes.

        Returns:
            List of :class:`AssemblyGroupNode` models.
        """
        params: dict[str, Any] = {
            "pattern": pattern,
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
            "linked": linked,
            "childNodes": child_nodes,
        }
        result = self._request("getChildNodesPattern", params)
        return self._map_results(result, AssemblyGroupNode)

    # ------------------------------------------------------------------
    # getCriteria2
    # ------------------------------------------------------------------

    def get_criteria(
        self,
        assembly_group_node_id: int,
        *,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[CriteriaRecord]:
        """Get available criteria (filters) for an assembly group node.

        Args:
            assembly_group_node_id: The assembly group node ID.
            linking_target_id: The linkage target ID.
            linking_target_type: Linkage target type filter.
            country: Optional country override.

        Returns:
            List of :class:`CriteriaRecord` models.
        """
        params: dict[str, Any] = {
            "assemblyGroupNodeId": assembly_group_node_id,
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        result = self._request("getCriteria2", params)
        return self._map_results(result, CriteriaRecord)

    # ------------------------------------------------------------------
    # getCriteriaDialogAttributs
    # ------------------------------------------------------------------

    def get_criteria_dialog_attributes(
        self,
        *,
        criteria_ids: list[int],
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[dict[str, Any]]:
        """Get dialog attributes for a list of criteria IDs.

        Args:
            criteria_ids: List of criteria IDs to fetch attributes for.
            linking_target_id: The linkage target ID.
            linking_target_type: Linkage target type filter.
            country: Optional country override.

        Returns:
            List of raw dicts with criteria dialog attributes.
        """
        params: dict[str, Any] = {
            "criteriaIds": build_array_param(criteria_ids),
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        return self._request("getCriteriaDialogAttributs", params)

    # ------------------------------------------------------------------
    # getKeyValues
    # ------------------------------------------------------------------

    def get_key_values(
        self,
        *,
        criteria_id: int,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[KeyValuePair]:
        """Get key-value options for a criteria ID.

        Args:
            criteria_id: The criteria ID to fetch values for.
            linking_target_id: The linkage target ID.
            linking_target_type: Linkage target type filter.
            country: Optional country override.

        Returns:
            List of :class:`KeyValuePair` models.
        """
        params: dict[str, Any] = {
            "criteriaId": criteria_id,
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        result = self._request("getKeyValues", params)
        return self._map_results(result, KeyValuePair)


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
        """Get the assembly group tree for a linkage target (vehicle)."""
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

    # ------------------------------------------------------------------
    # getShortCuts2
    # ------------------------------------------------------------------

    async def get_short_cuts(
        self,
        *,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[ShortCutGroup]:
        """Get catalog shortcuts for a linkage target (async)."""
        params: dict[str, Any] = {
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        result = await self._request("getShortCuts2", params)
        return self._map_results(result, ShortCutGroup)

    # ------------------------------------------------------------------
    # getChildNodesAllLinkingTarget2 → get_child_nodes
    # ------------------------------------------------------------------

    async def get_child_nodes(
        self,
        parent_node_id: int | None = None,
        *,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        linked: bool = True,
        child_nodes: bool = True,
        short_cut_id: int | None = None,
    ) -> list[AssemblyGroupNode]:
        """Get child assembly group nodes for a given parent (async)."""
        params: dict[str, Any] = {
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
            "linked": linked,
            "childNodes": child_nodes,
        }
        if parent_node_id is not None:
            params["parentNodeId"] = parent_node_id
        if short_cut_id is not None:
            params["shortCutId"] = short_cut_id
        result = await self._request("getChildNodesAllLinkingTarget2", params)
        return self._map_results(result, AssemblyGroupNode)

    # ------------------------------------------------------------------
    # getChildNodesPattern
    # ------------------------------------------------------------------

    async def get_child_nodes_pattern(
        self,
        pattern: str,
        *,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        linked: bool = True,
        child_nodes: bool = True,
    ) -> list[AssemblyGroupNode]:
        """Get child nodes matching a name pattern (async)."""
        params: dict[str, Any] = {
            "pattern": pattern,
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
            "linked": linked,
            "childNodes": child_nodes,
        }
        result = await self._request("getChildNodesPattern", params)
        return self._map_results(result, AssemblyGroupNode)

    # ------------------------------------------------------------------
    # getCriteria2
    # ------------------------------------------------------------------

    async def get_criteria(
        self,
        assembly_group_node_id: int,
        *,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[CriteriaRecord]:
        """Get available criteria for an assembly group node (async)."""
        params: dict[str, Any] = {
            "assemblyGroupNodeId": assembly_group_node_id,
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        result = await self._request("getCriteria2", params)
        return self._map_results(result, CriteriaRecord)

    # ------------------------------------------------------------------
    # getCriteriaDialogAttributs
    # ------------------------------------------------------------------

    async def get_criteria_dialog_attributes(
        self,
        *,
        criteria_ids: list[int],
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[dict[str, Any]]:
        """Get dialog attributes for a list of criteria IDs (async)."""
        params: dict[str, Any] = {
            "criteriaIds": build_array_param(criteria_ids),
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        return await self._request("getCriteriaDialogAttributs", params)

    # ------------------------------------------------------------------
    # getKeyValues
    # ------------------------------------------------------------------

    async def get_key_values(
        self,
        *,
        criteria_id: int,
        linking_target_id: int,
        linking_target_type: LinkageTargetType = LinkageTargetType.PC_LCV,
        country: str | None = None,
    ) -> list[KeyValuePair]:
        """Get key-value options for a criteria ID (async)."""
        params: dict[str, Any] = {
            "criteriaId": criteria_id,
            "linkingTargetId": linking_target_id,
            "linkingTargetType": linking_target_type.value,
        }
        _optional_str_param(params, "country", country)
        result = await self._request("getKeyValues", params)
        return self._map_results(result, KeyValuePair)
