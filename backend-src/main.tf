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
  plan   = "starter"
  region = "frankfurt"

  runtime_source = {
    native_runtime = {
      auto_deploy     = true
      branch          = "deploy"
      repo_url        = "https://github.com/Iliketrainshmm/softeng-volunteering"
      runtime         = "docker"
      docker_context  = "backend-src"
      dockerfile_path = "backend-src/Dockerfile"
    }
  }
}
