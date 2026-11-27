from opentrons import protocol_api, types

metadata = {
    "protocolName": "cut gel with pipette w/ jiggle and pickup 10 11-23",
    "description": "Plunge a pipette tip into a gel, trace a rectangle, and retract.",
    "source": "Edited from Protocol Designer export",
}

requirements = {"robotType": "OT-2", "apiLevel": "2.28"}

# ---------------------------------------------------------------------------
# CUT PARAMETERS (all in mm) -- measure and adjust these for your gel/labware
# ---------------------------------------------------------------------------
# Height of the tip end above the BOTTOM of the labware well while cutting.
# The gel surface must be higher than this. Keep it > 0 so the tip never
# crashes into the labware floor (1-2 mm leaves a thin uncut layer).
CUT_Z_FROM_BOTTOM = 14.5

# Height above the TOP of the well used for travelling to the cut location
# (must clear the gel and labware walls).
SAFE_Z_ABOVE_TOP = 18

# Tip speeds (mm/s). Slow speeds reduce tearing and tip bending in the gel.
PLUNGE_SPEED = 9.0
CUT_SPEED = 8.0
RETRACT_SPEED = 10.0

# Jiggle step: after the rectangle is cut, the tip walks back along each of the
# four cut edges and rocks side to side (perpendicular to the cut) to widen the
# slit and break the friction between the cut-out piece and the surrounding gel.
JIGGLE_AMPLITUDE = 0.5   # mm each side of the cut line (total travel = 2x this)
JIGGLE_REPS = 3          # back-and-forth rocks at each stop along an edge
JIGGLE_SPACING = 2.5     # mm between stops along each edge
JIGGLE_SPEED = 8.0       # mm/s


def run(protocol: protocol_api.ProtocolContext) -> None:
    """Cut the injected BBOX: (cy, cx, half_height, half_width) in mm."""
    center_offset_y, center_offset_x, half_height, half_width = BBOX
    cut_width_x = 2 * half_width
    cut_length_y = 2 * half_height
    # Load Labware:
    tip_rack_1 = protocol.load_labware(
        "opentrons_96_filtertiprack_200ul",
        location="1",
        label="Opentrons OT-2 96 Filter Tip Rack 200 µL (1)",
        namespace="opentrons",
        version=1,
    )
    # Labware holding the gel (the gel sits in well A1)
    reservoir_1 = protocol.load_labware(
        "agilent_1_reservoir_290ml",
        location="2",
        namespace="opentrons",
        version=5,
    )

    # Load Pipettes:
    pipette_left = protocol.load_instrument("p300_single_gen2", "left")

    well = reservoir_1["A1"]

    # --- Sanity checks so a typo in the parameters can't crash the tip ---
    if CUT_Z_FROM_BOTTOM <= 0:
        raise ValueError("CUT_Z_FROM_BOTTOM must be > 0 to avoid hitting the labware floor.")
    if CUT_Z_FROM_BOTTOM >= well.depth:
        raise ValueError("CUT_Z_FROM_BOTTOM is at/above the top of the well; no cut would occur.")
    half_x_limit = well.length / 2 if well.length else None
    half_y_limit = well.width / 2 if well.width else None
    if half_x_limit and half_y_limit:
        max_x = abs(center_offset_x) + cut_width_x / 2 + JIGGLE_AMPLITUDE
        max_y = abs(center_offset_y) + cut_length_y / 2 + JIGGLE_AMPLITUDE
        if max_x >= half_x_limit or max_y >= half_y_limit:
            raise ValueError("Cut rectangle extends beyond the well walls.")

    # Corners of the rectangle, relative to the well center. The path starts and
    # ends at the same corner so the rectangle is fully closed.
    hx = cut_width_x / 2
    hy = cut_length_y / 2
    corners = [
        (-hx, -hy),
        (hx, -hy),
        (hx, hy),
        (-hx, hy),
        (-hx, -hy),  # back to start to close the cut
    ]

    def at_depth(dx: float, dy: float) -> types.Location:
        """Point at cutting depth, offset (dx, dy) from the center of the well."""
        return well.bottom(z=CUT_Z_FROM_BOTTOM).move(
            types.Point(x=center_offset_x + dx, y=center_offset_y + dy)
        )

    def above(dx: float, dy: float) -> types.Location:
        """Point at safe travel height, offset (dx, dy) from the center of the well."""
        return well.top(z=SAFE_Z_ABOVE_TOP).move(
            types.Point(x=center_offset_x + dx, y=center_offset_y + dy)
        )

    # PROTOCOL STEPS

    pipette_left.pick_up_tip(location=tip_rack_1)

    # Define four corners
    x1 = (-hx, -hy)
    x2 = (hx, -hy)
    x3 = (hx, hy)
    x4 = (-hx, hy)

    start_x, start_y = corners[0]

    def cut_segment(start, end):
        """
        Cut one straight segment, jiggle along the cut,
        and retract before repositioning.
        """

        sx, sy = start
        ex, ey = end

        # Calculate direction and length of cut
        dx = ex - sx
        dy = ey - sy
        edge_len = (dx**2 + dy**2)**0.5

        # Unit perpendicular vector for jiggle
        nx = -dy / edge_len
        ny = dx / edge_len

        # Number of jiggle stops
        n_stops = max(1, round(edge_len / JIGGLE_SPACING))

        # 1. Move above starting point
        pipette_left.move_to(above(sx, sy))

        # 2. Plunge into gel
        pipette_left.move_to(
            at_depth(sx, sy),
            force_direct=True,
            speed=PLUNGE_SPEED
        )

        # 3. Straight cut from start to end
        pipette_left.move_to(
            at_depth(ex, ey),
            force_direct=True,
            speed=CUT_SPEED
        )

        '''
        # 4. Jiggle along the cut edge
        # Walk back along the edge while rocking perpendicular
        for k in range(n_stops + 1):

            t = 1 - (k / n_stops)

            px = sx + dx * t
            py = sy + dy * t

            # Move to current position on cut line
            pipette_left.move_to(
                at_depth(px, py),
                force_direct=True,
                speed=CUT_SPEED
            )

            # Rock perpendicular to cut
            for _ in range(JIGGLE_REPS):

                pipette_left.move_to(
                    at_depth(
                        px + nx * JIGGLE_AMPLITUDE,
                        py + ny * JIGGLE_AMPLITUDE
                    ),
                    force_direct=True,
                    speed=JIGGLE_SPEED
                )

                pipette_left.move_to(
                    at_depth(
                        px - nx * JIGGLE_AMPLITUDE,
                        py - ny * JIGGLE_AMPLITUDE
                    ),
                    force_direct=True,
                    speed=JIGGLE_SPEED
                )

            # Return to center of cut
            pipette_left.move_to(
                at_depth(px, py),
                force_direct=True,
                speed=JIGGLE_SPEED
            )
        '''
        # 5. Retract completely out of gel
        pipette_left.move_to(
            above(sx, sy),
            force_direct=True,
            speed=RETRACT_SPEED
        )

    # -----------------------------------------
    # CUT 1: x1 -> x2
    # -----------------------------------------
    cut_segment(x1, x2)

    # -----------------------------------------
    # CUT 2: x3 -> x2
    # -----------------------------------------
    cut_segment(x3, x2)

    # -----------------------------------------
    # CUT 3: x4 -> x3
    # -----------------------------------------
    cut_segment(x4, x3)

    # -----------------------------------------
    # CUT 4: Last side, midpoint outward
    # -----------------------------------------

    midpoint = (
        (x4[0] + x1[0]) / 2,
        (x4[1] + x1[1]) / 2
    )

    # First half: midpoint -> x4
    cut_segment(midpoint, x4)

    # Second half: midpoint -> x1
    cut_segment(midpoint, x1)

     # 4. Jiggle along each side of the cut to loosen the piece. The tip is still
    #    at the start corner, and the edges are walked in the same order as the
    #    cut, so the last edge finishes back at the start corner.
    edge_normals = [(0, -1), (1, 0), (0, 1), (-1, 0)]  # outward normal of each edge
    for (x0, y0), (x1, y1), (nx, ny) in zip(corners[:-1], corners[1:], edge_normals):
        edge_len = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        n_stops = max(1, round(edge_len / JIGGLE_SPACING))
        for k in range(n_stops + 1):
            t = k / n_stops
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            # Slide along the cut line to this stop
            pipette_left.move_to(at_depth(px, py), force_direct=True, speed=CUT_SPEED)
            # Rock perpendicular to the cut: toward the outside, then the piece
            for _ in range(JIGGLE_REPS):
                pipette_left.move_to(
                    at_depth(px + nx * JIGGLE_AMPLITUDE, py + ny * JIGGLE_AMPLITUDE),
                    force_direct=True,
                    speed=JIGGLE_SPEED,
                )
                pipette_left.move_to(
                    at_depth(px - nx * JIGGLE_AMPLITUDE, py - ny * JIGGLE_AMPLITUDE),
                    force_direct=True,
                    speed=JIGGLE_SPEED,
                )
            # Re-center on the cut line before moving on
            pipette_left.move_to(at_depth(px, py), force_direct=True, speed=JIGGLE_SPEED)

    # 5. Retract straight up out of the gel (same x/y as the last point).
    pipette_left.move_to(above(start_x, start_y), force_direct=True, speed=RETRACT_SPEED)

    pipette_left.drop_tip()

    # Drop tip
    #pipette_left.drop_tip()


