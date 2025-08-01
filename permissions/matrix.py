from invitation_system.models import ROLE_ADMIN, ROLE_EDITOR, ROLE_VIEWER

PERMISSION_MATRIX = {
    'core': {
        'invitation': {
            ROLE_ADMIN: ['create', 'cancel', 'read'],
            ROLE_EDITOR: ['create', 'read'],
            ROLE_VIEWER: ['read'],
        },
    }
}
