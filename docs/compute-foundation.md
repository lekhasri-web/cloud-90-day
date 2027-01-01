# Day 4 – AWS Compute: Highly Available and Scalable Web Application

## 1. Objective

Build and validate a highly available, scalable web application architecture on AWS using an Application Load Balancer (ALB), a Target Group, an EC2 Launch Template, an Auto Scaling Group (ASG), and EC2 instances deployed across two Availability Zones.

A single EC2 instance can become a single point of failure and may not provide enough capacity when application demand increases. This lab demonstrates how load balancing and Auto Scaling can improve application availability and help maintain the required compute capacity.

The lab focuses on:

- **High availability:** Deploying instances across multiple Availability Zones reduces dependence on a single Availability Zone.
- **Health monitoring and recovery:** Target Group health checks identify unhealthy targets. When ELB health checks are enabled for the ASG, the ASG can replace instances that it considers unhealthy.
- **Scalability:** The ASG maintains minimum, desired, and maximum capacity. In this lab, scale-out and scale-in were tested by manually changing desired capacity; no automatic scaling policy was configured.

## 2. Architecture

<img width="1536" height="1024" alt="image" src="https://github.com/user-attachments/assets/e10182ee-7489-4d18-a0f3-07d933b19cf4" />

### 2.1 Architecture overview

An internet-facing Application Load Balancer receives HTTP requests from users and forwards them to healthy EC2 instances registered in a Target Group. The instances are managed by an Auto Scaling Group and distributed across two Availability Zones.

The ALB is the public entry point for application traffic. The EC2 instances have public IPv4 addresses in this lab to provide outbound internet connectivity for package installation during instance bootstrap. Their security group restricts inbound HTTP traffic to the ALB security group.

### 2.2 Traffic flow

1. A user sends an HTTP request to the ALB DNS name.
2. The internet-facing ALB receives the request on its HTTP listener (port 80).
3. The listener forwards the request to the configured Target Group.
4. The Target Group maintains registered EC2 targets and performs health checks using the configured path.
5. The ALB routes requests to healthy targets.
6. Each EC2 instance runs Nginx and serves the web page.
7. The ASG manages the EC2 instances and attempts to maintain its desired capacity.
8. If an instance is terminated or is marked unhealthy under the ASG's configured health-check behaviour, the ASG can launch a replacement.

### 2.3 Component relationships

- **ALB and Target Group:** The ALB listener forwards incoming requests to the Target Group.
- **Target Group and EC2:** The Target Group registers EC2 instances and monitors their health.
- **ASG and EC2:** The ASG launches, terminates, and replaces instances to maintain the configured capacity.
- **Launch Template and ASG:** The Launch Template provides the instance configuration used by the ASG when launching instances.
- **Security Groups:** The ALB security group permits client HTTP traffic. The EC2 security group permits HTTP traffic from the ALB security group.

## 3. AWS Services and Their Responsibilities

### 3.1 Amazon VPC

Amazon VPC provides an isolated virtual network for AWS resources.

This lab uses two public subnets in separate Availability Zones. The subnets have a route to an Internet Gateway (IGW), and automatic public IPv4 assignment is enabled. The EC2 instances use public IPv4 connectivity for outbound access to install Nginx during bootstrap.

For a production architecture, application instances are commonly placed in private subnets with appropriately controlled outbound connectivity.

### 3.2 Application Load Balancer (ALB)

An Application Load Balancer operates at Layer 7 of the OSI model. It receives HTTP/HTTPS requests and routes them to targets based on listener rules.

The ALB uses Target Group health information when selecting targets, helping it avoid routing requests to targets that are reported as unhealthy.

### 3.3 Target Group

A Target Group contains registered targets, such as EC2 instances.

It performs health checks using the configured protocol, port, and path. In this lab, the health check uses HTTP on port 80 and the path `/`.

The ASG is associated with the Target Group, so instances launched by the ASG are registered automatically.

### 3.4 Launch Template

A Launch Template defines the configuration used to launch EC2 instances. It can specify:

- Amazon Machine Image (AMI)
- Instance type
- Security groups and network-interface settings
- Storage configuration
- Key pair configuration
- User Data

The ASG uses the selected Launch Template version when launching instances. A new Launch Template version does not automatically change already-running instances; the ASG must be configured to use the intended version, and existing instances need a refresh or replacement if they must adopt the new configuration.

### 3.5 Auto Scaling Group (ASG)

An Auto Scaling Group manages a collection of EC2 instances and attempts to maintain the configured capacity.

- **Minimum capacity:** The lowest number of instances the group should maintain.
- **Desired capacity:** The target number of instances the group attempts to maintain.
- **Maximum capacity:** The upper limit on the number of instances the group can launch.

The ASG can replace instances that it considers unhealthy. It can also change capacity in response to configured scaling policies. This lab tested capacity changes manually by editing desired capacity; no scaling policy was configured.

### 3.6 Amazon EC2

Amazon EC2 provides virtual compute instances that host the web application.

The instances run Amazon Linux 2023 and Nginx. Deploying instances across two Availability Zones provides redundancy and additional capacity for application requests.

## 4. Implementation Details

### 4.1 VPC and networking

- **VPC name:** `compute-lab-vpc`
- **IPv4 CIDR:** `10.0.0.0/16`
- **Availability Zones:** `ap-southeast-2a`, `ap-southeast-2b`
- **Public subnet A:** `compute-lab-vpc-subnet-public1-ap-southeast-2a` – `10.0.1.0/24`
- **Public subnet B:** `compute-lab-vpc-subnet-public2-ap-southeast-2b` – `10.0.2.0/24`
- **Internet Gateway:** `compute-lab-vpc-igw`
- **Route table:** `compute-lab-vpc-rtb-public`
- **Subnet public IPv4 assignment:** Enabled on both subnets.

Both subnets have a route to the Internet Gateway for internet-bound IPv4 traffic. The VPC's local route enables communication between resources using private IP addresses, subject to security-group and network ACL rules.

**Why this network configuration was used:** Two subnets in separate Availability Zones were selected to distribute EC2 instances across zones. The ALB is internet-facing and uses both subnets. For this lab, the EC2 instances were also placed in these public subnets and assigned public IPv4 addresses so that User Data could download Nginx from the package repository without requiring a NAT Gateway.

### 4.2 Security Groups

**ALB security group: `compute-lab-alb-sg`**

- **Inbound:** HTTP (TCP 80) from `0.0.0.0/0`.
- **Outbound:** All traffic allowed.

**EC2 security group: `compute-lab-ec2-sg`**

- **Inbound:** HTTP (TCP 80) with the ALB security group as the source.
- **Outbound:** All traffic allowed.

**Why is EC2 inbound HTTP restricted to the ALB security group?**

The ALB is intended to be the application's public entry point. Allowing inbound HTTP only from the ALB security group prevents clients from directly accessing the instances over HTTP, even though the instances have public IPv4 addresses. The ALB can communicate with the instances using their private IP addresses within the VPC.

### 4.3 Launch Template

- **Launch Template name:** `compute-lab-template`
- **AMI:** Amazon Linux 2023
- **Instance type:** `t3.micro`
- **Security group:** `compute-lab-ec2-sg`
- **Public IPv4 assignment:** Instances received public IPv4 addresses through the subnet's enabled auto-assign setting.
- **User Data:** Installs and starts Nginx, then writes the instance hostname to the web page.

```bash
#!/bin/bash
dnf install -y nginx
systemctl enable nginx
systemctl start nginx
echo "Hello from $(hostname)" > /usr/share/nginx/html/index.html
```

The User Data script initially contained an incorrect document-root path (`/user/share/...` instead of `/usr/share/...`). Nginx installed and started, but the final command failed because the specified path did not exist. The issue was identified from the cloud-init output log. The command was corrected on the instance to validate the fix, then the Launch Template was updated with the corrected User Data. A replacement instance launched using the updated version and served the expected custom page.

### 4.4 Target Group

- **Target Group name:** `compute-lab-tg`
- **Target type:** Instances
- **Protocol and port:** HTTP, port 80
- **Health check protocol/path:** HTTP, `/`
- **Healthy threshold:** 5 consecutive successful health checks
- **Unhealthy threshold:** 2 consecutive failed health checks
- **Observed result:** Both initial instances became healthy. The replacement and additional instances also became healthy after registration and successful health checks.

### 4.5 Application Load Balancer

- **ALB name:** `compute-lab-alb`
- **Scheme:** Internet-facing
- **IP address type:** IPv4
- **Subnets:** Public subnet in `ap-southeast-2a` and public subnet in `ap-southeast-2b`
- **Listener:** HTTP, port 80
- **Default action:** Forward to `compute-lab-tg`
- **ALB DNS name:** `compute-lab-alb-555479763.ap-southeast-2.elb.amazonaws.com`

The ALB DNS name was used to access the Nginx application. Repeated requests showed different EC2 hostnames, demonstrating that requests were served by different registered targets. This observation confirms that traffic reached more than one instance; it does not imply that every consecutive request must alternate between targets.

### 4.6 Auto Scaling Group

- **ASG name:** `compute-lab-asg`
- **Launch Template:** `compute-lab-template` (updated version selected for replacement launches)
- **Subnets:** Public subnet in `ap-southeast-2a` and public subnet in `ap-southeast-2b`
- **Minimum capacity:** 2
- **Initial desired capacity:** 2
- **Maximum capacity:** 4
- **Health check types:** EC2 and ELB
- **Health check grace period:** 300 seconds
- **Target Group:** `compute-lab-tg`
- **Automatic scaling policy:** Not configured

The desired capacity was changed manually during the scale-out and scale-in tests.

### 4.7 Systems Manager Session Manager access

SSH inbound access was not enabled on the EC2 security group. Systems Manager Session Manager was used for instance access without opening inbound port 22.

An IAM role for EC2 with the `AmazonSSMManagedInstanceCore` managed policy was attached to the instances. Session Manager was then used to inspect the cloud-init output log and troubleshoot the User Data failure.

## 5. Testing and Validation

| Test | Action performed | Expected result | Observed result | Status |
|---|---|---|---|---|
| Application accessibility | Opened the ALB DNS name in a browser over HTTP. | Nginx page is returned through the ALB. | Nginx page loaded successfully. | Passed |
| Target health | Checked the Target Group targets. | Registered EC2 instances become healthy after Nginx starts. | Both initial instances showed Healthy. | Passed |
| Load balancing | Refreshed the ALB DNS name and observed the page content. | Requests can be served by different healthy EC2 instances. | Different EC2 hostnames appeared. | Passed |
| Instance replacement | Terminated one ASG-managed EC2 instance. | ASG launches a replacement and returns to desired capacity. | A replacement instance launched and became healthy. | Passed |
| Updated Launch Template | Corrected User Data in a new Launch Template version and replaced the incorrectly configured instance. | New instance runs the corrected User Data and serves the custom page. | New instance displayed `Hello from <hostname>`. | Passed |
| Scale-out | Manually increased desired capacity from 2 to 3. | ASG launches a third instance and registers it with the Target Group. | Three instances became healthy. | Passed |
| Scale-in | Manually decreased desired capacity from 3 to 2. | ASG terminates one instance and maintains two instances. | Third instance was terminated; two instances remained. | Passed |

### 5.1 User Data troubleshooting record

**Symptom:** The instance displayed the default Nginx welcome page instead of the expected custom hostname page. The cloud-init output log also reported that the final script command failed because the specified `index.html` path did not exist.

**Investigation:**

1. Connected to the instance using Systems Manager Session Manager because SSH access was not enabled.
2. Inspected `/var/log/cloud-init-output.log`.
3. Confirmed that Nginx installation completed and the service was enabled and started.
4. Identified the incorrect path in the final User Data command.

**Root cause:** The User Data command used `/user/share/nginx/html/index.html` instead of the correct Nginx document-root path `/usr/share/nginx/html/index.html`.

**Resolution:**

1. Corrected the page on the running instance and verified the response using `curl http://localhost`.
2. Corrected the User Data in a new Launch Template version.
3. Updated the ASG to use the corrected version.
4. Replaced the incorrectly configured instance.
5. Verified that the new instance automatically served the custom hostname page.

**Learning:** A successful package installation and service startup do not guarantee that every later User Data command succeeds. Cloud-init output logs help identify which command failed. Correcting the Launch Template ensures that future instances use the corrected bootstrap configuration.

## 6. Failure Scenarios and Operational Considerations

### 6.1 EC2 instance becomes unhealthy or is terminated

The Target Group health check reports target health to the load-balancing service. When ELB health checks are enabled for the ASG, the ASG can use ELB health status when determining instance health. The ASG can then replace an instance that it considers unhealthy to maintain desired capacity.

In this lab, manual termination of an ASG-managed instance triggered replacement, and the replacement registered with the Target Group and became healthy.

### 6.2 Increased application demand

An ASG can launch additional instances when a configured scaling policy determines that more capacity is required. In this lab, automatic scaling policies were not configured. Scale-out was demonstrated by manually increasing desired capacity from 2 to 3.

### 6.3 Reduced application demand

An ASG can terminate instances when a configured scaling policy reduces desired capacity. In this lab, scale-in was demonstrated by manually reducing desired capacity from 3 to 2.

### 6.4 Availability Zone failure

If an Availability Zone becomes unavailable, instances in that zone may become unavailable. Healthy instances in the surviving Availability Zone may continue serving traffic. The ASG can attempt to launch replacement instances in the configured subnets, subject to available capacity and placement constraints. This lab used two Availability Zones but did not simulate an actual Availability Zone outage.

## 7. Security Considerations

- The ALB security group allows inbound HTTP from the internet for this demonstration.
- The EC2 security group allows inbound application traffic only from the ALB security group.
- SSH inbound access was not enabled; Session Manager was used for administrative access.
- The EC2 instances had public IPv4 addresses for outbound package installation in this cost-conscious lab design. This is not a recommendation to expose production application instances publicly.
- A production design would generally place application instances in private subnets and provide controlled outbound access through an appropriate mechanism, such as NAT or suitable VPC endpoints where supported.
- Security groups should follow the principle of least privilege. Production deployments should use HTTPS and appropriately managed certificates.

## 8. Cost Considerations

The following resources may incur charges:

- EC2 instances and attached EBS volumes.
- Application Load Balancer.
- Public IPv4 addresses.
- Data transfer and other associated AWS services.

The lab was kept intentionally simple to avoid the additional cost of a NAT Gateway. Resources should be cleaned up after testing to avoid unnecessary charges.

## 9. Cleanup

After recording the configuration and test results, delete resources that are no longer required.

A safe cleanup sequence is:

1. Delete the Auto Scaling Group (or set its desired and minimum capacity to zero and then delete it, depending on the selected deletion options).
2. Delete the Application Load Balancer.
3. Delete the Target Group after it is no longer in use.
4. Delete the Launch Template if it is no longer needed.
5. Delete the IAM role created for the lab if it is no longer attached to or needed by any other resource.
6. Delete the security groups after dependent resources are removed.
7. Detach and delete the Internet Gateway.
8. Delete the subnets and custom route table, then delete the VPC.
9. Check for any remaining EC2 instances, EBS volumes, public IPv4 addresses, or other billable resources.

Confirm in the AWS console that the resources have been removed.

## 10. Key Learnings

- An internet-facing ALB provides a single public entry point for application traffic.
- The ALB forwards requests to targets registered in a Target Group and uses target health information when routing.
- The ALB can communicate with EC2 instances using their private IP addresses inside the VPC; public IPv4 addresses are not required for this internal path.
- Security-group references can restrict EC2 inbound application traffic to the ALB.
- User Data can automate initial instance configuration, but failures in later commands must be checked in cloud-init logs.
- Launch Templates provide repeatable instance configuration. Updating a Launch Template version does not automatically change already-running instances.
- An ASG maintains its configured desired capacity and can replace instances that it considers unhealthy.
- Manual changes to desired capacity can be used to demonstrate scale-out and scale-in, but they are different from configuring automatic scaling policies.
- Deploying instances across multiple Availability Zones improves resilience, although actual zone-failure behaviour depends on remaining capacity and configuration.
- Session Manager provides administrative access without requiring inbound SSH access when the required IAM permissions, agent, and network connectivity are in place.
