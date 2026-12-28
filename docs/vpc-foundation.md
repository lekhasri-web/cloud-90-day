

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

- Data base private route table:
<img width="956" height="332" alt="image" src="https://github.com/user-attachments/assets/da4c5fe4-0cc4-4756-b926-64e5def813b3" />
Subnets associated with private database route table:
<img width="783" height="380" alt="image" src="https://github.com/user-attachments/assets/54476205-7a0e-482c-b29a-f1f61979b22b" />

- Application private route table:
<img width="958" height="336" alt="image" src="https://github.com/user-attachments/assets/1b5901a3-9a2d-405d-bd63-7801c8d98996" />
Subnets associated with private application route table:
<img width="785" height="377" alt="image" src="https://github.com/user-attachments/assets/13dff4aa-7a93-4f1f-bbaa-d8ee8d66aae7" />

6. S3 Gateway Endpoint details.

 <img width="778" height="376" alt="image" src="https://github.com/user-attachments/assets/cc2e8778-9f99-497b-8d98-ead13c389b3d" />


