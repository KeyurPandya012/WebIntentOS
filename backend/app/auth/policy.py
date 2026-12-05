"""Explicit permission sets. Scope filtering is additionally required for support."""
COMMON = {'dashboard.read', 'products.read', 'inventory.read', 'orders.read', 'payments.read', 'audit.read'}
PERMISSIONS = {
    'administrator': COMMON | {'customers.read', 'tickets.read', 'tickets.assign', 'reports.read', 'reports.export', 'payments.refund', 'users.manage'},
    'operations_manager': COMMON | {'customers.read', 'tickets.read', 'tickets.assign', 'reports.read', 'reports.export', 'payments.refund'},
    'support_agent': COMMON | {'customers.read', 'tickets.read'},
    'analyst': COMMON | {'reports.read', 'reports.export'},
}


def allowed(role: str, permission: str):
    return permission in PERMISSIONS.get(role, set())
