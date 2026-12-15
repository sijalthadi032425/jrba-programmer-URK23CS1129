import pytest

from models import (
    ExpressParcel,
    FragileParcel,
    Hub,
    InvalidStatusError,
    Parcel,
    StandardParcel,
    make_parcel,
)


# AI-assisted (Google Antigravity), checked by me
def test_pricing_and_billable_weight_examples():
    p1 = make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    p2 = make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "Express")
    p3 = make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")
    p4 = StandardParcel("VPS1004", "A", "B", 30)

    assert p1.billable_kg() == 3
    assert p1.charge() == 100
    assert p2.billable_kg() == 1
    assert p2.charge() == 90
    assert p3.billable_kg() == 12
    assert p3.charge() == 305
    assert p4.charge() == 640


def test_inheritance_and_service_attributes():
    fragile = make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "  FRAGILE ")
    express = make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, " EXPRESS ")
    standard = make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")

    assert isinstance(fragile, FragileParcel)
    assert isinstance(fragile, StandardParcel)
    assert isinstance(fragile, Parcel)
    assert isinstance(express, ExpressParcel)
    assert isinstance(standard, StandardParcel)
    assert standard.service == "standard"
    assert express.service == "express"
    assert fragile.service == "fragile"


# AI-assisted (Google Antigravity), checked by me
@pytest.mark.parametrize(
    "parcel_id,sender,destination,weight_kg",
    [
        ("VPS12", "Sender", "Madurai", 2.0),
        ("VPS12345", "Sender", "Madurai", 2.0),
        ("ABC1001", "Sender", "Madurai", 2.0),
        ("VPS1001", "   ", "Madurai", 2.0),
        ("VPS1001", "Sender", "", 2.0),
        ("VPS1001", "Sender", "Madurai", 0),
        ("VPS1001", "Sender", "Madurai", 30.5),
        ("VPS1001", "Sender", "Madurai", -2),
        ("VPS1001", "Sender", "Madurai", True),
        ("VPS1001", "Sender", "Madurai", "5"),
    ],
)
def test_invalid_constructor_inputs_raise_value_error(parcel_id, sender, destination, weight_kg):
    with pytest.raises(ValueError):
        StandardParcel(parcel_id, sender, destination, weight_kg)


def test_unknown_service_raises_value_error():
    with pytest.raises(ValueError, match="Unknown service: overnight"):
        make_parcel("VPS1009", "Arul Pharma", "Ariyalur", 3, "overnight")


def test_to_dict_and_repr_strip_spaces():
    p = make_parcel("VPS1001", "  Sri Ganesh Stores  ", "  Madurai ", 2.5, "standard")
    assert p.to_dict() == {
        "parcel_id": "VPS1001",
        "sender": "Sri Ganesh Stores",
        "destination": "Madurai",
        "service": "standard",
        "weight_kg": 2.5,
        "charge": 100,
    }
    assert repr(p) == "StandardParcel('VPS1001', 'Madurai', 2.5 kg, BOOKED)"


# AI-assisted (Google Antigravity), checked by me
def test_status_advance_and_history():
    p = make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.status == "BOOKED"
    assert p.history == ["BOOKED"]

    p.advance()
    p.advance()
    p.advance()
    assert p.status == "DELIVERED"
    assert p.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]

    with pytest.raises(InvalidStatusError):
        p.advance()
    with pytest.raises(InvalidStatusError):
        p.mark_returned()


def test_mark_returned_rules():
    p_booked = make_parcel("VPS1001", "A", "Madurai", 1, "standard")
    with pytest.raises(InvalidStatusError):
        p_booked.mark_returned()

    p_transit = make_parcel("VPS1002", "B", "Karur", 1, "express")
    p_transit.advance()
    p_transit.mark_returned()
    assert p_transit.status == "RETURNED"
    assert p_transit.history == ["BOOKED", "IN_TRANSIT", "RETURNED"]

    with pytest.raises(InvalidStatusError):
        p_transit.advance()

    p_ofd = make_parcel("VPS1003", "C", "Trichy", 1, "fragile")
    p_ofd.advance()
    p_ofd.advance()
    p_ofd.mark_returned()
    assert p_ofd.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "RETURNED"]


# AI-assisted (Google Antigravity), checked by me
def test_hub_operations_and_assessment_example():
    hub = Hub("Tiruchirappalli")
    p1 = make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    p2 = make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "Express")
    p3 = make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")

    hub.add(p1)
    hub.add(p2)
    hub.add(p3)

    assert len(hub) == 3
    assert hub.total_revenue() == 495
    assert [p.parcel_id for p in hub] == ["VPS1001", "VPS1002", "VPS1003"]
    assert hub.find("VPS9999") is None

    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(make_parcel("VPS1002", "Other", "Karur", 1, "standard"))

    hub.find("VPS1002").advance()
    hub.find("VPS1002").mark_returned()
    assert hub.total_revenue() == 405
    assert hub.count_by_status() == {"BOOKED": 2, "RETURNED": 1}


def test_hub_parcels_for_preserves_insertion_order():
    hub = Hub("Tiruchirappalli")
    p1 = make_parcel("VPS1001", "A", "Madurai", 1, "standard")
    p2 = make_parcel("VPS1002", "B", "Karur", 2, "express")
    p3 = make_parcel("VPS1003", "C", "Madurai", 3, "fragile")
    hub.add(p1)
    hub.add(p2)
    hub.add(p3)

    madurai_parcels = hub.parcels_for("Madurai")
    assert [p.parcel_id for p in madurai_parcels] == ["VPS1001", "VPS1003"]
    assert hub.parcels_for("Ariyalur") == []
