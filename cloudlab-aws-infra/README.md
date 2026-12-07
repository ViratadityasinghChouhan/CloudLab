# CloudLab – Separate AWS EC2 Infrastructure (Terraform + Ansible + Nagios)

This standalone folder deploys and monitors **CloudLab** on **AWS EC2** using **Terraform**, **Ansible**, and **Nagios** without modifying the core application code.

---

## Architecture

1. **Terraform (`terraform/`)**:
   - Provisions a VPC with 2 Public Subnets across 2 Availability Zones, Internet Gateway, and Security Groups (IMDSv2 enforced + encrypted gp3 EBS volumes).
   - Launches **AWS EC2 (`t3.micro`)** application server(s) (`enable_ha = false` launches 1 node to save cost; `enable_ha = true` launches 2 EC2 nodes across 2 AZs behind an Application Load Balancer).
   - Launches a dedicated **Nagios Monitoring EC2 (`t3.micro`)** node.
   - Auto-generates `ansible/inventory.ini` with live EC2 IPs.

2. **Ansible (`ansible/`)**:
   - Installs Python 3, virtualenv, Gunicorn, and Docker on the App EC2 instance(s).
   - Deploys CloudLab source code to `/opt/cloudlab`, builds `cloudlab-linux-lab:latest`, and runs CloudLab as a `systemd` service on port `5050`.
   - Deploys **Nagios Core** on the Nagios EC2 instance and renders `cloudlab.cfg` monitoring HTTP (`5050`), SSH (`22`), and host ping.

3. **Nagios (`nagios/`)**:
   - Monitors CloudLab uptime (`check_http` on `:5050`), SSH, and includes `check_cloudlab_labs.sh` for Docker daemon & active student container metrics.

---

## Step-by-Step Execution (Cost-Controlled)

### 1. Authenticate AWS CLI
```bash
aws login --profile cloudlab
eval "$(aws configure export-credentials --profile cloudlab --format env)"
```
*(Ensure you have an EC2 Key Pair in your chosen region, e.g., `ap-south-1`.)*

### 2. Provision AWS EC2 Infrastructure with Terraform
```bash
cd cloudlab-aws-infra/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars: set key_name, private_key_path, and allowed_ssh_cidr (e.g. YOUR_IP/32)

terraform init
terraform plan
terraform apply
```

### 3. Configure EC2 & Deploy CloudLab + Nagios via Ansible
Terraform automatically writes `cloudlab-aws-infra/ansible/inventory.ini`. Run:
```bash
cd ../ansible
# Set these from a password manager; never commit deployment secrets.
export CLOUDLAB_SECRET_KEY='<64+ character random secret>'
export CLOUDLAB_NAGIOS_ADMIN_PASSWORD='<32+ character random secret>'
ansible-playbook -i inventory.ini playbooks/deploy_cloudlab.yml
unset CLOUDLAB_SECRET_KEY CLOUDLAB_NAGIOS_ADMIN_PASSWORD
```
The CloudLab session key and Nagios dashboard password are required environment variables. Keep their values in a password manager so they can be reused for future deployments.

### 4. Verify Live App & Nagios Dashboard
- **CloudLab App**: `http://<EC2_PUBLIC_IP>:5050` (or ALB DNS if `enable_ha = true`)
- **Nagios Dashboard**: `http://<NAGIOS_EC2_IP>:8080` (User: `nagiosadmin`)

### 5. Cleanup (Avoid Unnecessary AWS Charges)
```bash
cd cloudlab-aws-infra/terraform
terraform destroy
```
