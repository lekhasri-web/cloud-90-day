# Lab: EC2, user data and EBS (attach, snapshot, resize)

Part of my 90-day cloud engineering plan.

## Goal

Launch an EC2 instance, install nginx with user data, then attach, snapshot and resize an EBS volume.

## Setup

- AMI: Amazon Linux 2023
- Instance type: free-tier eligible
- Security group inbound: SSH (22) and HTTP (80)
- Login user: `ec2-user`
- Extra EBS volume: 2 GiB, same Availability Zone as the instance, device name `/dev/sdf`

> Placeholders like `<key-file>` and `<public-ip>` replace real values. The `.pem` key file is never committed to this repo.

## Steps and commands

### 1. Launch with user data

Pasted into **Advanced details > User data** at launch:

```bash
#!/bin/bash
dnf install -y nginx
systemctl enable nginx
systemctl start nginx
```

User data runs as root on first boot, so no `sudo`.

### 2. SSH in

```bash
ssh -i <key-file> ec2-user@<public-ip-or-dns>
```

### 3. Check nginx

```bash
systemctl status nginx --no-pager
curl localhost
sudo cat /var/log/cloud-init-output.log   # if the user data script failed
```

Then open `http://<public-ip>` in a browser to confirm port 80 is reachable.

### 4. Create and attach the volume (console)

Elastic Block Store > Volumes > Create volume (same AZ as the instance), then Actions > Attach volume.

```bash
lsblk      # disks and sizes (hardware view)
lsblk -f   # adds file system type; blank FSTYPE = no file system yet
```

### 5. Format and mount

```bash
sudo mkfs -t xfs /dev/nvme1n1        # makes the file system (wipes the disk)
sudo mkdir /data                     # mount point
sudo mount /dev/nvme1n1 /data        # device first, folder second
df -hT                               # confirm it is mounted
```

Persist across reboots:

```bash
sudo blkid                           # find the volume's UUID
sudo nano /etc/fstab                 # add the line below
sudo mount -a                        # no error = fstab line is valid
```

```
UUID=<uuid>  /data  xfs  defaults,nofail  0  2
```

`nofail` lets the instance boot even if the volume is missing.

### 6. Write a test file

```bash
ls -ld /data                              # owner is root, others have no write
echo "test" | sudo tee /data/test.txt     # write with sudo
cat /data/test.txt
```

Alternative: `sudo chown ec2-user:ec2-user /data`, then write without `sudo`.

### 7. Snapshot (console)

Volumes > select volume > Actions > Create snapshot. Wait until the status is **Completed** under Snapshots. The volume does not need to be detached or the instance stopped.

### 8. Resize

Console: modify the volume to a larger size (2 GiB to 4 GiB), then on the instance:

```bash
lsblk                        # disk shows the new size
df -hT                       # file system still shows the old size
sudo xfs_growfs -d /data     # extend xfs; takes the mount point
df -hT                       # sizes now match
cat /data/test.txt           # data is intact
```

`growpart` was not needed because the volume has no partitions. For ext4, use `resize2fs` instead of `xfs_growfs`.

## What went wrong / lessons

- **Browser hung but SSH worked:** port 80 was missing from the security group's inbound rules. Fix: add an HTTP rule. Security group changes apply immediately.
- **`install -y nginx` is not the package installer:** `install` copies files. On Amazon Linux 2023 the command is `dnf install -y nginx`.
- **`sudo echo "x" > /data/file` fails:** the `>` redirect is run by my own shell, not by `sudo`. Use `echo "x" | sudo tee /data/file`.
- **`lsblk` and `df` disagreed after the resize:** the console resize grows the disk, but the file system must be extended separately.
- **Files made with `sudo` are owned by root:** `ec2-user` can read them but not edit them.
- **A volume must be in the same AZ as the instance** to be attached.

## Cleanup
I resized an EBS volume from 2 GB to 4 GB and df -hT still showed 2 GB.

The console resize grows the disk, not the file system. lsblk showed 4G, but I had to run xfs_growfs to extend the xfs file system on it.

Today's lab: launched EC2 on Amazon Linux 2023, installed nginx through user data, attached a new EBS volume, formatted and mounted it, took a snapshot, then resized it while the instance was still running.

Also: SSH worked but my nginx page hung in the browser. Port 80 wasn't in the security group.

#AWS #EC2 #EBS #CloudComputing

Order: terminate the instance, delete the extra volume (it is not deleted on termination), delete the snapshot.

## References

- [EC2 user data](https://docs.aws.amazon.com/en_eu/AWSEC2/latest/UserGuide/user-data.html)
- [EBS volume lifecycle](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-lifecycle.html)
- [Format and mount an EBS volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-using-volumes.html)
- [Extend the file system after resizing](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html)
