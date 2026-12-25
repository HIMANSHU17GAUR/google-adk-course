"""Tools for the on call assistant."""

# Sample data. In a real company this comes from the monitoring system.
SERVICES = {
    'payments': {
        'state': 'degraded',
        'error_rate_percent': 7.4,
        'last_deploy': '18 minutes ago',
    },
    'orders': {
        'state': 'healthy',
        'error_rate_percent': 0.1,
        'last_deploy': '3 days ago',
    },
}


def get_service_health(service: str) -> dict:
    """Returns the current health of one service of the online shop.

    Use this tool for every question about the state of a service.

    Args:
        service: The name of the service, for example 'payments'.

    Returns:
        A dictionary with a status. On success it also has the state,
        the error rate in percent and the time of the last deployment.
    """
    name = service.strip().lower()

    if name not in SERVICES:
        return {
            'status': 'error',
            'message': f'There is no service with the name {name}.',
            'known_services': list(SERVICES),
        }

    return {'status': 'success', 'service': name, **SERVICES[name]}
