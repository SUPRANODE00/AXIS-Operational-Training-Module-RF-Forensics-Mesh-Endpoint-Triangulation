#!/usr/bin/env python3
import math
import json
import time
import hashlib
from datetime import datetime, timezone

def rssi_to_distance(rssi, tx_power=-59, n=2.0):
    return 10 ** ((tx_power - rssi) / (10 * n))

def spherical_to_cartesian(r, theta_deg, phi_deg):
    theta_rad = math.radians(theta_deg)
    phi_rad = math.radians(phi_deg)
    x = r * math.sin(phi_rad) * math.cos(theta_rad)
    y = r * math.sin(phi_rad) * math.sin(theta_rad)
    z = r * math.cos(phi_rad)
    return round(x, 4), round(y, 4), round(z, 4)

def process_rf_frame(node_id, rssi, azimuth, elevation, payload=""):
    r = rssi_to_distance(rssi)
    x, y, z = spherical_to_cartesian(r, azimuth, elevation)
    timestamp_utc = datetime.now(timezone.utc).isoformat()
    epoch_ns = time.time_ns()
    
    payload_sha256 = hashlib.sha256(payload.encode('utf-8')).hexdigest()

    record = {
        "header": {
            "node_id": node_id,
            "timestamp_utc": timestamp_utc,
            "epoch_ns": epoch_ns,
            "chain_of_custody_sha256": payload_sha256
        },
        "rf_metrics": {
            "rssi_dbm": rssi,
            "azimuth_deg": azimuth,
            "elevation_deg": elevation,
            "radial_distance_m": round(r, 4)
        },
        "spatial_coordinates": {
            "vector": {"x": x, "y": y, "z": z}
        }
    }
    return record

if __name__ == "__main__":
    sample_log = process_rf_frame("AXIS-NODE-01", -68.5, 45.0, 60.0, "AXIS_PACKET_HEADER")
    print(json.dumps(sample_log, indent=2))
