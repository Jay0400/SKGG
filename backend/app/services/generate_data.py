"""
01_generate_data.py
====================
Phase 1: Generate the baseline ontology (JSON) and the synthetic service
ticket dataset (CSV) for the SKGG prototype.

Hidden patterns embedded in the dataset:
  Pattern A (~40%): Error 503 + Memory_Error on DL380_Gen10 → DIMM_Module_Replacement
  Pattern B (~20%): Error 500 + RAID_Failure on DL380_Gen10 → RAID_Card_Replacement
  Pattern C (~15%): Error 504 + Network_Timeout on DL380_Gen10 → NIC_Driver_Update
  Noise   (~25%): Mixed issues (PSU, thermal, firmware) on various servers
"""

import json
import random
import csv
import os
import sys
from datetime import datetime, timedelta

# Add root folder to sys.path to resolve backend.app imports
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from backend.app.db.database import engine, SessionLocal, Base
from backend.app.db.models import Ticket

# ──────────────────────────────────────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────────────────────────────────────
RANDOM_SEED = 42
NUM_TICKETS = 120
DATA_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "data")
os.makedirs(DATA_DIR, exist_ok=True)

random.seed(RANDOM_SEED)


# ──────────────────────────────────────────────────────────────────────────────
# 1. Baseline Ontology
# ──────────────────────────────────────────────────────────────────────────────
ONTOLOGY = {
    "version": "1.0",
    "description": "Baseline ontology for IT Server Service Management",
    "entity_types": {
        "Hardware_Component": {
            "description": "Physical or logical hardware units in a server or network",
            "instances": [
                {"id": "DL380_Gen10", "label": "HP ProLiant DL380 Gen10", "vendor": "HPE"},
                {"id": "DIMM_Module", "label": "DDR4 ECC DIMM Memory Module", "vendor": "HPE/Various"},
                {"id": "RAID_Controller", "label": "Smart Array P408i-a RAID Controller", "vendor": "HPE"},
                {"id": "NIC", "label": "1GbE/10GbE Network Interface Card", "vendor": "Intel/Broadcom"},
                {"id": "PSU", "label": "800W Flex Slot Platinum Hot Plug Power Supply", "vendor": "HPE"},
                {"id": "CPU", "label": "Intel Xeon Scalable Processor", "vendor": "Intel"},
                {"id": "Motherboard", "label": "System Board / Baseboard", "vendor": "HPE"},
                {"id": "SSD_Drive", "label": "HPE 960GB SAS Mixed Use SFF SC DS SSD", "vendor": "HPE"},
                {"id": "Cooling_Fan", "label": "Hot-Plug Redundant Fan", "vendor": "HPE"},
                {"id": "iLO_Module", "label": "Integrated Lights-Out Management Module", "vendor": "HPE"}
            ]
        },
        "Service_Issue": {
            "description": "Categories of service problems observed in tickets",
            "instances": [
                {"id": "Memory_Error", "label": "Uncorrectable Memory Error / ECC Failure"},
                {"id": "RAID_Failure", "label": "RAID Array Degraded or Failed"},
                {"id": "Network_Timeout", "label": "Network Connectivity Timeout / Packet Loss"},
                {"id": "Thermal_Shutdown", "label": "Server Thermal Shutdown / Overheating"},
                {"id": "Boot_Failure", "label": "Server Fails to POST / OS Boot Failure"},
                {"id": "Power_Issue", "label": "Power Supply Fault / Fluctuation"},
                {"id": "Service_Unavailable", "label": "Application / HTTP Service Unavailable"},
                {"id": "Firmware_Corruption", "label": "Firmware Integrity Check Failure"},
                {"id": "iLO_Unreachable", "label": "iLO Management Interface Unreachable"},
                {"id": "CPU_Throttling", "label": "CPU Thermal Throttling Detected"}
            ]
        },
        "Error_Code": {
            "description": "HTTP or system error codes associated with service issues",
            "instances": [
                {"id": "Error_503", "label": "HTTP 503 Service Unavailable"},
                {"id": "Error_500", "label": "HTTP 500 Internal Server Error"},
                {"id": "Error_504", "label": "HTTP 504 Gateway Timeout"},
                {"id": "Error_408", "label": "HTTP 408 Request Timeout"},
                {"id": "Error_502", "label": "HTTP 502 Bad Gateway"},
                {"id": "BSOD_0x7E", "label": "BSOD Stop Code 0x0000007E"},
                {"id": "IML_1780", "label": "IML Event 1780: Drive Array Failure"},
                {"id": "POST_511", "label": "POST Error 511: Memory Error"},
                {"id": "iLO_Alert_2048", "label": "iLO Alert 2048: Fan Failure"},
                {"id": "SEL_DIMM_CE", "label": "SEL Event: DIMM Correctable Error"}
            ]
        },
        "Resolution_Action": {
            "description": "Actions taken to resolve service issues",
            "instances": [
                {"id": "DIMM_Module_Replacement", "label": "Replace Faulty DIMM Memory Module"},
                {"id": "RAID_Card_Replacement", "label": "Replace RAID Controller Card"},
                {"id": "NIC_Driver_Update", "label": "Update NIC Firmware and Drivers"},
                {"id": "Firmware_Update", "label": "Apply HPE SPP Firmware Bundle Update"},
                {"id": "PSU_Replacement", "label": "Replace Faulty Power Supply Unit"},
                {"id": "OS_Reinstall", "label": "Reinstall Operating System / Recovery"},
                {"id": "Server_Restart", "label": "Graceful Server Restart / Reboot"},
                {"id": "Thermal_Cleaning", "label": "Clean Heatsink / Replace Thermal Paste"},
                {"id": "iLO_Reset", "label": "Reset iLO Management Module"},
                {"id": "RAID_Rebuild", "label": "Initiate RAID Array Rebuild"}
            ]
        }
    },
    "baseline_relationships": [
        {"source": "Memory_Error", "target": "DIMM_Module", "relationship": "affects", "confidence": 1.0},
        {"source": "RAID_Failure", "target": "RAID_Controller", "relationship": "affects", "confidence": 1.0},
        {"source": "Network_Timeout", "target": "NIC", "relationship": "affects", "confidence": 1.0},
        {"source": "Error_503", "target": "Service_Unavailable", "relationship": "indicates", "confidence": 0.9},
        {"source": "Error_500", "target": "RAID_Failure", "relationship": "indicates", "confidence": 0.7},
        {"source": "DIMM_Module_Replacement", "target": "Memory_Error", "relationship": "resolves", "confidence": 1.0},
        {"source": "RAID_Card_Replacement", "target": "RAID_Failure", "relationship": "resolves", "confidence": 1.0},
        {"source": "NIC_Driver_Update", "target": "Network_Timeout", "relationship": "resolves", "confidence": 0.85}
    ]
}


# ──────────────────────────────────────────────────────────────────────────────
# 2. Ticket Templates
# ──────────────────────────────────────────────────────────────────────────────

# Pattern A: Memory / Error 503 (most prevalent — ~40%)
PATTERN_A_TEMPLATES = [
    {
        "subject": "DL380 Gen10 throwing Error 503 – Service Down",
        "description": (
            "Production HP ProLiant DL380 Gen10 server ({server_id}) is returning HTTP 503 "
            "Service Unavailable on all endpoints. IML logs show multiple Uncorrectable Memory Error "
            "events (POST Error 511) on DIMM slot {slot}. Server rebooted automatically after kernel "
            "panic. Memory scrub logs indicate a persistent ECC failure in the DDR4 module at slot {slot}. "
            "Application logs confirm service unavailability started at {time} UTC."
        ),
        "resolution": (
            "Identified faulty DIMM module in slot {slot} via HPE Memory Diagnostics. "
            "Performed DIMM_Module_Replacement with a certified DDR4 ECC RDIMM. "
            "Server returned to normal operation. Error 503 resolved. IML cleared."
        ),
        "error_codes": "Error_503, POST_511, SEL_DIMM_CE",
        "pattern": "A"
    },
    {
        "subject": "Critical: HTTP 503 loop on DL380 Gen10 – Memory Fault",
        "description": (
            "Server {server_id} (DL380 Gen10) is cycling with 503 errors. "
            "HPE iLO dashboard reports a Memory_Error alert on DIMM bank {slot}. "
            "Event viewer shows repeated uncorrectable ECC memory errors. "
            "System performance is severely degraded. Error Code: Error_503, SEL_DIMM_CE."
        ),
        "resolution": (
            "Ran HPE Insight Diagnostics memory test — DIMM slot {slot} failed. "
            "Replaced DIMM module. Cleared iLO alerts. Service restored. DIMM_Module_Replacement successful."
        ),
        "error_codes": "Error_503, SEL_DIMM_CE",
        "pattern": "A"
    },
    {
        "subject": "DL380 Gen10 memory ECC error causing 503 downtime",
        "description": (
            "Ticket raised for {server_id}. Server returned 503 until manual restart. "
            "IML event 1234: Uncorrectable Memory Error on DIMM slot {slot}. "
            "POST diagnostic error POST_511 observed on last boot. "
            "Memory scrubbing disabled after repeated correctable errors escalated."
        ),
        "resolution": (
            "Memory diagnostic confirmed bad DIMM at slot {slot}. "
            "DIMM_Module_Replacement performed. POST clean on restart. "
            "HTTP 503 no longer occurring. Monitoring in place."
        ),
        "error_codes": "Error_503, POST_511",
        "pattern": "A"
    }
]

# Pattern B: RAID / Error 500 (~20%)
PATTERN_B_TEMPLATES = [
    {
        "subject": "Error 500 on DL380 Gen10 – RAID Array Degraded",
        "description": (
            "Server {server_id} (DL380 Gen10) is returning HTTP 500 Internal Server Error. "
            "RAID Controller Smart Array P408i-a reports a degraded logical drive (IML_1780). "
            "One physical drive in RAID-5 array has failed. I/O errors in OS logs. "
            "Application database layer is inaccessible causing Error 500 responses."
        ),
        "resolution": (
            "Replaced failed physical drive. RAID array rebuild initiated successfully. "
            "RAID_Card_Replacement was also required as the controller reported persistent I/O errors "
            "post-rebuild. After controller swap, array rebuilt cleanly. Error 500 resolved."
        ),
        "error_codes": "Error_500, IML_1780",
        "pattern": "B"
    },
    {
        "subject": "DL380 Gen10 RAID failure – HTTP 500 degrading app",
        "description": (
            "{server_id} RAID array in a degraded state. Smart Array controller log shows IML_1780. "
            "Application returning Error_500. Drive bay {slot} physical disk showing predictive failure. "
            "RAID cache battery also drained — controller operating in write-through mode."
        ),
        "resolution": (
            "Replaced degraded disk in bay {slot}. Replaced RAID_Controller due to persistent cache errors. "
            "RAID_Card_Replacement and RAID_Rebuild performed. Full array restored. HTTP 500 cleared."
        ),
        "error_codes": "Error_500, IML_1780",
        "pattern": "B"
    }
]

# Pattern C: NIC / Error 504 (~15%)
PATTERN_C_TEMPLATES = [
    {
        "subject": "Gateway timeout Error 504 – NIC issue on DL380 Gen10",
        "description": (
            "Server {server_id} (DL380 Gen10) experiencing intermittent HTTP 504 Gateway Timeout errors. "
            "Network packet loss detected on eth0. NIC teaming bond broken. "
            "Driver logs show Intel NIC firmware assertion failures. Error_504 and Error_408 observed."
        ),
        "resolution": (
            "NIC_Driver_Update applied from HPE Service Pack. Reconfigured NIC teaming. "
            "Network packet loss resolved. Error 504 no longer occurring. Monitoring confirmed stable."
        ),
        "error_codes": "Error_504, Error_408",
        "pattern": "C"
    },
    {
        "subject": "DL380 Gen10 – NIC firmware causing 504 timeouts",
        "description": (
            "{server_id} reporting repeated 504 errors. NIC bond degraded — one member down. "
            "Broadcom NIC log shows firmware version mismatch. Network_Timeout affecting upstream load balancer. "
            "Error_504 logged in application gateway."
        ),
        "resolution": (
            "Applied NIC_Driver_Update with latest Broadcom firmware. Re-established NIC bond. "
            "Gateway 504 errors resolved. iLO confirmed all network adapters healthy."
        ),
        "error_codes": "Error_504",
        "pattern": "C"
    }
]

# Noise: Mixed issues (~25%)
NOISE_TEMPLATES = [
    {
        "subject": "DL380 Gen10 thermal shutdown – overheating",
        "description": (
            "Server {server_id} experienced an automatic thermal shutdown. "
            "iLO Alert 2048 (Fan Failure) logged. Server room ambient temperature elevated to {temp}°C. "
            "Heatsink dust accumulation found. CPU throttling observed prior to shutdown."
        ),
        "resolution": (
            "Performed Thermal_Cleaning on CPU heatsink and replaced blocked fans. "
            "Server ambient temperature back to 22°C. Thermal_Cleaning and Firmware_Update applied."
        ),
        "error_codes": "iLO_Alert_2048",
        "pattern": "noise"
    },
    {
        "subject": "Power supply fault on DL380 Gen10",
        "description": (
            "Server {server_id} showing PSU fault LED. Redundant PSU unit failed. "
            "Power_Issue alert in iLO event log. Server running on single PSU — no redundancy. "
            "Risk of full outage if remaining PSU fails."
        ),
        "resolution": (
            "PSU_Replacement performed. New 800W Flex Slot PSU installed. "
            "Redundancy restored. Server_Restart performed to clear IML alerts."
        ),
        "error_codes": "BSOD_0x7E",
        "pattern": "noise"
    },
    {
        "subject": "iLO unreachable on DL380 Gen10 – management access lost",
        "description": (
            "iLO interface for {server_id} not responding. Cannot access remote console. "
            "iLO_Unreachable and iLO_Alert_2048 logged. Management network isolated. "
            "Firmware version shows iLO 5 on old image."
        ),
        "resolution": (
            "iLO_Reset performed via physical iLO reset button. Firmware_Update applied to iLO 5 "
            "latest image. Management network restored. Remote console accessible."
        ),
        "error_codes": "iLO_Alert_2048",
        "pattern": "noise"
    },
    {
        "subject": "OS boot failure on DL380 Gen10 after firmware update",
        "description": (
            "Server {server_id} failed to boot after planned firmware upgrade. "
            "POST diagnostic passing but OS unable to mount root volume. "
            "Boot_Failure and BSOD_0x7E in system logs. RAID array shows no degradation."
        ),
        "resolution": (
            "OS_Reinstall performed from recovery media. Previous Firmware_Update rolled back. "
            "OS restored successfully. Server back online. Root cause: firmware incompatibility."
        ),
        "error_codes": "BSOD_0x7E, POST_511",
        "pattern": "noise"
    },
    {
        "subject": "Intermittent Error 502 on DL380 Gen10 application server",
        "description": (
            "Application on {server_id} returning HTTP 502 Bad Gateway intermittently. "
            "Load balancer health checks failing. Application process crashing due to out-of-memory. "
            "Error_502 and Error_503 in gateway logs."
        ),
        "resolution": (
            "Increased JVM heap allocation. Performed Server_Restart. "
            "Root cause traced to memory leak in application — patched and redeployed. "
            "Error 502 resolved. Monitoring added."
        ),
        "error_codes": "Error_502, Error_503",
        "pattern": "noise"
    }
]

SERVER_IDS = [f"SRV-DL380-{str(i).zfill(3)}" for i in range(1, 31)]
DIMM_SLOTS = ["A1", "A2", "B1", "B2", "C1", "C2", "D1", "D2"]
DRIVE_BAYS = ["1", "2", "3", "4", "5", "6"]
TEMPS = [35, 38, 40, 42, 45, 48]


def _fill_template(tmpl: dict, idx: int) -> dict:
    """Fill in template placeholders with randomised values."""
    server_id = random.choice(SERVER_IDS)
    slot = random.choice(DIMM_SLOTS)
    drive_bay = random.choice(DRIVE_BAYS)
    temp = random.choice(TEMPS)
    base_dt = datetime(2025, 1, 1, 8, 0, 0) + timedelta(days=idx * 3, hours=random.randint(0, 23))
    time_str = base_dt.strftime("%Y-%m-%d %H:%M")

    desc = tmpl["description"].format(
        server_id=server_id, slot=slot, time=time_str, temp=temp
    )
    res = tmpl["resolution"].format(
        server_id=server_id, slot=slot, time=time_str
    )
    return {
        "ticket_id": f"TKT-{str(idx + 1000).zfill(5)}",
        "created_date": base_dt.strftime("%Y-%m-%dT%H:%M:%S"),
        "server_id": server_id,
        "Subject": tmpl["subject"].replace("{server_id}", server_id),
        "Description": desc,
        "Resolution_Summary": res,
        "Error_Codes": tmpl["error_codes"],
        "pattern_label": tmpl["pattern"]
    }


def generate_tickets(n: int) -> list:
    """Generate n service tickets following the pattern distribution."""
    tickets = []
    idx = 0

    # Pattern A: ~40% → 48 tickets
    for i in range(48):
        tmpl = random.choice(PATTERN_A_TEMPLATES)
        tickets.append(_fill_template(tmpl, idx))
        idx += 1

    # Pattern B: ~20% → 24 tickets
    for i in range(24):
        tmpl = random.choice(PATTERN_B_TEMPLATES)
        tickets.append(_fill_template(tmpl, idx))
        idx += 1

    # Pattern C: ~15% → 18 tickets
    for i in range(18):
        tmpl = random.choice(PATTERN_C_TEMPLATES)
        tickets.append(_fill_template(tmpl, idx))
        idx += 1

    # Noise: remaining → 30 tickets
    remaining = n - len(tickets)
    for i in range(remaining):
        tmpl = random.choice(NOISE_TEMPLATES)
        tickets.append(_fill_template(tmpl, idx))
        idx += 1

    random.shuffle(tickets)
    return tickets


# ──────────────────────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────────────────────
def main():
    # 1. Initialize SQLite Database
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # 2. Save ontology
    ontology_path = os.path.join(DATA_DIR, "ontology.json")
    with open(ontology_path, "w", encoding="utf-8") as f:
        json.dump(ONTOLOGY, f, indent=2)
    print(f"[✓] Ontology saved → {ontology_path}")

    # 3. Generate and save tickets
    tickets = generate_tickets(NUM_TICKETS)
    csv_path = os.path.join(DATA_DIR, "service_tickets.csv")
    fieldnames = ["ticket_id", "created_date", "server_id", "Subject",
                  "Description", "Resolution_Summary", "Error_Codes", "pattern_label"]
    
    # Write to CSV
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(tickets)
    print(f"[✓] Dataset saved → {csv_path} ({len(tickets)} rows)")

    # Insert into SQLite Database
    db.query(Ticket).delete() # clear existing to prevent unique constraint failure
    for row in tickets:
        db_ticket = Ticket(
            ticket_id=row["ticket_id"],
            server_id=row["server_id"],
            pattern_category=row["pattern_label"],
            subject=row["Subject"],
            description=row["Description"],
            resolution_summary=row["Resolution_Summary"],
            error_codes=row["Error_Codes"]
        )
        db.add(db_ticket)
    db.commit()
    print(f"[✓] Data persisted to SQLite (skgg.db) → {db.query(Ticket).count()} mapped rows")
    db.close()

    # Pattern distribution summary
    from collections import Counter
    counts = Counter(t["pattern_label"] for t in tickets)
    print(f"\n    Pattern distribution:")
    for pat, cnt in sorted(counts.items()):
        print(f"      {pat:10s}: {cnt:3d} tickets ({cnt/len(tickets)*100:.1f}%)")


if __name__ == "__main__":
    main()
