# Only for the laptop: Terraform talks to small_cloud.py here.
# Without this file, it would talk to the real Google Cloud.
provider "google" {
  project                      = "my-project"
  access_token                 = "not-a-token"
  cloud_run_v2_custom_endpoint = "http://127.0.0.1:8140/v2/"
}
