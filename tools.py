
def check_vpn_status() -> dict:
    """Check the current operational status of the VPN service."""

    return {
        "service": "VPN",
        "status": "operational",
        "active_connections": 142
    }


def check_server_status(server_name: str) -> dict:
    """
    Check the current status of a server.

    Args:
        server_name: Server name, such as database, web or email.
    """

    servers = {
        "database": "offline",
        "web": "operational",
        "email": "operational"
    }

    server_name = server_name.strip().lower()

    return {
        "server": server_name,
        "status": servers.get(server_name, "unknown")
    }

def get_ticket_details(ticket_id: str) -> dict:
    """
    Retrieve support ticket details by ticket ID.

    Args:
        ticket_id: Ticket identifier, such as INC001.
    """

    tickets = {
        "INC001": {
            "issue": "VPN connection failure",
            "priority": "High",
            "status": "In Progress"
        },
        "INC002": {
            "issue": "Database outage",
            "priority": "Critical",
            "status": "Draft"
        },
        "INC003": {
            "issue": "Email login failure",
            "priority": "Medium",
            "status": "Completed"
        }
    }

    ticket_id = ticket_id.strip().upper()

    ticket = tickets.get(ticket_id)

    if ticket is None:
        return {
            "ticket_id": ticket_id,
            "found": False,
            "error": "Ticket not found"
        }

    return {
        "ticket_id": ticket_id,
        "found": True,
        **ticket
    }