output "cloudlab_app_public_ips" {
  description = "Public IPs of CloudLab EC2 application instances"
  value       = aws_instance.cloudlab_app[*].public_ip
}

output "cloudlab_direct_urls" {
  description = "Direct HTTP URLs for CloudLab EC2 instances"
  value       = [for ip in aws_instance.cloudlab_app[*].public_ip : "http://${ip}:${var.app_port}"]
}

output "cloudlab_ha_alb_url" {
  description = "Application Load Balancer URL (when enable_ha = true)"
  value       = var.enable_ha ? "http://${aws_lb.cloudlab[0].dns_name}" : "HA ALB disabled (single EC2 mode)"
}

output "nagios_dashboard_url" {
  description = "Nagios Core Monitoring Web UI URL"
  value       = "http://${aws_instance.nagios_monitor.public_ip}:8080"
}

output "next_step_ansible_command" {
  description = "Command to configure EC2 nodes and deploy CloudLab + Nagios via Ansible"
  value       = "cd ../ansible && ansible-playbook -i inventory.ini playbooks/deploy_cloudlab.yml"
}
