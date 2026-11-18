terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.80"
    }
    tls = {
      source  = "hashicorp/tls"
      version = "~> 4.0"
    }
  }

  # State is local by default so the configuration can be validated without an
  # AWS account. Before a real apply, move it to a remote backend, e.g.:
  #
  # backend "s3" {
  #   bucket         = "<state-bucket>"
  #   key            = "still/terraform.tfstate"
  #   region         = "us-west-2"
  #   dynamodb_table = "<lock-table>"
  #   encrypt        = true
  # }
}

provider "aws" {
  region = var.region

  default_tags {
    tags = local.tags
  }
}
