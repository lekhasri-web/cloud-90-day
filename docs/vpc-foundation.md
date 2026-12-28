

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
| cloud-vpc-Application-rtb-ap-southeast-2b | `rtb-01addec01802dc339` | cloud-vpc-Application-ap-southeast-2b, cloud-vpc-Application-ap-southeast-2a | Local + vpc endpoint for s3 |
| cloud-vpc-Database-rtb-ap-southeast-2b | `rtb-0643300d0df7de74c` | cloud-vpc-Database-ap-southeast-2b, cloud-vpc-Database-ap-southeast-2a | Local + vpc endpoint for s3|

5. S3 Gateway Endpoint
Record:
- Endpoint ID : vpce-0221dee99c3702abe
- Endpoint type: Gateway
- Service: S3
- State: Available
- 
- S3 prefix list ID (pl-6ca54005)


6. Screenshots
Capture these five AWS console views:
1. VPC details.
2. All six subnets.
3. Internet Gateway details.
4. Route tables and their routes.
5. S3 Gateway Endpoint details.

