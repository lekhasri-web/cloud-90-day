# Network Troubleshooting Runbook

**Use when:** a website, service or port isn't reachable from a Linux (EC2) instance.
**Rule:** work bottom to top. Stop at the first step that fails. Change one thing at a time. Don't use `curl -s` while debugging, because it hides errors.

## 1. The ladder

| Step | Question | Command | If it fails |
|---|---|---|---|
| 1 | Is my network working? | `ping -c 2 8.8.8.8` | Network or routing problem |
| 2 | Does the name resolve? | `dig <name> @8.8.8.8 +short` | Name or domain problem |
| 3 | Do programs get the same answer? | `getent hosts <name>` | If it differs from step 2, a local override exists (go to table, "wrong IP") |
| 4 | Is the port open from here? | `nc -vz -w 5 <ip> <port>` | Timeout means a firewall (security group, then `ufw`) |
| 5 | Is anything listening? | `sudo ss -tulpn` | Not listed means the service is down |
| 6 | Does the app respond? | `curl -v http://<name>:<port>` | Read the status code and the error |

## 2. Symptom table

| What I see | Likely cause | First command |
|---|---|---|
| "Could not resolve host", but `ping 8.8.8.8` works | DNS | `dig <name>` |
| Name resolves to the wrong IP (for example `127.0.0.1`) | Override in `/etc/hosts`; lookup order is `files dns` | `grep <name> /etc/hosts` |
| Fails **instantly** ("Couldn't connect", "Connection refused") | Nothing is listening on that port | `sudo ss -tulpn` |
| Hangs, then **times out** | A firewall is dropping it | Security group, then `sudo ufw status` |
| Port open in the security group but still fails | `ufw` blocks it too (both must allow) | `sudo ufw status` |
| Listener shows `127.0.0.1:<port>` and others can't connect | It only accepts connections from the same machine | `ss -tulpn` (look at the Local Address) |
| `Permission denied` running a script | Execute bit missing | `ls -l <file>` |
| HTTP 4xx | Problem with the request (wrong path, no access) | Check the URL and the headers |
| HTTP 5xx | Problem on the server | Check the server and its logs |
| Certificate warning | Wrong name, untrusted CA, or expired | `curl -v` and read the TLS lines |
| `ping` works but the site doesn't | Layer 3 is fine, so check the port and the service | Steps 4 and 5 |

## 3. Worked examples (my Day 12 lab)

**DNS override.** `curl -s` printed nothing. `ping 8.8.8.8` worked, `dig @8.8.8.8` returned real IPs, but `getent` returned `127.0.0.1`. Cause: a line in `/etc/hosts`. Fix: restore the backup.

**Stopped service.** `curl http://localhost:8080` failed instantly. `ss` showed nothing on 8080. Fast failure means the service, so I restarted it.

**Permission.** `./hello.sh` gave `Permission denied`. `bash hello.sh` worked, so the script was fine and only the execute bit was missing. Fix: `chmod u+x hello.sh`.

## 4. Commands I use

- `ping -c 2 <ip>`: can I reach it
- `dig <name> [@resolver] +short`: what DNS says
- `getent hosts <name>`: what programs actually get
- `resolvectl status`: which resolver I use
- `nc -vz -w 5 <ip> <port>`: is the port open
- `sudo ss -tulpn`: what is listening, and on which address
- `curl -v <url>`: the whole request, with errors
- `sudo ufw status`: the instance firewall
- `ls -l <file>`: permissions
- `traceroute <name>`: the path to a machine

## 5. Never

- Run `ufw enable` before allowing port 22, because SSH would drop.
- Open a port to `0.0.0.0/0` when `<my-ip>/32` is enough.
- Edit `/etc/hosts` or any config without a backup.
