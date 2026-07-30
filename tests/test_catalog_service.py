"""Tests for CatalogService — shortcuts, child nodes, criteria, key values."""

from __future__ import annotations

import json
from typing import Any

import pytest

from tecdoc_client.enums import LinkageTargetType
from tecdoc_client.exceptions import TecdocAPIError, TecdocAuthError
from tecdoc_client.models.catalog import (
    AssemblyGroupNode,
    CriteriaRecord,
    KeyValuePair,
    ShortCutGroup,
)
from tecdoc_client.services.catalog_service import (
    AsyncCatalogService,
    CatalogService,
)


@pytest.fixture
def catalog_svc_kwargs(base_service_kwargs: dict[str, Any]) -> dict[str, Any]:
    """Default kwargs for constructing CatalogService / AsyncCatalogService."""
    return base_service_kwargs


# ===================================================================
# Sync: get_short_cuts
# ===================================================================


class TestGetShortCuts:
    def test_returns_list_of_shortcut_groups(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "shortCutId": 1,
                            "shortCutName": "Engine",
                            "quickView": "ENG",
                            "assemblyGroupNodes": [
                                {"assemblyGroupNodeId": 100, "assemblyGroupName": "Engine block"},
                            ],
                        },
                    ],
                },
                "status": 200,
            },
        )

        svc = CatalogService(**catalog_svc_kwargs)
        result = svc.get_short_cuts(linking_target_id=12345)

        assert len(result) == 1
        assert isinstance(result[0], ShortCutGroup)
        assert result[0].short_cut_id == 1
        assert result[0].short_cut_name == "Engine"
        assert result[0].assembly_group_nodes is not None
        assert len(result[0].assembly_group_nodes) == 1

    def test_request_body_contains_operation_name(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = CatalogService(**catalog_svc_kwargs)
        svc.get_short_cuts(linking_target_id=12345)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        assert "getShortCuts2" in body

    def test_linking_target_type_param(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = CatalogService(**catalog_svc_kwargs)
        svc.get_short_cuts(
            linking_target_id=12345,
            linking_target_type=LinkageTargetType.MOTOR,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getShortCuts2"]
        assert inner["linkingTargetType"] == "M"

    def test_optional_country_param(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = CatalogService(**catalog_svc_kwargs)
        svc.get_short_cuts(linking_target_id=12345, country="GB")

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getShortCuts2"]
        assert inner["country"] == "GB"


# ===================================================================
# Sync: get_child_nodes
# ===================================================================


class TestGetChildNodes:
    def test_returns_assembly_group_nodes(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"assemblyGroupNodeId": 200, "assemblyGroupName": "Brakes"},
                        {"assemblyGroupNodeId": 201, "assemblyGroupName": "Suspension"},
                    ],
                },
                "status": 200,
            },
        )

        svc = CatalogService(**catalog_svc_kwargs)
        result = svc.get_child_nodes(linking_target_id=12345)

        assert len(result) == 2
        assert isinstance(result[0], AssemblyGroupNode)
        assert result[0].assembly_group_node_id == 200

    def test_with_parent_node_id(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = CatalogService(**catalog_svc_kwargs)
        svc.get_child_nodes(parent_node_id=100, linking_target_id=12345)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getChildNodesAllLinkingTarget2"]
        assert inner["parentNodeId"] == 100

    def test_linked_false(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = CatalogService(**catalog_svc_kwargs)
        svc.get_child_nodes(linking_target_id=12345, linked=False)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getChildNodesAllLinkingTarget2"]
        assert inner["linked"] is False


# ===================================================================
# Sync: get_child_nodes_pattern
# ===================================================================


class TestGetChildNodesPattern:
    def test_returns_matching_nodes(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"assemblyGroupNodeId": 300, "assemblyGroupName": "Oil Filter"},
                    ],
                },
                "status": 200,
            },
        )

        svc = CatalogService(**catalog_svc_kwargs)
        result = svc.get_child_nodes_pattern("filter", linking_target_id=12345)

        assert len(result) == 1
        assert isinstance(result[0], AssemblyGroupNode)

    def test_pattern_param_passed(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = CatalogService(**catalog_svc_kwargs)
        svc.get_child_nodes_pattern("brakes", linking_target_id=12345)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getChildNodesPattern"]
        assert inner["pattern"] == "brakes"


# ===================================================================
# Sync: get_criteria
# ===================================================================


class TestGetCriteria:
    def test_returns_criteria_records(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {
                            "criteriaId": 1,
                            "criteriaDescription": "Length [mm]",
                            "criteriaType": "N",
                            "rawValue": "100",
                            "formattedValue": "100 mm",
                            "isMandatory": True,
                            "isInterval": False,
                        },
                    ],
                },
                "status": 200,
            },
        )

        svc = CatalogService(**catalog_svc_kwargs)
        result = svc.get_criteria(
            assembly_group_node_id=200,
            linking_target_id=12345,
        )

        assert len(result) == 1
        assert isinstance(result[0], CriteriaRecord)
        assert result[0].criteria_id == 1
        assert result[0].is_mandatory is True
        assert result[0].is_interval is False

    def test_empty_criteria(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = CatalogService(**catalog_svc_kwargs)
        result = svc.get_criteria(
            assembly_group_node_id=999,
            linking_target_id=12345,
        )

        assert result == []


# ===================================================================
# Sync: get_criteria_dialog_attributes
# ===================================================================


class TestGetCriteriaDialogAttributes:
    def test_returns_raw_dicts(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"criteriaId": 1, "displayType": "Listbox"},
                    ],
                },
                "status": 200,
            },
        )

        svc = CatalogService(**catalog_svc_kwargs)
        result = svc.get_criteria_dialog_attributes(
            criteria_ids=[1, 2],
            linking_target_id=12345,
        )

        assert len(result) == 1
        assert isinstance(result[0], dict)

    def test_criteria_ids_array_param(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = CatalogService(**catalog_svc_kwargs)
        svc.get_criteria_dialog_attributes(
            criteria_ids=[1, 2, 3],
            linking_target_id=12345,
        )

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getCriteriaDialogAttributs"]
        assert inner["criteriaIds"] == {"array": [1, 2, 3]}


# ===================================================================
# Sync: get_key_values
# ===================================================================


class TestGetKeyValues:
    def test_returns_key_value_pairs(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"key": "A", "value": "40", "description": "40 mm"},
                        {"key": "B", "value": "50", "description": "50 mm"},
                    ],
                },
                "status": 200,
            },
        )

        svc = CatalogService(**catalog_svc_kwargs)
        result = svc.get_key_values(criteria_id=1, linking_target_id=12345)

        assert len(result) == 2
        assert isinstance(result[0], KeyValuePair)
        assert result[0].key == "A"
        assert result[0].value == "40"
        assert result[0].description == "40 mm"

    def test_params_include_criteria_id(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"data": {"array": []}, "status": 200},
        )

        svc = CatalogService(**catalog_svc_kwargs)
        svc.get_key_values(criteria_id=5, linking_target_id=12345)

        request = httpx_mock.get_request()
        body = json.loads(request.content)
        inner = body["getKeyValues"]
        assert inner["criteriaId"] == 5


# ===================================================================
# Error handling
# ===================================================================


class TestCatalogServiceErrors:
    def test_auth_error(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"status": 401, "statusText": "Unauthorized"},
            status_code=200,
        )

        svc = CatalogService(**catalog_svc_kwargs)
        with pytest.raises(TecdocAuthError):
            svc.get_criteria(assembly_group_node_id=1, linking_target_id=1)

    def test_body_status_error(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={"status": 500, "statusText": "Internal error"},
            status_code=200,
        )

        svc = CatalogService(**catalog_svc_kwargs)
        with pytest.raises(TecdocAPIError):
            svc.get_child_nodes(linking_target_id=1)


# ===================================================================
# Async: get_short_cuts
# ===================================================================


class TestAsyncGetShortCuts:
    async def test_returns_shortcut_groups(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"shortCutId": 1, "shortCutName": "Engine"},
                    ],
                },
                "status": 200,
            },
        )

        svc = AsyncCatalogService(**catalog_svc_kwargs)
        result = await svc.get_short_cuts(linking_target_id=12345)

        assert len(result) == 1
        assert isinstance(result[0], ShortCutGroup)


# ===================================================================
# Async: get_criteria
# ===================================================================


class TestAsyncGetCriteria:
    async def test_returns_criteria_records(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"criteriaId": 1, "criteriaDescription": "Size"},
                    ],
                },
                "status": 200,
            },
        )

        svc = AsyncCatalogService(**catalog_svc_kwargs)
        result = await svc.get_criteria(
            assembly_group_node_id=1,
            linking_target_id=1,
        )

        assert len(result) == 1
        assert isinstance(result[0], CriteriaRecord)


# ===================================================================
# Async: get_key_values
# ===================================================================


class TestAsyncGetKeyValues:
    async def test_returns_key_value_pairs(
        self,
        httpx_mock: Any,
        catalog_svc_kwargs: dict[str, Any],
    ) -> None:
        httpx_mock.add_response(
            json={
                "data": {
                    "array": [
                        {"key": "X", "value": "10"},
                    ],
                },
                "status": 200,
            },
        )

        svc = AsyncCatalogService(**catalog_svc_kwargs)
        result = await svc.get_key_values(criteria_id=1, linking_target_id=1)

        assert len(result) == 1
        assert isinstance(result[0], KeyValuePair)
