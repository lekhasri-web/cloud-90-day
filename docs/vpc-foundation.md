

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
