# Day 4 – AWS Compute: Highly Available and Scalable Web Application

## 1. Objective

Build a highly available and scalable web application infrastructure on AWS using an Application Load Balancer (ALB), Target Group, Launch Template, Auto Scaling Group (ASG), and EC2 instances distributed across two Availability Zones.

This architecture is required because relying on a single EC2 instance creates a single point of failure and limits the application's ability to handle increasing traffic.

The architecture solves three major problems:

- **High Availability:** Deploying instances across multiple Availability Zones reduces dependency on a single Availability Zone.
- **Fault Tolerance:** Health checks help identify unhealthy instances, and the Auto Scaling Group can replace unhealthy instances automatically when configured with ELB health checks.
- **Scalability:** The Auto Scaling Group adjusts the number of EC2 instances according to capacity requirements and scaling policies.

## 2. Architecture

### Architecture Components

The architecture consists of an internet-facing Application Load Balancer that distributes incoming application traffic to healthy EC2 instances managed by an Auto Scaling Group.

The EC2 instances are deployed across two Availability Zones within a VPC.

### Traffic Flow

1. Users access the web application through the Internet.
2. Incoming HTTP requests reach the internet-facing Application Load Balancer.
3. The ALB listener receives requests and forwards them to the configured Target Group.
4. The Target Group maintains registered EC2 instances and performs health checks to determine instance health.
5. Healthy EC2 instances receive application traffic.
6. The Auto Scaling Group manages the EC2 instances and maintains the configured desired capacity.
7. If an instance becomes unhealthy, the ASG can terminate and replace it to maintain the desired capacity.

### Component Relationships

- **ALB and Target Group:** The ALB listener forwards requests to the Target Group.
- **Target Group and EC2:** The Target Group registers EC2 instances and monitors their health.
- **ASG and EC2:** The ASG launches, terminates and replaces EC2 instances.
- **Launch Template and ASG:** The Launch Template defines the configuration used when the ASG launches new instances.

## 3. AWS Services and Their Responsibilities

### 3.1 Amazon VPC
Provides an isolated virtual network in which AWS resources are deployed.

Public subnets across two Availability Zones allow the internet-facing ALB and the lab's EC2 instances to communicate through the configured network routes.

### 3.2 Application Load Balancer (ALB)
An Application Load Balancer operates at Layer 7 of the OSI model and distributes incoming HTTP/HTTPS requests across registered targets.

It improves application availability by directing requests to healthy targets rather than continuing to send traffic to unhealthy instances.

### 3.3 Target Group
A Target Group contains registered targets such as EC2 instances.

It performs health checks using the configured protocol and health-check path. The ALB uses target health information when routing requests.

### 3.4 Launch Template
A Launch Template defines the configuration required to launch EC2 instances.

It can specify:
- AMI
- Instance type
- Security Groups
- Storage configuration
- Key pair configuration
- User Data

The Auto Scaling Group uses this template when launching new instances.

### 3.5 Auto Scaling Group (ASG)
An Auto Scaling Group manages a collection of EC2 instances.

It maintains the configured minimum, desired and maximum capacity.

- **Minimum capacity:** Lowest number of instances the ASG should maintain.
- **Desired capacity:** Target number of instances the ASG attempts to maintain.
- **Maximum capacity:** Upper limit on the number of instances the ASG can launch.

ASG can replace unhealthy instances and adjust capacity using scaling policies.

### 3.6 Amazon EC2
Amazon EC2 provides virtual compute instances that host and run the web application.

Multiple instances across Availability Zones improve availability and provide additional capacity for incoming application requests.

## 4. Implementation Details

:::writing{variant="document" id="58291" title="Day 4 – Hands-on Implementation Record"}
## 4. Implementation Details

### 4.1 VPC and Networking
- VPC Name: compute-lab-vpc
- IPv4 CIDR: 10.0.0.0/16
- Availability Zones selected: ap-southeast-2a, ap-southeast-2b
- Subnet names and CIDRs: compute-lab-vpc-subnet-public1-ap-southeast-2a, 10.0.1.0/24, compute-lab-vpc-subnet-public2-ap-southeast-2b, 10.0.2.0/24
- Internet Gateway:compute-lab-vpc-igw
- Route Table configuration:compute-lab-vpc-rtb-public
- Why did I choose this network configuration?
I choose to create two public subnets because usually our instances which needs to respond to requests sent by the users will be public and for high availability we choose to place our EC2 instances in two availability zones. We enabled internet gateway to connect to the internet. Route tables are configured to route traffic both inside vpc and to the internet. 

### 4.2 Security Groups
**ALB Security Group**
- Inbound rules: Allow HTTP from any source of 0.0.0.0/0 IPv4.
- Outbound rules: Allow all  type of traffic to all destinations.

**EC2 Security Group**
- Inbound rules: Allow HTTP from ALB security group 
- Outbound rules: Allow all  type of traffic to all destinations.

- Why is EC2 traffic restricted to the ALB Security Group?
  We do not want to expose our EC2 security groups IPv4 to users. To provide all users a single point of contact which is ALB. It can decide to which instance we can send traffic based on load. If we allow traffic to our EC2 instances, one instance may receive all the traffic while the other instances
  receive  none. 

### 4.3 Launch Template
- Launch Template name:
- AMI: Amazon Linux 2023
- Instance type: t3.micro
- Security Group: compute-lab-ec2-sg
- User Data configuration: 
#!/bin/bash
dnf install -y nginx
systemctl enable nginx
systemctl start nginx

echo "Hello from $(hostname)" > /usr/share/nginx/html/index.html

- Other important settings:

### 4.4 Target Group
- Target Group name: compute-lab-tg
- Target type: Instance
- Protocol and port: HTTP , 80
- Health check path: /
- Healthy threshold: 5 consecutive health check successes 
- Unhealthy threshold: 2 consecutive health check failures
- Health check result: Healthy

### 4.5 Application Load Balancer
- ALB name: compute-lab-alb
- Scheme: Internet-facing
- IP address type: IPv4
- Availability Zones/Subnets selected: ap-southeast-2a , compute-lab-vpc-subnet-public1-ap-southeast-2a, ap-southeast-2b , compute-lab-vpc-subnet-public2-ap-southeast-2b
- Listener configuration: HTTP, 80
- Default forwarding action: Forward to Target group
- ALB DNS name:compute-lab-alb-555479763.ap-southeast-2.elb.amazonaws.com

### 4.6 Auto Scaling Group
- ASG name: compute-lab-asg
- Launch Template used: compute-lab-template
- Availability Zones/Subnets: ap-southeast-2a , compute-lab-vpc-subnet-public1-ap-southeast-2a, ap-southeast-2b , compute-lab-vpc-subnet-public2-ap-southeast-2b
- Minimum capacity: 2
- Desired capacity: 2
- Maximum capacity: 4
- Health check type:  EC2, ELB
- Health check grace period: 300
- Target Group attached: compute-lab-tg
- Scaling policy configured: No

## 5. Testing and Validation

The following tests will validate the architecture.

### Test 1: Application Accessibility
Verify that the application can be accessed using the ALB DNS name.

### Test 2: Load Balancing
Verify that the ALB forwards requests to healthy registered EC2 instances.

### Test 3: Scaling
Increase the desired capacity and verify that the ASG launches additional instances.

### Test 4: Instance Failure and Recovery
Terminate an ASG-managed EC2 instance and verify that the ASG launches a replacement instance to maintain desired capacity.

**Actual results and evidence:** To be completed after testing.

## 6. Failure Scenarios and Troubleshooting

### Scenario 1: EC2 Instance Becomes Unhealthy
The Target Group health check identifies the unhealthy instance. If ELB health checks are enabled for the ASG, the ASG can mark the instance unhealthy and replace it.

### Scenario 2: Increased Application Traffic
When a configured scaling policy detects the relevant scaling condition, the ASG can increase desired capacity and launch additional instances.

The ALB can distribute incoming requests across healthy registered targets.

### Scenario 3: Availability Zone Failure
If one Availability Zone becomes unavailable, instances in that zone may become unavailable.

Instances in the surviving Availability Zone can continue serving traffic if healthy and reachable. The ASG may launch replacement instances in available configured subnets, subject to available capacity and placement constraints.

**Actual issues, investigation and resolutions:** To be completed after implementation.

## 7. Security Considerations

- The ALB Security Group should allow incoming application traffic from intended clients.
- EC2 Security Groups should allow application traffic from the ALB Security Group rather than unrestricted internet access.
- Administrative access should be restricted and should not expose unnecessary ports.
- Security Groups should follow the principle of least privilege.
- Production deployments should generally place application instances in private subnets, with suitable controlled outbound connectivity.

## 8. Cost Considerations

The following resources may incur charges:

- EC2 instances and their attached EBS volumes.
- Application Load Balancer.
- Public IPv4 addresses.
- Data transfer and other associated AWS services.

Resources should be monitored during the lab and deleted after testing to avoid unnecessary charges.

## 9. Cleanup

After completing testing, remove the lab resources that are no longer required.

Verify that the Auto Scaling Group, Load Balancer, Target Group, EC2 instances and supporting network resources have been cleaned up appropriately.

## 10. Key Learnings

To be completed after hands-on implementation.

Reflect on:
- How ALB distributes incoming application traffic.
- How Target Group health checks work.
- How ASG maintains desired capacity.
- How Launch Templates support instance creation.
- How multiple Availability Zones improve application availability.
- How AWS components work together to provide scalability and fault tolerance.
:::
