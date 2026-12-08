# Google Cloud Visual Rules

## Where styles come from

draw.io's current Google Cloud library ("Google Cloud Platform <current year>", library ID `gcp3`) is the source of every Google Cloud icon style. `drawio-core-generation` and its provider reference decide which library is current and how boundaries nest, and the `diagram-validation-and-evidence` catalog lists every current name. Copy each icon style from the library: the editor's shape search, or `check_drawio.py --find "<product or category>"`. Never retype an icon style from memory or from this file.

Copy the full palette style: `shape=mxgraph.gcp3.<name>`, the `fillColor` (`#4285f4` for a core product, `#9aa0a6` for a category), `verticalLabelPosition=bottom;verticalAlign=top`, `aspect=fixed` and the rest. Change only the house typography (`fontFamily`, `fontSize`, `fontStyle`) and the geometry, keeping the palette's width-to-height ratio. Never recolour an icon.

Google's icon page (https://cloud.google.com/icons) is the authority for the icon set. The draw.io library is a copy of it, and community libraries of the same icons for draw.io are not Google-maintained.

## House boundary styles

The library has no boundary shapes. These are the pack's house styles; every boundary is a plain rectangle and a real container (`container=1;collapsible=0;recursiveResize=0`), with its label at the top left.

| Boundary | Stroke | Fill | Line | Label | Parent |
|---|---|---|---|---|---|
| Organization | `#5F6368` | none | solid | `Organization: <name>`, 14 px bold | the page |
| Folder | `#5F6368` | none | dashed | `Folder: <name>`, 14 px bold | organization or folder |
| Project | `#1A73E8` | none | solid | `Project: <name>`, 14 px bold; add `(host project)` or `(service project)` with Shared VPC | organization or folder, or the page when the hierarchy is out of scope |
| VPC network | `#188038` | none | solid | `VPC network: <name> (global)`, 14 px bold | its project |
| Region | `#5F6368` | `#F8F9FA` | dashed | `Region: <name>`, 12 px bold | a VPC network, or a project for a location-only frame |
| Subnet | `#188038` | `#E6F4EA` | solid | `Subnet: <name> (regional)` and its range when stated, 12 px bold | a region frame inside its VPC network |
| Zone | `#9AA0A6` | `#FFFFFF` | dashed | `Zone: <name>`, 12 px bold | a subnet for instances attached to it, or a region |

A full boundary style, for the project:

`rounded=0;whiteSpace=wrap;html=1;container=1;collapsible=0;recursiveResize=0;fillColor=none;strokeColor=#1A73E8;dashed=0;verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;fontColor=#1A73E8;fontFamily=Helvetica;fontSize=14;fontStyle=1;`

The other boundaries differ from it only in `fillColor`, `strokeColor`, `dashed`, `fontColor` and `fontSize`. The pack's skeleton template carries all of them.

The colours are house choices from Google's brand palette, not Google boundary shapes; say so in a legend when the audience may read them as official. An existing diagram that uses other boundary styles, including the `gcp2` zone colours, keeps them.

## Containment

- Nest organization > folder > project. A project has exactly one parent. Draw the billing account, when it matters, as a labelled neutral shape joined to its projects by a labelled edge: it is not a container of projects.
- A VPC network frame sits in its project and is never inside a region frame. One VPC network frame holds a region frame for every region the diagram shows.
- A subnet frame sits in exactly one region frame of its VPC network and is never inside a zone frame. A subnet spans its region's zones.
- A zone frame holds zonal resources only: a Compute Engine instance, a zonal managed instance group, a zonal disk, a zonal GKE cluster's nodes. Draw it inside the subnet its instances are attached to. A regional resource (Cloud NAT, Cloud Router, a regional managed instance group, a regional load balancer) is parented to the region frame.
- A global resource (a global external Application Load Balancer, Cloud DNS, Cloud CDN) is parented to the project, outside every region frame.
- A regional resource that is not in the VPC network (a Cloud Run service, a regional Cloud Storage bucket, a Cloud SQL instance reached through private services access) sits in a location-only region frame parented to the project, labelled so that a reader does not take it for part of the network.
- Shared VPC: the host project's frame holds the VPC network. Each service project's frame holds that project's resources, in location-only region and zone frames, and a labelled edge joins each resource to the host project's subnet. Never parent a service project's resource to the host project's subnet frame, and never draw a project frame inside another project frame.
- A VPC Service Controls perimeter, an organization policy and an IAM binding are not network containers. Draw a perimeter, when requested, as a `container=0` dashed outline around the projects it protects, or as a note.
- A frame used decoratively, such as a frame behind cross-cutting services, must set `container=0` explicitly and have no children. Parent the icons drawn over it to their real scope, and place them after the frame in the file so they draw on top.
- A firewall rule applies to instances by network, tag or service account. Draw it as a note or a labelled badge, never as a parent of subnets.

## Icons

- House icon size is the palette size scaled so that the longer side is 48 px, for every icon in the diagram, whatever its provider. The gcp3 palette default is about 50 px on the longer side, and many icons are not square.
- The product name is in the label of every icon, with an optional role in italics. For a category icon the product name is required, because several products share the icon.
- AWS and Azure components use their own provider's current library. Only custom applications, teams and third-party or on-premises systems get labelled neutral shapes.
- Gemini is a labelled neutral shape. For Vertex AI, label the icon with the name the user's own sources use; the shape is `mxgraph.gcp3.vertexai`.

## House style

- `fontFamily=Helvetica` for all text. Use sketch attributes only when the user explicitly asks for sketch mode.
- Title 30 px bold, subtitle 16 px, organization, folder, project and VPC network labels 14 px bold, region, subnet and zone labels 12 px bold, product labels 10 px, edge labels 11 px.
- Numbered step badges are 28x28 circles in `#1A73E8` with white text.
- When dark-mode compatibility is required, house elements (title, legend, badges, neutral shapes, boundaries) may use `light-dark()` colours. Leave library icon colours as the library sets them, and do not hardcode `mxGraphModel background`.
- Place external actors below the title block, outside the organization or project frame.

Google has changed its icon set and product names more than once. Recheck Google's icon page before adding a product that the installed library lacks, and record the gap rather than borrowing a nearby product's icon.
