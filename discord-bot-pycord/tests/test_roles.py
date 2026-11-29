from types import SimpleNamespace

from template_bot import roles, storage


def make_role(role_id: int = 10, *, default: bool = False, managed: bool = False, **perms: bool) -> SimpleNamespace:
    return SimpleNamespace(
        id=role_id,
        is_default=lambda: default,
        managed=managed,
        permissions=SimpleNamespace(**perms),
    )


def test_nothing_is_self_assignable_by_default() -> None:
    assert not roles.is_self_assignable(1, make_role())


def test_opted_in_role_is_self_assignable() -> None:
    role = make_role()

    assert roles.add_self_role(1, role) is None
    assert roles.is_self_assignable(1, role)


def test_opt_in_is_per_guild() -> None:
    role = make_role()
    roles.add_self_role(1, role)

    assert not roles.is_self_assignable(2, role)


def test_other_roles_stay_out() -> None:
    roles.add_self_role(1, make_role(10))

    assert not roles.is_self_assignable(1, make_role(11))


def test_privileged_role_cannot_be_opted_in() -> None:
    for permission in roles.PRIVILEGED_PERMISSIONS:
        role = make_role(**{permission: True})

        assert roles.add_self_role(1, role) is not None, permission
        assert not roles.is_self_assignable(1, role), permission
    assert storage.get(1, roles.SELF_ROLES_KEY) is None


def test_everyone_and_managed_roles_are_refused() -> None:
    assert roles.add_self_role(1, make_role(default=True)) is not None
    assert roles.add_self_role(1, make_role(managed=True)) is not None


def test_role_that_gained_privileges_stops_being_self_assignable() -> None:
    role = make_role()
    roles.add_self_role(1, role)
    role.permissions.administrator = True

    assert not roles.is_self_assignable(1, role)


def test_adding_twice_keeps_one_entry() -> None:
    role = make_role()
    roles.add_self_role(1, role)
    roles.add_self_role(1, role)

    assert roles.self_role_ids(1) == [10]


def test_remove() -> None:
    role = make_role()
    roles.add_self_role(1, role)

    assert roles.remove_self_role(1, 10) is True
    assert roles.remove_self_role(1, 10) is False
    assert not roles.is_self_assignable(1, role)
