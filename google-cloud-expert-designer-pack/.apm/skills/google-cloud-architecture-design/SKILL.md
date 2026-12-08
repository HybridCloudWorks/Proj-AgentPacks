---
name: google-cloud-architecture-design
description: Translate Google Cloud requirements and repository evidence into a diagram model of the resource hierarchy, networks, workloads, data, security and operations, separating observed resources, inferred relationships, design choices, and unresolved questions.
---

# Google Cloud Architecture Design

Use this Skill when the diagram represents Google Cloud architecture, whether the input is prose, Terraform, deployment configuration, Kubernetes manifests, or an application repository.

## Establish the model

Extract or clarify, and draw only what the task needs:

- Resource hierarchy: organization, folders, projects, and the billing account where it matters to the reader. Record which project owns each resource.
- Networking: VPC networks, subnets and their regions, Shared VPC host and service projects, VPC Network Peering, Cloud VPN, Cloud Interconnect, Cloud Router, Cloud NAT, firewall policies and rules, Cloud DNS, load balancers, and private connectivity (Private Google Access, private services access, Private Service Connect).
- Compute: Compute Engine instances, managed instance groups, GKE clusters and node pools, Cloud Run services and jobs, Cloud Run functions (formerly Cloud Functions).
- Data: Cloud SQL, Cloud Storage, BigQuery, Firestore, Spanner, Memorystore, and their location (zonal, regional, dual-region, multi-region or global).
- Security: IAM bindings, service accounts, organization policies, Secret Manager, Cloud KMS, VPC Service Controls perimeters.
- Operations: Cloud Monitoring, Cloud Logging, Cloud Audit Logs, backup, replication and disaster recovery.

Mark each relationship as `observed`, `inferred`, or `designed`. A resource declared in infrastructure code does not prove that its runtime traffic, DNS, IAM authorization, route or data relationship is configured correctly.

## Scope facts the model must keep

- A VPC network is a global resource of one project. It has no region. Never model it as a child of a region.
- A subnet is a regional resource of one VPC network. It spans every zone of its region. Never model it as a child of a zone.
- A zone belongs to one region. Zonal resources (a Compute Engine instance, a zonal managed instance group, a zonal GKE cluster, a zonal disk) sit in one zone. Regional resources (a regional managed instance group, a regional GKE cluster, a Cloud Run service, Cloud NAT, Cloud Router, a regional load balancer) sit in a region and in no single zone.
- Global resources (a global external Application Load Balancer, Cloud DNS, Cloud CDN, IAM) belong to the project and to no region. A multi-region or dual-region store, such as a multi-region Cloud Storage bucket or a multi-region Spanner configuration, has a location but is not tied to one region frame: draw it in the project with its location in the label.
- A project is an ownership, billing and IAM scope. It is not a network boundary, and two projects can share one network.
- Shared VPC: the host project owns the VPC network, its subnets, routes and firewall rules. A service project owns its own instances, clusters and services, and attaches them to subnets of the host project. Keep the two kinds of ownership apart: network ownership with the host project, resource ownership with the service project.
- A managed service reached by private IP (Cloud SQL through private services access, a service behind Private Service Connect) runs in a Google-managed network, not in the customer's subnet.
- An organization policy, an IAM binding and a VPC Service Controls perimeter are governance and access scopes, not packet paths.

Do not invent a containment or a communication relationship that the source does not support. When the source does not say which project, network, region or zone a resource is in, record the gap as an unresolved question and draw the resource at the narrowest scope that is known.

## Source-derived mode

Inventory files before drawing. For Terraform, use `google_*` and `google-beta` resources, modules, providers, references, outputs and backend context: `google_compute_network`, `google_compute_subnetwork` (its `region` and `network`), `google_compute_shared_vpc_host_project` and `google_compute_shared_vpc_service_project`, `google_compute_router`, `google_compute_router_nat`, `google_project` and `google_folder` (their `folder_id` and `org_id`), and each resource's `project`, `region`, `zone` or `location` argument. For Kubernetes manifests and Cloud Run or Cloud Build configuration, record what they deploy and where, and do not treat every Kubernetes object as a Google Cloud resource. Preserve unknown values such as variables without defaults, and flag relationships that need a deployment, Cloud Asset Inventory, audit logs or runtime evidence to confirm.

## Interactive design mode

Ask only questions that change the diagram or its scope: audience, workload flow, project and network model, regions, data sensitivity, availability target, connectivity to other networks, identity, and the required output. Offer a minimal diagram and optional security, reliability, observability and governance layers rather than drawing every possible Google Cloud product.

Never use a diagram to hide a design decision. Include a legend or notes for non-obvious routing, replication, IAM, project ownership, or cross-region, cross-project, hybrid and egress paths.
