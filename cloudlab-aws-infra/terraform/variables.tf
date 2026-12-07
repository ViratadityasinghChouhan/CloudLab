variable "aws_region" {
  description = "AWS region to deploy CloudLab EC2 infrastructure"
  type        = string
  default     = "ap-south-1"
}

variable "aws_profile" {
  description = "AWS CLI profile name"
  type        = string
  default     = "cloudlab"
}

variable "project_name" {
  description = "Resource name prefix"
  type        = string
  default     = "cloudlab"
}

variable "instance_type" {
  description = "EC2 instance type (keep t3.micro / t2.micro to control AWS costs)"
  type        = string
  default     = "t3.micro"
}

variable "enable_ha" {
  description = "When true, launches 2 EC2 app nodes across 2 AZs behind an Application Load Balancer"
  type        = bool
  default     = false
}

variable "key_name" {
  description = "Existing AWS EC2 Key Pair name for SSH access and Ansible"
  type        = string
}

variable "private_key_path" {
  description = "Local path to the .pem private key used by Ansible (e.g. ~/.ssh/cloudlab-key.pem)"
  type        = string
  default     = "~/.ssh/cloudlab-key.pem"
}

variable "allowed_ssh_cidr" {
  description = "Your public IP/CIDR allowed for SSH (22) and Nagios UI (8080), e.g. 1.2.3.4/32"
  type        = string
}

variable "app_port" {
  description = "Port CloudLab Flask app listens on"
  type        = number
  default     = 5050
}
