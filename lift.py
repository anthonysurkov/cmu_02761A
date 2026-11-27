import json
from opentrons import protocol_api, types

# 11/18: Depth is good, Y needs to be lower

metadata = {
    "protocolName": "Cut pipette again 7 -31z -2y -20x 50RS 650uL 150AG 11-23",
    "created": "2026-11-11T17:14:51.144Z",
    "internalAppBuildDate": "Thu, 13 Aug 2026 17:57:06 GMT",
    "lastModified": "2026-11-11T17:21:31.111Z",
    "protocolDesigner": "26.6.0",
    "source": "Protocol Designer",
}

requirements = {"robotType": "OT-2", "apiLevel": "2.28"}

def run(protocol: protocol_api.ProtocolContext) -> None:
    """Lift one piece at the injected BBOX center (cy, cx) in mm."""
    cy, cx = BBOX
    # Load Labware:
    tip_rack_1 = protocol.load_labware(
        "opentrons_96_filtertiprack_1000ul",
        location="1",
        namespace="opentrons",
        version=1,
    )
    reservoir_1 = protocol.load_labware(
        "agilent_1_reservoir_290ml",
        location="2",
        namespace="opentrons",
        version=5,
    )
    reservoir_2 = protocol.load_labware(
        "agilent_1_reservoir_290ml",
        location="4",
        namespace="opentrons",
        version=5,
    )

    # Load Pipettes:
    pipette_right = protocol.load_instrument("p1000_single", "right")

    # Define Liquids:
    liquid_1 = protocol.define_liquid(
        "Gel",
        display_color="#b925ff",
    )

    # Load Liquids:
    reservoir_1.load_liquid(
        wells=["A1"],
        liquid=liquid_1,
        volume=290000,
    )

    # PROTOCOL STEPS

    # Step 1: transfer
    pipette_right.transfer_with_liquid_class(
        volume=650,
        source=[reservoir_1["A1"]],
        dest=[reservoir_2["A1"]],
        new_tip="once",
        trash_location=protocol.fixed_trash,
        keep_last_tip=True,
        tip_racks=[tip_rack_1],
        liquid_class=protocol.define_liquid_class(
            name="transfer_step_1",
            properties={"p1000_single": {"opentrons/opentrons_96_filtertiprack_1000ul/1": {
                "aspirate": {
                    "aspirate_position": {
                        "offset": {"x": cx, "y": cy, "z": -31},
                        "position_reference": "well-bottom",
                    },
                    "flow_rate_by_volume": [(0, 2471)],
                    "pre_wet": False,
                    "correction_by_volume": [(0, 0)],
                    "delay": {"enabled": False},
                    "mix": {"enabled": False},
                    "submerge": {
                        "delay": {"enabled": False},
                        "speed": 125,
                        "start_position": {
                            "offset": {"x": 0, "y": 0, "z": 2},
                            "position_reference": "well-top",
                        },
                    },
                    "retract": {
                        "air_gap_by_volume": [(0, 150)],
                        "delay": {"enabled": False},
                        "end_position": {
                            "offset": {"x": 0, "y": 0, "z": 2},
                            "position_reference": "well-top",
                        },
                        "speed": 50,
                        "touch_tip": {"enabled": False},
                    },
                },
                "dispense": {
                    "dispense_position": {
                        "offset": {"x": 0, "y": 0, "z": 1},
                        "position_reference": "well-bottom",
                    },
                    "flow_rate_by_volume": [(0, 2453)],
                    "delay": {"enabled": False},
                    "submerge": {
                        "delay": {"enabled": False},
                        "speed": 125,
                        "start_position": {
                            "offset": {"x": 0, "y": 0, "z": 2},
                            "position_reference": "well-top",
                        },
                    },
                    "retract": {
                        "air_gap_by_volume": [(0, 0)],
                        "delay": {"enabled": False},
                        "end_position": {
                            "offset": {"x": 0, "y": 0, "z": 2},
                            "position_reference": "well-top",
                        },
                        "speed": 125,
                        "touch_tip": {"enabled": False},
                        "blowout": {
                            "enabled": True,
                            "location": "destination",
                            "flow_rate": 2545,
                            "blowout_position": {
                                "offset": {"x": 0, "y": 0, "z": 1},
                                "position_reference": "well-top",
                            },
                        },
                    },
                    "correction_by_volume": [(0, 0)],
                    "push_out_by_volume": [(0, 0)],
                    "mix": {"enabled": False},
                },
            }}},
        ),
    )
    pipette_right.drop_tip()

DESIGNER_APPLICATION = """{"robot":{"model":"OT-2 Standard"},"designerApplication":{"name":"opentrons/protocol-designer","version":"2606.0.0","data":{"pipetteTiprackAssignments":{"c61a323b-7f3a-4926-900e-55484903d561":["opentrons/opentrons_96_filtertiprack_1000ul/1"]},"dismissedWarnings":{"form":[],"timeline":[]},"ingredients":{"0":{"displayName":"Gel","displayColor":"#b925ff","description":null,"liquidGroupId":"0"}},"ingredLocations":{"6d9ac992-e716-433c-b9d8-e76b67d72dc0:opentrons/agilent_1_reservoir_290ml/5":{"A1":{"0":{"volume":290000}}}},"savedStepForms":{"__INITIAL_DECK_SETUP_STEP__":{"stepType":"manualIntervention","id":"__INITIAL_DECK_SETUP_STEP__","labwareLocationUpdate":{"7210d99b-225b-41b7-a982-d335a61b4f73:opentrons/opentrons_96_filtertiprack_1000ul/1":"1","6d9ac992-e716-433c-b9d8-e76b67d72dc0:opentrons/agilent_1_reservoir_290ml/5":"2","66fc7fcd-c85d-42d6-971a-f7d58a0e9216:opentrons/agilent_1_reservoir_290ml/5":"4"},"pipetteLocationUpdate":{"c61a323b-7f3a-4926-900e-55484903d561":"right"},"moduleLocationUpdate":{},"moduleStateUpdate":{},"trashBinLocationUpdate":{"488be029-02d1-4263-a238-9d3e7e3659ac:trashBin":"cutout12"},"wasteChuteLocationUpdate":{},"stagingAreaLocationUpdate":{},"gripperLocationUpdate":{}},"213f70d7-6dc4-49da-a622-8fc498761130":{"id":"213f70d7-6dc4-49da-a622-8fc498761130","stepType":"moveLiquid","stepName":"transfer","stepDetails":"","stepNumber":0,"aspirate_airGap_checkbox":true,"aspirate_airGap_volume":"50","aspirate_delay_checkbox":false,"aspirate_delay_seconds":"1","aspirate_flowRate":"2471","aspirate_labware":"6d9ac992-e716-433c-b9d8-e76b67d72dc0:opentrons/agilent_1_reservoir_290ml/5","aspirate_mix_checkbox":false,"aspirate_mix_times":"","aspirate_mix_volume":null,"aspirate_mmFromBottom":26,"aspirate_position_reference":"well-bottom","aspirate_retract_delay_seconds":"0","aspirate_retract_mmFromBottom":2,"aspirate_retract_speed":"125","aspirate_retract_x_position":0,"aspirate_retract_y_position":0,"aspirate_retract_position_reference":"well-top","aspirate_submerge_delay_seconds":"0","aspirate_submerge_speed":"125","aspirate_submerge_mmFromBottom":2,"aspirate_submerge_x_position":0,"aspirate_submerge_y_position":0,"aspirate_submerge_position_reference":"well-top","aspirate_touchTip_checkbox":false,"aspirate_touchTip_mmFromTop":null,"aspirate_touchTip_speed":60,"aspirate_touchTip_mmFromEdge":0,"aspirate_wellOrder_first":"t2b","aspirate_wellOrder_second":"l2r","aspirate_wells_grouped":false,"aspirate_wells":["A1"],"aspirate_x_position":-30,"aspirate_y_position":0,"blowout_checkbox":true,"blowout_flowRate":"2545","blowout_location":"dest_well","blowout_mmFromBottom":null,"blowout_x_position":null,"blowout_y_position":null,"blowout_position_reference":"well-top","changeTip":"once","conditioning_checkbox":false,"conditioning_volume":null,"dispense_airGap_checkbox":false,"dispense_airGap_volume":"","dispense_delay_checkbox":false,"dispense_delay_seconds":"1","dispense_flowRate":"2453","dispense_labware":"66fc7fcd-c85d-42d6-971a-f7d58a0e9216:opentrons/agilent_1_reservoir_290ml/5","dispense_mix_checkbox":false,"dispense_mix_times":"","dispense_mix_volume":null,"dispense_mmFromBottom":null,"dispense_position_reference":"well-bottom","dispense_retract_delay_seconds":"0","dispense_retract_mmFromBottom":2,"dispense_retract_speed":"125","dispense_retract_x_position":0,"dispense_retract_y_position":0,"dispense_retract_position_reference":"well-top","dispense_submerge_delay_seconds":"0","dispense_submerge_speed":"125","dispense_submerge_mmFromBottom":2,"dispense_submerge_x_position":0,"dispense_submerge_y_position":0,"dispense_submerge_position_reference":"well-top","dispense_touchTip_checkbox":false,"dispense_touchTip_mmFromTop":null,"dispense_touchTip_speed":60,"dispense_touchTip_mmFromEdge":0,"dispense_wellOrder_first":"t2b","dispense_wellOrder_second":"l2r","dispense_wells":["A1"],"dispense_x_position":0,"dispense_y_position":0,"disposalVolume_checkbox":true,"disposalVolume_volume":null,"dropTip_location":"488be029-02d1-4263-a238-9d3e7e3659ac:trashBin","liquidClassesSupported":true,"liquidClass":"none","nozzles":"ALL","path":"single","pipette":"c61a323b-7f3a-4926-900e-55484903d561","preWetTip":false,"primaryNozzle":"A1","pushOut_checkbox":false,"pushOut_volume":"127.2","tipRack":"opentrons/opentrons_96_filtertiprack_1000ul/1","tip_tracking":"automatic","tiprack_selected":null,"tips_selected":[],"volume":"950"}},"orderedStepIds":["213f70d7-6dc4-49da-a622-8fc498761130"],"pipettes":{"c61a323b-7f3a-4926-900e-55484903d561":{"pipetteName":"p1000_single"}},"modules":{},"labware":{"7210d99b-225b-41b7-a982-d335a61b4f73:opentrons/opentrons_96_filtertiprack_1000ul/1":{"displayName":"Opentrons OT-2 96 Filter Tip Rack 1000 µL","labwareDefURI":"opentrons/opentrons_96_filtertiprack_1000ul/1"},"6d9ac992-e716-433c-b9d8-e76b67d72dc0:opentrons/agilent_1_reservoir_290ml/5":{"displayName":"Agilent 1 Well Reservoir 290 mL","labwareDefURI":"opentrons/agilent_1_reservoir_290ml/5"},"66fc7fcd-c85d-42d6-971a-f7d58a0e9216:opentrons/agilent_1_reservoir_290ml/5":{"displayName":"Agilent 1 Well Reservoir 290 mL","labwareDefURI":"opentrons/agilent_1_reservoir_290ml/5"}}}},"metadata":{"protocolName":"Cut pipette again","author":"","description":"","source":"Protocol Designer","created":1794417291144,"lastModified":1794417691111}}"""
