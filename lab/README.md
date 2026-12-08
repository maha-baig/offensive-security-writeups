# Isolated pentest lab

The lab behind the [penetration-test report](../reports/). Everything runs in VirtualBox on one laptop, on a host-only network with **no route to the internet**. The script [`New-PentestLab.ps1`](New-PentestLab.ps1) builds it in stages, so the setup is reproducible and the isolation can be shown as evidence in the report.

```
              host-only network 192.168.56.0/24  (no internet)
   ┌──────────────────────┬──────────────────────┬──────────────────────┐
   │ kali  .5             │ metasploitable2 .10  │ web-target .20       │
   │ Nmap, Nessus, Burp,  │ Metasploitable 2     │ Debian + Docker:     │
   │ Metasploit           │ (network services)   │ OWASP Juice Shop     │
   │ NIC2: NAT, unplugged │ host-only NIC only   │ NAT removed after    │
   │ except for updates   │                      │ images are pulled    │
   └──────────────────────┴──────────────────────┴──────────────────────┘
   Windows host: 192.168.56.1 (firewall on, adapter set to "Public")
```

## Why this design

- **Two targets, about 6–8 validated findings.** Metasploitable 2 gives network-service findings; Juice Shop gives modern web findings for Burp. That is enough for a full report in a 10–15 hour budget.
- **Left out on purpose:** a Windows target (it does not fit in 16 GB RAM next to the others, and a fresh evaluation install yields few findings), Active Directory/GOAD (GOAD-Light needs at least 20 GB RAM), Metasploitable 3 (Packer/Vagrant build, 65 GB disk) and a separate DVWA (Metasploitable 2 already ships an old DVWA).
- **Juice Shop runs in its own VM**, not in Docker inside Kali, so it has its own IP and the scope looks like a real client network.

## Resource budget (16 GB laptop)

| VM | RAM | Disk (on D:) | Runs at the same time |
|---|---|---|---|
| Windows host + browser | keep 4–5 GB free | — | always |
| kali | 4 GB (6 GB during the Nessus scan) | 40–60 GB | yes |
| metasploitable2 | 768 MB | ~10 GB | yes |
| web-target | 2 GB | 20 GB | yes |

Keep **all VMs on D:**; C: has too little free space. With Windows' hypervisor active (WSL2 / Memory Integrity), VirtualBox runs through the slower Hyper-V API and shows a **green turtle** in the status bar. That is expected. Do **not** disable Memory Integrity or Hyper-V for this lab: the VMs are light, and disabling them weakens the host and breaks WSL2.

## Before you start (December–January)

- [ ] Apply for **Nessus Essentials Plus** through [Tenable's education programme](https://www.tenable.com/tenable-nessus-for-education) with the university email (free for 1 year for verified students: 20 IPs, HTML/PDF export). The verification time is not published, so apply early. Fallback: free Nessus Essentials (since Nessus 10.11 it allows only **5 IPs, a 30-day term and no export**), so screenshots replace the PDF.
- [ ] Install **VirtualBox 7.2.x** from [virtualbox.org](https://www.virtualbox.org/wiki/Downloads).
- [ ] Download to `D:\VMs\downloads\`, and record each SHA-256 for Appendix C of the report (`Get-FileHash <file>`):
  - the **Kali Linux VirtualBox image** from [kali.org/get-kali](https://www.kali.org/get-kali/#kali-virtual-machines)
  - **Metasploitable 2** from [SourceForge](https://sourceforge.net/projects/metasploitable/) (about 800 MB)
  - a **Debian netinst ISO** from [debian.org](https://www.debian.org/distrib/netinst)
- [ ] Install pandoc, MiKTeX and the Eisvogel template (see [scripts/README.md](../scripts/README.md)).

## Build (week 1)

Run from the repo root in PowerShell. Add `-DryRun` to any stage to see the commands first.

```powershell
.\lab\New-PentestLab.ps1 -Stage Network
.\lab\New-PentestLab.ps1 -Stage Metasploitable -MetasploitableVmdk D:\VMs\metasploitable2\Metasploitable.vmdk
.\lab\New-PentestLab.ps1 -Stage Kali -KaliVbox D:\VMs\kali\<kali-folder>\<name>.vbox
.\lab\New-PentestLab.ps1 -Stage WebTarget -DebianIso D:\VMs\downloads\debian-<version>-amd64-netinst.iso
```

**Install the web target** (it still has a temporary NAT adapter):

1. Boot `web-target` and install Debian with no desktop. When asked for the primary network interface, pick the **second** one (`enp0s8`, the NAT adapter), so the installer can reach the mirrors.
2. After the first boot, bring up the lab interface by adding this to `/etc/network/interfaces`, then reboot:

   ```
   allow-hotplug enp0s3
   iface enp0s3 inet dhcp
   ```

   `ip -4 addr show enp0s3` should show `192.168.56.20`.
3. Install Docker and start Juice Shop, bound to the lab address only:

   ```sh
   sudo apt update && sudo apt install -y docker.io
   sudo docker pull bkimminich/juice-shop
   sudo docker run -d --name juice-shop --restart unless-stopped -p 192.168.56.20:3000:3000 bkimminich/juice-shop
   sudo docker image inspect bkimminich/juice-shop --format '{{index .RepoDigests 0}}'   # record for Appendix C
   ```

**Prepare Kali** (the only VM that ever gets internet, and only briefly):

```powershell
.\lab\New-PentestLab.ps1 -Stage KaliOnline
```

In Kali: `sudo apt update && sudo apt full-upgrade -y`. Install Nessus (download the Debian/Kali `.deb` from Tenable, `sudo dpkg -i Nessus-*.deb`, then `sudo systemctl start nessusd`), open `https://localhost:8834`, activate, and **wait for the plugins to finish compiling**.

**Isolate, verify, snapshot:**

```powershell
.\lab\New-PentestLab.ps1 -Stage Isolate
.\lab\New-PentestLab.ps1 -Stage Status      # screenshot this for the report's scope section
.\lab\New-PentestLab.ps1 -Stage Snapshot
```

From Kali, `ping -c1 192.168.56.10` and `curl -s http://192.168.56.20:3000 | head` should work, and `ping -c1 1.1.1.1` should **fail**. Screenshot both.

## Optional: logs for tested detections

PortSwigger labs give no server-side logs, so tested detections belong here. Put nginx with JSON access logging in front of Juice Shop on `web-target`, replay one attack, and run a Sigma rule over the log with [Zircolite](https://github.com/wagga40/Zircolite) (or convert it with [sigma-cli](https://github.com/SigmaHQ/sigma-cli)). Note that SigmaHQ's SQL-injection access-log rule matches only GET requests, so a POST login-form injection will not fire it; explaining why is a finding in itself. Save the rule under [`detections/`](../detections/). Two tested detections in the report are enough.

## Safety rules

- Never use bridged networking, port forwarding or shared folders on a target. Metasploitable 2 must **never** face a real network (Rapid7's own warning).
- Clipboard sharing and drag-and-drop are disabled on the targets by the script.
- Keep the Windows Firewall on for the host-only adapter and set it to the Public profile (the `Network` stage prints the command).
- Restore the `baseline-clean` snapshot before the retest, so the retest is honest.
- Shut the targets down when the lab is not in use.

## Engagement plan (January 2027 semester break, about 5 h a week)

| Week | Work |
|---|---|
| Week 1 | Build the lab (above). Write the scope, rules of engagement and methodology sections of the report. |
| Week 2 | Nmap (`-sS -sV -sC -p- -oA`) on both targets; Nessus Basic Network Scan (credentialed on Metasploitable 2 as well, to compare); manually validate about 4 Metasploitable 2 findings and 3 Juice Shop findings with Burp; one ZAP baseline scan of Juice Shop (covers the fifth tool the AIT posting names). Keep a timestamped test log and screenshot everything. |
| Week 3 | Write the findings (CVSS v3.1 score + v4.0 vector), executive summary and remediation. Apply 1–2 real fixes, restore/retest, write the retest notes. Build the PDF and publish. |

If week 1 overruns, cut Juice Shop to 2 findings; do not cut the report's quality.

## Troubleshooting

- **Everything is slow / green turtle:** expected with Hyper-V active. Give Kali 2 vCPUs and close Burp while Nessus scans.
- **`VBoxManage` not found:** the script looks in `C:\Program Files\Oracle\VirtualBox` and `D:\Program Files\Oracle\VirtualBox`; add the install folder to `PATH` otherwise.
- **A VM has the wrong IP:** check `-Stage Status`, then in the VM renew the DHCP lease (`sudo dhclient -r && sudo dhclient`), or reboot it.
- **A stage says the VM is running:** shut it down first; adapters can only be changed on a powered-off VM.
