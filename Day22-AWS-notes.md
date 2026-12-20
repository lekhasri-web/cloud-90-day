# Day <n>: EC2, user data and EBS

Lab done on Friday. Notes written Sunday, 20 December 2026.

## Concepts

- **Instance type name (family, generation, size):**
  Example: `t3.micro`. The family (`t`) says what the hardware is optimised for (compute, memory, storage, general purpose). The generation (`3`) is the hardware version, and a newer one is usually better value. The size (`micro`) is how big the instance is within that family.

- **AMI:**
  Amazon Machine Image, the blueprint for launching instances. It is tied to a Region. You can create an AMI from a running instance, but instance settings such as user data are not copied into it.
  Lifecycle: create, disable (not recommended for use), deprecate (marked as old but still launchable), and deregister (removes the AMI; the snapshots behind it are not deleted automatically). *Verify the retention and deregister details in the AMI lifecycle doc.*

- **Key pair:**
  A public key and a private key. AWS keeps the public key (the lock) on the instance, and I keep the private key (the `.pem` file) and never share it. The private key can be downloaded only once, when the pair is created. If the file's permissions are open to everyone, SSH refuses to use it.

- **User data (when it runs, as which user):**
  Runs at the first boot of the instance, as root, so no `sudo` is needed. It can run on every boot only if configured that way. It can be a shell script or cloud-init directives. In the console I paste plain text; the API/CLI expects base64. *Verify the exact base64 rule in the user data doc.* It is not secret, so no passwords in it.

- **EBS volume vs snapshot:**
  An EBS volume is a storage disk that can be attached to an instance. A root volume is deleted when the instance is terminated by default, and an extra volume is kept. Unlike an instance store, EBS data survives a stop. A volume can exist without being attached.
  A snapshot is a backup of a volume. The first snapshot copies everything, and later ones store only the changes. I can restore a volume from a snapshot, and deleting an older snapshot does not break the newer ones. Snapshots are regional: I can copy one to another Region or share it with another account. Volumes are tied to one Availability Zone.

- **Why the volume must be in the same AZ:**
  Attaching a volume is like plugging a physical disk into a machine, so the two must be in the same AZ. If they aren't, the instance doesn't appear in the attach list.

- **Disk vs file system (why `lsblk` and `df` disagreed):**
  The disk is the hardware storage. The file system is the structure on the disk that organises the data. After the console resize, the disk was 4G but the file system was still 2G. `lsblk` shows the disk, and `df -hT` shows the file system. `xfs_growfs` made the file system use the new space.

- **What "mounting" means:**
  Attach and mount are two separate steps. *Attach* is done in AWS, and it connects the volume to the instance. *Mount* is done in Linux, and it connects the volume's file system to a folder. Linux has no `C:` or `D:` drives, so I create a folder (like `/data`) and mount the volume there. Anything I write to that folder goes onto the volume.

## Mistakes and fixes

- **Browser hung, but SSH worked** -> the security group only had port 22 open -> add an HTTP (port 80) inbound rule. Security group changes apply immediately.
- **`curl nginx` gave "could not resolve host"** -> curl treated `nginx` as a machine name -> `curl localhost`.
- **User data used `sudo install -y nginx`** -> `install` is a different command that copies files, and `sudo` isn't needed in user data -> `dnf install -y nginx` on Amazon Linux 2023.
- **Couldn't write to `/data`** -> `sudo mkdir` made root the owner, and `drwxr-xr-x` gives write only to the owner -> `echo "text" | sudo tee /data/test.txt`, or `sudo chown ec2-user:ec2-user /data` and then write normally. `sudo echo "x" > file` fails because the `>` redirect runs as my normal user.
- **Predicted `df -hT` would show 4G after the resize, but it showed 2G** -> the console resize grows the disk, not the file system -> `sudo xfs_growfs -d /data`.
- **Thought the instance had to be stopped to take a snapshot** -> wrong assumption. The volume doesn't need to be detached -> snapshot from the Volumes page and wait for **Completed**.

## Didn't stick (review next)

- Make a file system: `sudo mkfs -t xfs /dev/nvme1n1`
- Create the folder: `sudo mkdir /data`
- Mount order: `sudo mount <device> <folder>` (device first, folder second)
- `dnf install -y <package>` (a bare `install` is a different command)
- Writing to a root-owned folder: `tee` with `sudo`, or `chown`
- `lsblk` vs `lsblk -f` vs `df -hT`
- xfs takes the mount point ext4 takes both device and mount point

## Next

- Closed-book redo, no docs: format, mount, `fstab`, snapshot and resize on a fresh volume.
- Delete the lab resources if I haven't yet: terminate the instance, delete the volume, delete the snapshot.
