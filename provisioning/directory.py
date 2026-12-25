"""
provisioning/directory.py

The only module that talks to the directory. It's written against
LDAP, the protocol Active Directory itself speaks under the hood, so
every operation here (bind, add an entry, modify group membership) is
the same operation a real AD deployment does — just over plain LDAP
instead of AD's extensions, which need a Windows domain controller
this project doesn't have.

A disabled account here gets a `description: disabled` marker rather
than AD's userAccountControl bit, since plain OpenLDAP has no
equivalent flag out of the box. See the README's Limitations section.
"""

from __future__ import annotations

from dataclasses import dataclass

from ldap3 import (
    ALL_ATTRIBUTES,
    MODIFY_ADD,
    MODIFY_DELETE,
    MODIFY_REPLACE,
    Connection,
    Server,
)


@dataclass
class DirectoryConfig:
    host: str
    bind_dn: str
    bind_password: str
    base_dn: str
    people_ou: str = "people"
    groups_ou: str = "groups"


class Directory:
    """A thin, typed wrapper around the ldap3 operations this project needs."""

    def __init__(self, config: DirectoryConfig) -> None:
        self.config = config
        server = Server(config.host)
        self.conn = Connection(server, config.bind_dn, config.bind_password, auto_bind=True)

    def people_base(self) -> str:
        return f"ou={self.config.people_ou},{self.config.base_dn}"

    def groups_base(self) -> str:
        return f"ou={self.config.groups_ou},{self.config.base_dn}"

    def user_dn(self, username: str) -> str:
        return f"uid={username},{self.people_base()}"

    def group_dn(self, group: str) -> str:
        return f"cn={group},{self.groups_base()}"

    def user_exists(self, username: str) -> bool:
        return self.get_user(username) is not None

    def get_user(self, username: str) -> dict | None:
        self.conn.search(self.user_dn(username), "(objectClass=*)", attributes=ALL_ATTRIBUTES)
        if not self.conn.entries:
            return None
        entry = self.conn.entries[0]
        return {attr: entry[attr].value for attr in entry.entry_attributes}

    def create_user(
        self,
        *,
        username: str,
        first_name: str,
        last_name: str,
        department: str,
        title: str,
        password: str,
    ) -> str:
        dn = self.user_dn(username)
        self.conn.add(
            dn,
            ["inetOrgPerson"],
            {
                "cn": f"{first_name} {last_name}",
                "sn": last_name,
                "givenName": first_name,
                "uid": username,
                "mail": f"{username}@example.test",
                "departmentNumber": department,
                "title": title,
                "userPassword": password,
            },
        )
        if not self.conn.result["result"] == 0:
            raise RuntimeError(f"Failed to create {dn}: {self.conn.result}")
        return dn

    def add_to_group(self, username: str, group: str) -> None:
        self.conn.modify(self.group_dn(group), {"member": [(MODIFY_ADD, [self.user_dn(username)])]})
        if self.conn.result["result"] not in (0, 20):  # 20 = attribute/value already exists
            raise RuntimeError(f"Failed to add {username} to {group}: {self.conn.result}")

    def remove_from_group(self, username: str, group: str) -> None:
        self.conn.modify(self.group_dn(group), {"member": [(MODIFY_DELETE, [self.user_dn(username)])]})

    def groups_for(self, username: str) -> list[str]:
        self.conn.search(self.groups_base(), f"(member={self.user_dn(username)})", attributes=["cn"])
        return [str(entry["cn"].value) for entry in self.conn.entries]

    def disable_user(self, username: str) -> None:
        self.conn.modify(self.user_dn(username), {"description": [(MODIFY_REPLACE, ["disabled"])]})

    def is_disabled(self, username: str) -> bool:
        user = self.get_user(username)
        return bool(user and user.get("description") == "disabled")
