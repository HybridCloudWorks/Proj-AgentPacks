---
name: google-cloud-architecture-patterns
description: Model common Google Cloud patterns such as VPC and Shared VPC networking, serverless, GKE, event-driven systems, data platforms, hybrid connectivity, CI/CD, and multi-region designs honestly.
---

# Google Cloud Architecture Patterns

Use this Skill when a diagram needs a recognizable Google Cloud architecture pattern or a review of whether a pattern is represented honestly.

## Pattern checks

- VPC network: one global VPC network frame in its project, a region frame per region in use, subnets inside their region, and zone frames only where zonal resources are shown. Cloud Router and Cloud NAT are regional and sit in the region frame, not in a subnet or a zone. Firewall rules and policies belong to the network or the hierarchy; show them as a note or a governance layer, not as a box that traffic passes through.
- Shared VPC: a host project frame that holds the VPC network, and a frame per service project that holds that project's resources. Each service-project resource is joined to the host project's subnet by a labelled edge. Do not draw a service project's resources inside the host project's frame, and do not draw a second copy of the network in the service project.
- Connecting networks: VPC Network Peering joins two VPC networks and is not transitive. A Cloud VPN tunnel ends on a VPN gateway and a Cloud Interconnect VLAN attachment is regional; with dynamic routing each uses a Cloud Router in its region, so draw the gateway or attachment and the Cloud Router in that region frame and show a Cloud Router only when the source has one. Private Service Connect and private services access reach a producer or Google-managed network. Label each of these edges with what it is.
- Load balancing: a global external Application Load Balancer is a global resource at project level, outside every region frame, with an edge to each regional backend. A regional or internal load balancer sits in its region.
- Serverless: Cloud Run services and jobs and Cloud Run functions are regional and sit in a region frame outside the VPC network. Show Direct VPC egress or a Serverless VPC Access connector as a labelled edge to a labelled attachment shape inside the subnet frame, never to the frame itself, and only when the source configures it. Distinguish a synchronous request from an asynchronous delivery through Pub/Sub, Eventarc or Cloud Tasks.
- GKE: separate the Google-managed control plane from node pools, show whether the cluster is zonal or regional and Standard or Autopilot when the source says so, and show ingress, workload identity and managed dependencies. Do not treat every Kubernetes object as a Google Cloud resource.
- Managed instance groups: a zonal group sits in one zone frame; a regional group sits in the region frame with its zones named in the label or drawn as zone frames with instances.
- Data and analytics: show ingestion, stream or batch processing, storage, governance, serving and replication; distinguish data movement from query access. State each store's location type (zonal, regional, dual-region, multi-region). Cloud SQL high availability is a primary and a standby in two zones of one region; a cross-region read replica is a separate, labelled replication edge.
- CI/CD: show source, Cloud Build, Artifact Registry, Cloud Deploy, the deploying service account and the target projects; do not imply that a pipeline is a runtime dependency.
- Hybrid and multi-region: label routing, latency, failover authority, replication direction, active/active versus active/passive, and transfer boundaries. Do not imply that a global load balancer, Cloud DNS or Cloud CDN replicates data or moves database traffic.
- Security and governance: show the organization, folders, organization policies, IAM, service accounts, Cloud KMS, Secret Manager, VPC Service Controls and Cloud Audit Logs as governance or security layers when requested, not as generic clutter in every application diagram.

Use current Google Cloud reference architectures and the user's actual source evidence to adapt these patterns. Record deviations and unresolved assumptions. A pattern is a starting shape, not evidence: draw a component because the requirement or the source has it, never because the pattern usually does.
