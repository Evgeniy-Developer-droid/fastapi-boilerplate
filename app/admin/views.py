from sqladmin import ModelView

from app.models.session import UserSession
from app.models.user import User


class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.email, User.username, User.is_active, User.is_superuser, User.created_at]
    column_searchable_list = [User.email, User.username]
    column_sortable_list = [User.id, User.created_at]
    column_default_sort = [(User.created_at, True)]
    name = "User"
    name_plural = "Users"
    icon = "fa-solid fa-user"
    can_delete = True
    form_excluded_columns = [User.hashed_password]


class UserSessionAdmin(ModelView, model=UserSession):
    column_list = [
        UserSession.id,
        UserSession.user_id,
        UserSession.ip_address,
        UserSession.user_agent,
        UserSession.created_at,
        UserSession.expires_at,
    ]
    column_sortable_list = [UserSession.created_at, UserSession.expires_at]
    column_default_sort = [(UserSession.created_at, True)]
    name = "Session"
    name_plural = "Sessions"
    icon = "fa-solid fa-key"
    can_create = False
    can_edit = False
