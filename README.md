# User Provisioning Toolkit

Onboard a new hire's account — username, temp password, group membership — and offboard a departing one, against a real directory, with every action logged.

> [!NOTE]
> This isn't based on any existing project or brief. I designed and built it myself. It's written against LDAP, the protocol Active Directory itself runs on, tested against a real OpenLDAP server in Docker, since a Windows domain controller isn't something I can spin up here. A real AD deployment would use the same operations (bind, add an entry, modify group membership) through AD's own extensions instead of plain LDAP — see Limitations.

## Why build this

"Set up this new hire" and "this person left, lock them out" are two of the most common help desk tickets there are, and both are really the same four operations every time: pick a username, set group membership, and flip it on or off. Writing that as code instead of clicking through a GUI each time is exactly the kind of small automation a help desk technician grows into writing.

## Run it

```bash
docker compose up -d --wait ldap
docker compose run --rm bootstrap
docker compose run --rm --no-deps toolkit pytest -q

docker compose run --rm --no-deps \
  -e LDAP_HOST=ldap://ldap -e LDAP_BIND_DN=cn=admin,dc=example,dc=test \
  -e LDAP_BIND_PASSWORD=admin -e LDAP_BASE_DN=dc=example,dc=test \
  toolkit provision onboard Jane Smith engineering "Software Engineer"
```

## What each piece does

| File | Job |
|---|---|
| `username.py` | First-initial + last-name, numbered on collision (`jsmith`, `jsmith2`, ...) |
| `password.py` | A one-time temp password, guaranteed one of each character class, no ambiguous `0/O/1/l/I` |
| `directory.py` | The only module that talks to LDAP: create a user, add/remove group membership, disable an account |
| `workflow.py` | `onboard()` / `offboard()` — ties the above together with department → group-membership rules |
| `audit.py` | Append-only JSON-lines log of every action |
| `cli.py` | `provision onboard` / `provision offboard` / `provision history` |

## Onboarding, including a name collision

![Onboarding Jane Smith then John Smith](screenshots/02-onboard.png)

Jane Smith gets `jsmith`. John Smith, also engineering, would collide on the same username — the toolkit notices the directory already has `jsmith` and gives him `jsmith2` instead, without either of them having to think about it.

## Offboarding

![Offboarding jsmith](screenshots/03-offboard.png)

Every group jsmith belonged to gets removed, the account is disabled, and the action lands in the audit log with the manager who was notified.

## Tests

![20 tests passing against real LDAP](screenshots/01-tests.png)

20 tests, run against an actual OpenLDAP server in Docker, not a mock: creating and finding a user, adding/removing group membership, disabling an account, the full onboard/offboard workflow including the username-collision case, plus pure-logic tests for the password generator and audit log.

## Not built (yet)

- Real Active Directory integration (this needs a Windows domain controller I don't have; LDAP is the closest portable equivalent)
- Self-service password reset
- Approval workflow before an offboard takes effect — right now any call to `offboard` acts immediately

## Limitations

- **This is LDAP, not AD.** A real AD deployment disables an account by flipping a bit in `userAccountControl`; plain OpenLDAP has no such flag, so this project marks a disabled account with a `description: disabled` attribute instead. The *operations* (bind, add, modify group membership) are the same ones AD uses under the hood; the specific attribute for "disabled" is not.
- Department → group mapping is a small hardcoded table (`engineering`, `sales`, `finance`). A real org's mapping would come from HR data, not be baked into the code.
- Temp passwords are printed to stdout for the demo. A real deployment would hand them off through a secure channel (a password manager, a one-time link), never a plain log.

## What I learned

The username collision case is easy to forget until it happens to someone named Smith. Writing `unique_username()` as its own small function, tested against a fake `exists()` check rather than a real directory, made it trivial to verify the "keep incrementing until free" logic without needing LDAP running at all — the directory-dependent tests only had to cover that the real `user_exists` check plugs into it correctly.
