variable "project" {
  description = "Name prefix for every resource."
  type        = string
  default     = "still"
}

variable "environment" {
  description = "Deployment environment, used in names and tags."
  type        = string
  default     = "dev"
}

variable "region" {
  description = "AWS region."
  type        = string
  default     = "us-west-2"
}

variable "vpc_cidr" {
  description = "CIDR block of the VPC. Subnets are carved out of it as /20s."
  type        = string
  default     = "10.20.0.0/16"
}

variable "az_count" {
  description = "Number of availability zones to spread subnets across (EKS needs at least 2)."
  type        = number
  default     = 2

  validation {
    condition     = var.az_count >= 2 && var.az_count <= 4
    error_message = "az_count must be between 2 and 4."
  }
}

variable "kubernetes_version" {
  description = "EKS control plane version. Set this to a version EKS currently supports."
  type        = string
  default     = "1.34"
}

variable "cluster_public_access_cidrs" {
  description = "CIDRs allowed to reach the public Kubernetes API endpoint. Narrow this to your own IP."
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

variable "node_instance_types" {
  description = "Instance types for the managed node group. The backend loads a PyTorch model, so nodes need a few GiB of memory."
  type        = list(string)
  default     = ["t3.large"]
}

variable "node_desired_size" {
  description = "Desired number of worker nodes."
  type        = number
  default     = 2
}

variable "node_min_size" {
  description = "Minimum number of worker nodes."
  type        = number
  default     = 2
}

variable "node_max_size" {
  description = "Maximum number of worker nodes."
  type        = number
  default     = 4
}

variable "node_disk_size_gb" {
  description = "Root volume size of each worker node. The backend image is several GiB."
  type        = number
  default     = 50
}

variable "ecr_repositories" {
  description = "Image repositories to create, one per service built from this repo."
  type        = set(string)
  default     = ["backend", "frontend"]
}

variable "ecr_images_to_keep" {
  description = "Number of most recent images each repository retains."
  type        = number
  default     = 10
}
