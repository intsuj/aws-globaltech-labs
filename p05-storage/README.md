# P05: Do Not Lose the Uploads

## Project Overview

This lab demonstrates how AWS storage services can protect data, support recovery, and allow multiple servers to access shared files.

The project uses:
- Amazon EC2
- Amazon EBS
- EBS Snapshots
- Amazon Data Lifecycle Manager (DLM)
- Amazon EFS
- Amazon CloudWatch
- AWS CloudTrail

## Architecture

Two EC2 instances were deployed in different Availability Zones:

- `gt-p05-a` — us-east-1a
- `gt-p05-b` — us-east-1b

The first instance uses an EBS volume mounted at `/data`. A snapshot of that volume was used to create a restored volume in the second Availability Zone.

Both instances also access the same EFS file system mounted at `/shared`.

## Prompt P05-A: Linux Storage Commands

### 1. lsblk

The `lsblk` command lists the available block storage devices attached to a Linux server. It displays information such as device names, sizes, and mount points.

Example:
`lsblk`

**What could go wrong:** A user might select the wrong disk when formatting or mounting a volume.

### 2. mkfs -t xfs

The `mkfs -t xfs` command creates an XFS file system on a disk, preparing it to store files.

Example:
`sudo mkfs -t xfs /dev/nvme1n1`

**What could go wrong:** Formatting a disk erases its existing file system and can destroy data. It should only be performed on an empty disk.

### 3. mount

The `mount` command makes a file system accessible through a directory called a mount point.

Example:
`sudo mount /dev/nvme1n1 /data`

**What could go wrong:** Mounting the wrong device or directory can expose the wrong files or make existing directory contents temporarily inaccessible.

### 4. blkid

The `blkid` command displays information about block devices, including their file system type and UUID.

Example:
`sudo blkid`

**What could go wrong:** Using the wrong device's UUID in the mount configuration can cause the wrong volume to be mounted.

### 5. /etc/fstab with defaults,nofail

The `/etc/fstab` file contains instructions for mounting file systems automatically when Linux starts.

Example:
`UUID=<volume-uuid> /data xfs defaults,nofail 0 2`

- `defaults` uses standard mounting options.
- `nofail` allows the system to continue booting if the volume is unavailable.
- `0` disables the dump backup utility for this entry.
- `2` specifies the file system check order.

**What could go wrong:** An incorrect UUID or configuration can prevent the volume from mounting. Without `nofail`, a missing disk can stop the server from booting properly.

### Why /dev/sdf Appears as /dev/nvme1n1

On modern AWS instances using NVMe-based storage, the device name requested when attaching an EBS volume, such as `/dev/sdf`, may appear inside Linux as `/dev/nvme1n1`.

AWS maps the requested device name to the NVMe device presented to the operating system.

### Why UUID Is Safer Than a Device Name

Device names such as `/dev/nvme1n1` can change depending on the order in which devices are detected during startup.

A UUID uniquely identifies a file system, making it more reliable for automatic mounting through `/etc/fstab`.

## Prompt P05-B: Storage Comparison

| Storage service | Storage type | Survives instance termination? | Shared by many servers at once? | Scope | How it is accessed | Globaltech online-shop example |
|---|---|---|---|---|---|---|
| EC2 Instance Store | Block | No. Data is lost when the instance stops or terminates. | No, it is attached to one instance. | Instance | Local block device | Temporary cache files |
| Amazon EBS | Block | Yes, if the volume is retained. | Generally, one instance at a time for a standard file system. | Availability Zone | Attached as a block device and mounted by the operating system | Order database storage |
| Amazon EFS | File | Yes | Yes, multiple servers can access it simultaneously. | Regional, across Availability Zones | Mounted as a shared file system | Shared supplier invoices |
| Amazon S3 | Object | Yes | Yes, applications and users can access objects through the service. | Region | API, SDK, CLI or web interface | Product photos |

## Reflection Questions

### 1. Why did the volume not appear when you tried to attach it to an instance in us-east-1b?

An EBS volume belongs to a specific Availability Zone. The original `gt-p05-data` volume was created in us-east-1a, so it could not be directly attached to an instance in us-east-1b.

To use the data in another Availability Zone, a snapshot was created and used to create a new EBS volume in us-east-1b.

### 2. A snapshot of a database disk was taken while the database was writing. What risk does that create, and how do real teams avoid it?

Taking a snapshot while a database is actively writing can result in an inconsistent backup. Some data may have been written while other related data has not yet been saved, potentially making recovery difficult.

Real teams reduce this risk by using database-aware backup tools, temporarily pausing or quiescing writes, flushing data to disk, or using database-native backup and recovery methods.

### 3. When would you choose EFS over S3 for shared files, and when S3 over EFS?

EFS is suitable when multiple servers need to access and modify files through a shared file system at the same time. For example, Globaltech's photo and invoice teams could use EFS to access shared working files.

S3 is more suitable for storing and retrieving objects such as product photos, backups, and documents through APIs or web applications. It is designed for object storage rather than mounting a traditional shared file system.

## Verification Evidence

The following evidence should be included with this project:

1. `P05-Instance-A-Mounts.png` — `/data` and `/shared` mounted on Instance A.
2. `P05-Instance-B-Mounts.png` — `/data` and `/shared` mounted on Instance B.
3. `P05-Restored-Invoice-on-B.png` — invoice successfully read from the restored EBS volume.
4. `P05-EFS-Shared-File-Test.png` — shared file written on Instance A and read on Instance B.
5. `P05-DLM-Policy.png` — Data Lifecycle Manager policy configuration.

## Conclusion

This project demonstrates how EBS provides persistent block storage, snapshots support recovery across Availability Zones, Data Lifecycle Manager automates backups, and EFS provides shared file storage for multiple EC2 instances.

These services help improve data durability, availability, and recovery for Globaltech's online-shop operations.