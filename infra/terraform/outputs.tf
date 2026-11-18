output "vpc_id" {
  description = "ID of the VPC."
  value       = aws_vpc.this.id
}

output "cluster_name" {
  description = "Name of the EKS cluster."
  value       = aws_eks_cluster.this.name
}

output "cluster_endpoint" {
  description = "Kubernetes API endpoint."
  value       = aws_eks_cluster.this.endpoint
}

output "ecr_repository_urls" {
  description = "Repository URL per service; push images here and reference them in k8s/kustomization.yaml."
  value       = { for name, repo in aws_ecr_repository.this : name => repo.repository_url }
}

output "configure_kubectl" {
  description = "Command that writes a kubeconfig entry for the cluster."
  value       = "aws eks update-kubeconfig --region ${var.region} --name ${aws_eks_cluster.this.name}"
}
