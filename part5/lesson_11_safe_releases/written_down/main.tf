# The home of StayDesk, written down. Terraform compares this
# page with the cloud, and changes only what is different.
terraform {
  required_providers {
    google = { source = "hashicorp/google", version = "6.36.1" }
  }
}

variable "box" {}

resource "google_cloud_run_v2_service" "staydesk" {
  name     = "staydesk"
  location = "us-central1"
  template {
    scaling {
      min_instance_count = 1
      max_instance_count = 5
    }
    containers {
      image = var.box
      resources {
        limits = { cpu = "1", memory = "512Mi" }
      }
    }
  }
  lifecycle { # these four belong to the pipeline
    ignore_changes = [
      template[0].containers[0].image,
      traffic, client, client_version,
    ]
  }
}
