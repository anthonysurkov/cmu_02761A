from opentrons import protocol_api, types


metadata = {
    "protocolName": "Cut Pipette 4 -23mm 5.5x -15y 1000uL 750 FR",
    "apiLevel": "2.28",
    "created": "2026-10-21T14:38:32.118Z",
    "internalAppBuildDate": "Thu, 13 Aug 2026 17:57:06 GMT",
    "lastModified": "2026-10-26T14:44:34.811Z",
    "protocolDesigner": "26.6.0",
    "source": "Protocol Designer"
}

def run(protocol: protocol_api.ProtocolContext) -> None:
    """Move to injected COORDS (y, x) in mm relative to the well-array center.
    Requires the specified plate and tip rack on the configured deck slots.
    """
    tips = protocol.load_labware(
        "opentrons_96_filtertiprack_1000ul", "1"
    )
    plate = protocol.load_labware(
        "corning_96_wellplate_360ul_flat", "6"
    )
    pipette = protocol.load_instrument(
        "p1000_single_gen2", "right"
    )

    # Reference two opposite wells
    a1 = plate["A1"].top(z=2)
    h12 = plate["H12"].top(z=2)

    # Geometric center of the well array
    dx = (h12.point.x - a1.point.x) / 2
    dy = (h12.point.y - a1.point.y) / 2

    pipette.pick_up_tip(tips["A1"])

    for y, x in COORDS:
        target = a1.move(types.Point(
            x=dx + float(x),
            y=dy + float(y),
            z=0
        ))
        pipette.move_to(target)
        pipette.move_to(
            target.move(types.Point(z=10))
        )

    pipette.drop_tip()
