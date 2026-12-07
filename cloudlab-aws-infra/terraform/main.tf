data "aws_availability_zones" "available" {
  state = "available"
}

data "aws_ami" "ubuntu_2404" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# --- VPC & Multi-AZ Public Networking ---
resource "aws_vpc" "cloudlab" {
  cidr_block           = "10.20.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name    = "${var.project_name}-vpc"
    Project = var.project_name
  }
}

resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.cloudlab.id
  tags   = { Name = "${var.project_name}-igw" }
}

resource "aws_subnet" "public" {
  count                   = 2
  vpc_id                  = aws_vpc.cloudlab.id
  cidr_block              = cidrsubnet(aws_vpc.cloudlab.cidr_block, 8, count.index + 1)
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = true

  tags = {
    Name = "${var.project_name}-public-az${count.index + 1}"
  }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.cloudlab.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }

  tags = { Name = "${var.project_name}-public-rt" }
}

resource "aws_route_table_association" "public" {
  count          = 2
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

# --- Security Groups ---
resource "aws_security_group" "app_sg" {
  name        = "${var.project_name}-app-sg"
  description = "Security group for CloudLab EC2 app servers"
  vpc_id      = aws_vpc.cloudlab.id

  ingress {
    description = "SSH from admin CIDR only"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.allowed_ssh_cidr]
  }

  ingress {
    description     = "Allow Nagios SSH health check"
    from_port       = 22
    to_port         = 22
    protocol        = "tcp"
    security_groups = [aws_security_group.nagios_sg.id]
  }

  ingress {
    description = "CloudLab Web Port"
    from_port   = var.app_port
    to_port     = var.app_port
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description     = "Allow Nagios ICMP health ping"
    from_port       = -1
    to_port         = -1
    protocol        = "icmp"
    security_groups = [aws_security_group.nagios_sg.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-app-sg" }
}

resource "aws_security_group" "nagios_sg" {
  name        = "${var.project_name}-nagios-sg"
  description = "Security group for Nagios monitoring EC2 server"
  vpc_id      = aws_vpc.cloudlab.id

  ingress {
    description = "SSH from admin CIDR only"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.allowed_ssh_cidr]
  }

  ingress {
    description = "Nagios Web Dashboard from admin CIDR"
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = [var.allowed_ssh_cidr]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${var.project_name}-nagios-sg" }
}

resource "aws_security_group" "alb_sg" {
  count       = var.enable_ha ? 1 : 0
  name        = "${var.project_name}-alb-sg"
  description = "Public HTTP access for HA Application Load Balancer"
  vpc_id      = aws_vpc.cloudlab.id

  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# --- EC2 Application Node(s) ---
resource "aws_instance" "cloudlab_app" {
  count                  = var.enable_ha ? 2 : 1
  ami                    = data.aws_ami.ubuntu_2404.id
  instance_type          = var.instance_type
  subnet_id              = aws_subnet.public[count.index % 2].id
  vpc_security_group_ids = [aws_security_group.app_sg.id]
  key_name               = var.key_name

  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = "required" # Enforce IMDSv2
  }

  root_block_device {
    volume_type = "gp3"
    volume_size = 20
    encrypted   = true
  }

  lifecycle {
    ignore_changes = [ami]
  }

  tags = {
    Name = "${var.project_name}-app-${count.index + 1}"
    Role = "cloudlab_app"
  }
}

# --- Optional HA Application Load Balancer ---
resource "aws_lb" "cloudlab" {
  count              = var.enable_ha ? 1 : 0
  name               = "${var.project_name}-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb_sg[0].id]
  subnets            = aws_subnet.public[*].id
}

resource "aws_lb_target_group" "cloudlab" {
  count    = var.enable_ha ? 1 : 0
  name     = "${var.project_name}-tg"
  port     = var.app_port
  protocol = "HTTP"
  vpc_id   = aws_vpc.cloudlab.id

  health_check {
    path                = "/"
    port                = tostring(var.app_port)
    healthy_threshold   = 2
    unhealthy_threshold = 3
    interval            = 30
  }
}

resource "aws_lb_target_group_attachment" "cloudlab" {
  count            = var.enable_ha ? 2 : 0
  target_group_arn = aws_lb_target_group.cloudlab[0].arn
  target_id        = aws_instance.cloudlab_app[count.index].id
  port             = var.app_port
}

resource "aws_lb_listener" "http" {
  count             = var.enable_ha ? 1 : 0
  load_balancer_arn = aws_lb.cloudlab[0].arn
  port              = 80
  protocol          = "HTTP"

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.cloudlab[0].arn
  }
}

# --- EC2 Nagios Monitoring Node ---
resource "aws_instance" "nagios_monitor" {
  ami                    = data.aws_ami.ubuntu_2404.id
  instance_type          = var.instance_type
  subnet_id              = aws_subnet.public[0].id
  vpc_security_group_ids = [aws_security_group.nagios_sg.id]
  key_name               = var.key_name

  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = "required" # Enforce IMDSv2
  }

  root_block_device {
    volume_type = "gp3"
    volume_size = 16
    encrypted   = true
  }

  lifecycle {
    ignore_changes = [ami]
  }

  tags = {
    Name = "${var.project_name}-nagios"
    Role = "nagios"
  }
}

# --- Auto-Generate Ansible Inventory from Live EC2 IPs ---
resource "local_file" "ansible_inventory" {
  filename = "${path.module}/../ansible/inventory.ini"
  content  = <<-EOT
    [cloudlab_app]
    %{for idx, inst in aws_instance.cloudlab_app~}
    app-${idx + 1} ansible_host=${inst.public_ip} private_ip=${inst.private_ip}
    %{endfor~}

    [nagios]
    nagios-1 ansible_host=${aws_instance.nagios_monitor.public_ip} private_ip=${aws_instance.nagios_monitor.private_ip}

    [all:vars]
    ansible_user=ubuntu
    ansible_ssh_private_key_file=${var.private_key_path}
    ansible_python_interpreter=/usr/bin/python3
    cloudlab_port=${var.app_port}
  EOT
}
