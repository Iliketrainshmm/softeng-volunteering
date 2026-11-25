terraform {
  required_providers {
    render = {
      source  = "render-oss/render"
      version = "~> 1.9"
    }
  }
}

provider "render" {}

resource "render_web_service" "backend" {
  name   = "softeng-volunteering-backend"
  plan   = "free"
  region = "frankfurt"

  runtime_source = {
    image = {
      image_url = "ghcr.io/iliketrainshmm/softeng-volunteering-backend:latest"
    }
  }
}
