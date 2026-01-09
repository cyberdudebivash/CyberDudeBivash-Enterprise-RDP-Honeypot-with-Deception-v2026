#!/usr/bin/env python3
"""
CyberDudeBivash Enterprise RDP Honeypot with Deception v2026.1

High-interaction, ethical RDP honeypot designed for authorized security research.
Zero-Trust: No real RDP, no command execution, no system exposure.

FREE MVP:
- Fake RDP service listener
- Attacker connection & behavior logging
- Deception responses
- JSON + HTML reports

PRO (future):
- AI TTP classification
- ATT&CK mapping
- Real-time alerts & dashboard
"""

import asyncio
import socket
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from pydantic import BaseModel
from jinja2 import Template

# ---------------- CONFIG ----------------
LISTEN_HOST = "0.0.0.0"
LISTEN_PORT = 3389
LOG_DIR = Path("rdp_honeypot_logs")
LOG_DIR.mkdir(exist_ok=True)

# Fake banners / deception strings
FAKE_RDP_BANNER = b"\x03\x00\x00\x13\x0e\xd0\x00\x00\x12\x34\x00\x02\x00\x08\x00\x03\x00\x00"
FAKE_USERS = ["Administrator", "ITSupport", "BackupAdmin"]
FAKE_FILES = ["C:\\Finance\\salary.xlsx", "C:\\Backups\\db_backup.bak"]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# ---------------- MODELS ----------------
class ConnectionEvent(BaseModel):
    timestamp: str
    source_ip: str
    source_port: int
    bytes_sent: int
    bytes_received: int
    notes: str

class HoneypotReport(BaseModel):
    total_connections: int
    events: List[ConnectionEvent]
    summary: Dict[str, int]

# ---------------- CORE LOGIC ----------------
events: List[ConnectionEvent] = []

async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    peer = writer.get_extra_info("peername")
    source_ip, source_port = peer[0], peer[1]
    logging.info(f"Incoming RDP connection from {source_ip}:{source_port}")

    bytes_received = 0
    bytes_sent = 0

    try:
        # Send fake RDP banner
        writer.write(FAKE_RDP_BANNER)
        await writer.drain()
        bytes_sent += len(FAKE_RDP_BANNER)

        # Read attacker data (no execution, just capture)
        data = await reader.read(4096)
        bytes_received += len(data)

        # Deception delay (waste attacker time)
        await asyncio.sleep(1.5)

        # Fake response (simulate auth failure / negotiation)
        fake_response = b"\x03\x00\x00\x0b\x06\xd0\x00\x00\x00\x00\x00"
        writer.write(fake_response)
        await writer.drain()
        bytes_sent += len(fake_response)

        note = "Fake RDP handshake completed. No real auth."

    except Exception as e:
        note = f"Error handled safely: {e}"
        logging.warning(note)

    finally:
        writer.close()
        await writer.wait_closed()

        event = ConnectionEvent(
            timestamp=datetime.utcnow().isoformat(),
            source_ip=source_ip,
            source_port=source_port,
            bytes_sent=bytes_sent,
            bytes_received=bytes_received,
            notes=note
        )
        events.append(event)
        logging.info(f"Connection logged from {source_ip}")

# ---------------- REPORTING ----------------
def generate_reports():
    summary = {}
    for e in events:
        summary[e.source_ip] = summary.get(e.source_ip, 0) + 1

    report = HoneypotReport(
        total_connections=len(events),
        events=events,
        summary=summary
    )

    # JSON report
    with open("rdp_honeypot_report.json", "w") as f:
        json.dump(report.model_dump(), f, indent=2)

    # HTML report
    html_template = """
    <html>
    <head>
        <title>CyberDudeBivash RDP Honeypot Report</title>
        <style>
            body { font-family: Arial; background: #f4f6f8; padding: 40px; }
            h1 { color: #0d47a1; }
            table { border-collapse: collapse; width: 100%; background: #fff; }
            th, td { border: 1px solid #ccc; padding: 10px; }
            th { background: #0d47a1; color: #fff; }
        </style>
    </head>
    <body>
        <h1>Enterprise RDP Honeypot Report v2026.1</h1>
        <p><strong>Total Connections:</strong> {{ total }}</p>

        <h2>Connection Events</h2>
        <table>
            <tr>
                <th>Timestamp</th>
                <th>Source IP</th>
                <th>Port</th>
                <th>Bytes In</th>
                <th>Bytes Out</th>
                <th>Notes</th>
            </tr>
            {% for e in events %}
            <tr>
                <td>{{ e.timestamp }}</td>
                <td>{{ e.source_ip }}</td>
                <td>{{ e.source_port }}</td>
                <td>{{ e.bytes_received }}</td>
                <td>{{ e.bytes_sent }}</td>
                <td>{{ e.notes }}</td>
            </tr>
            {% endfor %}
        </table>

        <footer style="margin-top:40px;text-align:center;">
            <p>CyberDudeBivash Pvt. Ltd. | Ethical Deception Research Only 🛡️</p>
        </footer>
    </body>
    </html>
    """

    html = Template(html_template).render(
        total=report.total_connections,
        events=report.events
    )

    with open("rdp_honeypot_report.html", "w") as f:
        f.write(html)

    logging.info("Reports generated: JSON + HTML")

# ---------------- MAIN ----------------
async def main():
    server = await asyncio.start_server(handle_client, LISTEN_HOST, LISTEN_PORT)
    addr = server.sockets[0].getsockname()
    logging.info(f"Enterprise RDP Honeypot listening on {addr}")

    try:
        async with server:
            await server.serve_forever()
    except KeyboardInterrupt:
        logging.info("Shutting down honeypot...")
        generate_reports()

if __name__ == "__main__":
    asyncio.run(main())
