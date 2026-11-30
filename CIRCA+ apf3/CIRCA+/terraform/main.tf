terraform {
  required_version = ">= 1.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

resource "docker_network" "circa_network" {
  name = "circa-network"
}

resource "docker_container" "circa_container" {
  name  = "circa-plus-container"
  image = "circa-plus:latest"

  ports {
    internal = 5000
    external = 8080
  }

  networks_advanced {
    name = docker_network.circa_network.name
  }

  restart = "unless-stopped"
}
