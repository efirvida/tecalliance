"""Enum validation tests — LinkageTargetType completeness and wire-value correctness."""

from __future__ import annotations

from tecdoc_client.enums import LinkageTargetType


class TestLinkageTargetType:
    """Tests for LinkageTargetType enum — all 12 members present and correct."""

    _ALL_MEMBERS = {  # noqa: RUF012
        "PC": "P",
        "LCV": "L",
        "CV": "O",
        "PC_LCV": "P",
        "AXLE": "A",
        "MOTOR": "M",
        "BODY_TYPE": "K",
        "UNIVERSAL": "U",
        "HC": "C",
        "BUS": "B",
        "TRAILER": "T",
        "HGV": "H",
    }

    def test_all_twelve_members_present(self) -> None:
        """Verify all 12 expected enum names exist and are accessible."""
        for name in self._ALL_MEMBERS:
            assert hasattr(LinkageTargetType, name), (
                f"LinkageTargetType.{name} missing"
            )

    def test_wire_values_match(self) -> None:
        """Verify each member maps to the correct single-character wire value."""
        for name, expected_value in self._ALL_MEMBERS.items():
            member = getattr(LinkageTargetType, name)
            assert member.value == expected_value, (
                f"LinkageTargetType.{name} expected {expected_value!r}, "
                f"got {member.value!r}"
            )

    def test_all_wire_letters_are_single_char(self) -> None:
        """Every enum value should be a single uppercase character."""
        for member in LinkageTargetType:
            assert len(member.value) == 1, (
                f"LinkageTargetType.{member.name} value is not a single char: "
                f"{member.value!r}"
            )
            assert member.value.isupper(), (
                f"LinkageTargetType.{member.name} value is not uppercase: "
                f"{member.value!r}"
            )

    def test_new_commercial_bus_trailer_hgv_present(self) -> None:
        """Verify that Heavy Commercial, Bus, Trailer, and HGV enum members exist."""
        assert LinkageTargetType.HC.value == "C"
        assert LinkageTargetType.BUS.value == "B"
        assert LinkageTargetType.TRAILER.value == "T"
        assert LinkageTargetType.HGV.value == "H"

    def test_new_members_are_distinct_names(self) -> None:
        """Verify HC, BUS, TRAILER, HGV are distinct members from pre-existing ones."""
        new_names = {"HC", "BUS", "TRAILER", "HGV"}
        for name in new_names:
            assert hasattr(LinkageTargetType, name), (
                f"LinkageTargetType.{name} missing"
            )
        for member in LinkageTargetType:
            if member.name in new_names:
                assert member.value not in ("P", "L", "O", "A", "M", "K", "U"), (
                    f"New member {member.name} has value {member.value!r} which "
                    f"collides with a pre-existing wire letter"
                )
