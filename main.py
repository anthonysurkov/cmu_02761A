import argparse
from pathlib import Path

from vision import bbox_detect
from camera import take_picture
from connection import compose_protocol_instance, OT2Connection


ROBOT_IP = "169.254.83.111"


def main():
    """Read user arguments"""
    parser = argparse.ArgumentParser()
    parser.add_argument("--cutting-protocol", type=Path, required=True)
    parser.add_argument("--lifting-protocol", type=Path, required=True)
    args = parser.parse_args()
    cutting_protocol_path = args.cutting_protocol
    lifting_protocol_path = args.lifting_protocol

    """Take image and compute bounding boxes, centroids of blue gel regions"""
    img_file = take_picture()
    bboxes = bbox_detect(img_file)
    ot2_handle = OT2Connection(ROBOT_IP)

    """Upload protocols to OT-2 and run in succession"""
    for bbox in bboxes:
        cutting_protocol = compose_protocol_instance(
            bbox,
            cutting_protocol_path
        )
        lifting_protocol = compose_protocol_instance(
            bbox[:2], # (centroid only)
            lifting_protocol_path
        )
        ot2_handle.run(cutting_protocol)
        ot2_handle.run(lifting_protocol)


if __name__ == "__main__":
    main()
