# Still on AWS: a VPC, an EKS cluster with one managed node group, and ECR
# repositories for the two images built from this repo.
#
#   vpc.tf  network (public + private subnets, single NAT gateway)
#   eks.tf  control plane, node group, IAM, OIDC provider, EBS CSI add-on
#   ecr.tf  image repositories
#
# Nothing here has been applied; see the README.

data "aws_availability_zones" "available" {
  state = "available"
}

locals {
  name = "${var.project}-${var.environment}"
  azs  = slice(data.aws_availability_zones.available.names, 0, var.az_count)

  tags = {
    Project     = var.project
    Environment = var.environment
    ManagedBy   = "terraform"
  }
}
