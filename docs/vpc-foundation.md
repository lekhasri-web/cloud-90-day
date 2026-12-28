

1. VPC Configuration
VPC Name: cloud-project-vpc
CIDR:10.0.0.0/16
AWS Region: ap-southeast-2
Availability Zones: ap-southeast-2a , ap-southeast-2b

2. Subnet configuration

| Subnet | CIDR | AZ | Type |
| :--- | :--- | :--- | :--- |
| cloud-vpc-public-ap-southeast-2b | 10.0.16.0/20 | ap-south-2b | Public |
| cloud-vpc-public-ap-southeast-2a | 10.0.0.0/20 | ap-south-2a | Public |
| cloud-vpc-Database-ap-southeast-2b | 10.0.144.0/20 | ap-south-2b | Private | 
| cloud-vpc-Database-ap-southeast-2a | 10.0.128.0/20 | ap-south-2a | Private | 
| cloud-vpc-Application-ap-southeast-2b | 10.0.176.0/20 | ap-south-2b | Private | 
| cloud-vpc-Application-ap-southeast-2a | 10.0.160.0/20 | ap-south-2a | Private | 


3. Internet Gateway
Document:
- Name: cloud-project-vpc-igw and ID: igw-04e0398e11f74017f
- State: Attached
- It is attached to cloud-project-vpc
- VPC needs Internet gateway for the instance inside VPC to accept inbound and to send outbound requests. bascially to communicate with internet, we need Internet gateway. 
Without route tables, even if Internet Gateway is there, we cannot access Internet


4. Route tables


| Route table | Route table ID | Subnet associations | Routes |
| :--- | :--- | :--- | :--- |
| cloud-project-vpc-rtb-public | `rtb-04c9221c23c8c194f` | cloud-vpc-public-ap-southeast-2b, cloud-vpc-public-ap-southeast-2a | Local + IGW |
| cloud-vpc-Application-rtb-ap-southeast-2b | `rtb-01addec01802dc339` | cloud-vpc-Application-ap-southeast-2b | Local + vpc endpoint for s3 + NGW-b |
| cloud-vpc-Application-rtb-ap-southeast-2a | `rtb-0a358a6a7a3164e85` | cloud-vpc-Application-ap-southeast-2a | Local + vpc endpoint for s3 + NGW-a|
| cloud-vpc-Database-rtb-ap-southeast-2b | `rtb-0643300d0df7de74c` | cloud-vpc-Database-ap-southeast-2b,  | Local |
| cloud-vpc-Database-rtb-ap-southeast-2a | `rtb-004e6bd21cd3b2ba8` |  cloud-vpc-Database-ap-southeast-2a | Local |


5. S3 Gateway Endpoint
Record:
- Endpoint ID : vpce-0221dee99c3702abe
- Endpoint type: Gateway
- Service: S3
- State: Available
- S3 prefix list ID (pl-6ca54005)


6. Screenshots
Capture these five AWS console views:
1. VPC details.
<img width="957" height="449" alt="image" src="https://github.com/user-attachments/assets/ae9ebd5b-b060-4d21-b5d5-4c998e02354e" />

2. All six subnets.
<img width="950" height="299" alt="image" src="https://github.com/user-attachments/assets/48d0f34e-8c8c-47dc-8b4b-efd7b6f98a47" />

3. Internet Gateway details.
<img width="774" height="378" alt="image" src="https://github.com/user-attachments/assets/6641d422-9491-43e7-b556-6424080d14cd" />


4. Route tables and their routes.
- public route table:
<img width="959" height="356" alt="image" src="https://github.com/user-attachments/assets/a839ed08-14bf-4caa-8c44-d30646a0bfec" />
subnets associated with public route table:
<img width="777" height="377" alt="image" src="https://github.com/user-attachments/assets/965b5269-1f51-4319-bdc6-1d571e066257" />

- Data base private route table availability zone 2b:

<img width="959" height="201" alt="image" src="https://github.com/user-attachments/assets/28f4ebdf-9490-465b-aec6-95feeffd3ed7" />

Subnets associated with private database route table:
 <img width="772" height="355" alt="image" src="https://github.com/user-attachments/assets/030ace57-e588-4a7f-b826-4eeccaf7829c" />

- Data base private route table availability zone 2a:


<img width="955" height="362" alt="image" src="https://github.com/user-attachments/assets/bc231c08-d8d4-4f31-b88c-2ac395bb4c01" />

Subnets associated with private database route table:

<img width="771" height="287" alt="image" src="https://github.com/user-attachments/assets/1a5b1d6d-cab4-4a22-acd5-69463bc6b698" />


- Application private route table 2b:


 <img width="779" height="289" alt="image" src="https://github.com/user-attachments/assets/b830b4a5-02d8-473c-aecf-cd5a093170d9" />

Subnets associated with private application route table:

<img width="774" height="269" alt="image" src="https://github.com/user-attachments/assets/620042fd-77dc-47d5-a84b-ce728dfa404a" />


- Application private route table 2a:

 <img width="767" height="265" alt="image" src="https://github.com/user-attachments/assets/4c3c109d-c8ac-43ba-934f-d3b52dfa347d" />

- 
Subnets associated with private application route table:


<img width="770" height="290" alt="image" src="https://github.com/user-attachments/assets/927236ac-f89c-43c0-bad5-a417b71b4811" />




6. S3 Gateway Endpoint details.

 <img width="778" height="376" alt="image" src="https://github.com/user-attachments/assets/cc2e8778-9f99-497b-8d98-ead13c389b3d" />



7.  NAT Gateways

   | NAT Gateway | NAT Gateway ID | Subnet | Elastic IP (Allocation ID / IP) | State |
| :--- | :--- | :--- | :--- | :--- |
|cloud-project-nat-az-b | `nat-0725998a3de70c511 ` | cloud-vpc-Application-ap-southeast-2b | `eipalloc-03614b3c3c43a94be` / `52.64.53.35` | Available |
| cloud-project-nat-az-a | `nat-088819e1783aab508 ` | cloud-vpc-Application-ap-southeast-2a | `eipalloc-080714331b19a5928` / `54.66.159.116` | Available |


8. EC2 Instance:
Instance name and ID: cloud-project-private-ec2-a, i-02b982c78925ede34
AMI:ami-0edd0480cb423ddb7
Instance type: Amazon linux 2023, t3.micro
Subnet and AZ: cloud-vpc-Application-ap-southeast-2a, ap-southeast-2a
Private IPv4 address: cloud-vpc-Application-ap-southeast-2a
Security group : private-ec2-sg
IAM Role: none

9. Configure Secure EC2 access and test connectivity

created an IAM role cloud-project-ec2-ssm-role with AmazonSSMManagedInstanceCore policy to be able to connect to EC2 instance without any ssh.
Using session manager, connected with EC2 instance and ran curl -l https://www.google.com which ran successfully.

10.Test S3 Gateway Endpoint 
S3 bucket name: cloud-project-vpc-test-bucket
IAM Permission used: IAM role is created to access session manager and S3 bucket for listbucket,putobject, getobject actions. 
Upload and listing results: test.txt File is uploaded successfully and listbucket result included the file test.txt
How Traffic S3 through the endpoint: 
when we run aws s3 ls s3:bucket-name , traffic leaves EC2 instance , then subnet, then route table as we have a route to divert a traffic requesting access for s3 into an VPC end point mentioned in the route table. It is then redirected to VPC endpoint which routed traffic to S3. Even though traffic is routed we still need IAM role permission to access S3 bucket. S3 bucket policy should allows EC2 instance to access our bucket.

11.Security configuration
Security group Inbound and outbound rules: 
No rule for inbound request as it is stateful
outbound rule for https only
NACL: 
Inbound and outbound rules are allowed.

SSH is not publicely exposed because if we expose anyone can try to login to our instance which is a security risk.

Stateful means if inbound  is allowed automatically  outbound is also allowed even without mentioning the rule and viceversa.Eg: Security group
Stateless means if outbound is allowed then inbound should be mentioned explicitly as allowed else it will be rejected. eg: NACL

12.VPC Flow logs: 
Flow log ID:eni-052de93f7483b09bd-all
Destination log group: /aws/vpc/cloud-project-flow-logs
Traffic generated: I ran curl -l https://www.google.com then ping -c 4 8.8.8.8 commands. So it generated traffic with all the details Account Id, srcaddr,dstaddr, srcport,dstport, protocol, byte,packets,start,end,action.
It captures meta data of the packets and traffic not the actual packet content unlike VPC Mirroring.

12. Troubleshooting and failure inspection
Experiment 4 — Route table troubleshooting
Scenario: An EC2 instance in Private App AZ-B cannot access the internet, but an instance in AZ-A can.
Diagnosis process
Step 1: Check NAT Gateway status
- Navigate to VPC → NAT Gateways.
- Verify that NAT Gateway B is in the Available state.
- Confirm that it is deployed in Public Subnet AZ-B.
- Verify that it has an Elastic IP associated with it.
Step 2: Check subnet association
- Navigate to VPC → Route Tables.
- Select private-app-az-b-rt.
- Verify that Private App Subnet AZ-B is associated with it.
Step 3: Check route table entries

Verify that the route table contains:
Destination	Target	Expected state
10.0.0.0/16	local	Active
0.0.0.0/0	NAT Gateway B	Active
S3 prefix list	S3 Gateway Endpoint	Active
The default route must point to NAT Gateway B, not NAT Gateway A.

Step 4: Check public subnet routing

Navigate to the route table associated with Public Subnet AZ-B.

Verify that it contains:

0.0.0.0/0 → Internet Gateway

Without this route, NAT Gateway B cannot reach the internet.

Step 5: Check Security Group

Verify that the EC2 security group permits outbound HTTPS traffic on TCP port 443.

Step 6: Check Network ACL

Since NACLs are stateless, verify that:
- Outbound traffic to the destination is allowed.
- Inbound return traffic on the appropriate ephemeral ports is allowed.
- No explicit deny rule blocks the traffic.
Step 7: Check DNS resolution

If the instance cannot access websites using domain names, check whether DNS resolution is working.

Test:
nslookup aws.amazon.com

Step 8: Test connectivity again

From the private EC2 instance:
curl -I --connect-timeout 10 https://aws.amazon.com

If the request succeeds, outbound internet connectivity has been restored.
Experiment 3 — NACL failure
Scenario: Outbound traffic is allowed, but the required inbound return traffic is denied.

Diagnosis:
1. The private EC2 instance initiates an HTTPS request to a server.
2. Outbound traffic leaves through the NAT Gateway.
3. The external server sends a response.
4. The response needs to reach the instance's ephemeral destination port.
5. If the inbound NACL blocks that port, the response is discarded.
6. The connection eventually times out.
Resolution: Allow the required inbound ephemeral port range in the NACL, while keeping the rules as restrictive as your architecture permits.
Experiment 1 — NAT Gateway failure
Scenario: Private App AZ-A loses its default route to NAT Gateway A.

Expected observations:
- Internet access from the private EC2 instance fails.
- S3 access can continue through the S3 Gateway Endpoint.
- Public subnet connectivity is unaffected.
Resolution: Restore the route:

0.0.0.0/0 → NAT Gateway A

Note: This experiment simulates a missing route, not an actual NAT Gateway outage.
Experiment 2 — Security Group failure
Scenario: Outbound HTTPS is removed from the EC2 Security Group.

Expected observations:
- New outbound HTTPS connections fail.
- Existing connections may behave differently depending on connection tracking.
- SSM connectivity may also be affected if its required outbound HTTPS path is blocked.
Resolution: Restore the required outbound HTTPS rule.

