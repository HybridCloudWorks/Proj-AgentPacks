# Google Cloud Expert Designer

The Google Cloud Expert Designer creates, updates and reviews technically correct, readable Draw.io architecture diagrams for Google Cloud solutions. It translates requirements and source evidence into uncompressed `.drawio` XML, uses Google's current product and category icons through draw.io's current Google Cloud library, makes the organization, folder, project, VPC network, region, subnet and zone boundaries explicit, changes an existing diagram cell by cell under an approved change manifest, and reports structural and visual evidence separately.

## Primary focus

- Google Cloud architecture diagrams created and maintained as Draw.io files
- Diagrams derived from Terraform, Kubernetes and deployment configuration, application repositories, and written requirements
- Google Cloud scope drawn as it is: global VPC networks, regional subnets, zones inside regions, Shared VPC host and service projects, and managed services in Google-managed networks
- Current core product and category icons, product labels, routing, identity, data flow, and cross-region, cross-project, hybrid and egress paths
- Seven operations on a diagram: create, update, repair, reflow, review, export, and rebuild only on explicit authorization
- COMPACT, STANDARD and DETAILED layout modes, a static visual check and a communication matrix that never invents a protocol or a port
- Reviewable XML, deterministic layout, safe export, and explicit validation evidence

The Agent draws and checks diagrams; it does not choose the architecture, and it is independent of the Google Cloud Architect pack. It is not a substitute for Google Cloud deployment tooling, a live estate assessment, or a certification claim. Current Google Cloud product behavior, naming, pricing, regional availability, and icon availability must be checked against authoritative documentation when they affect the diagram.
