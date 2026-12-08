---
name: google-cloud-icons-and-visual-language
description: Apply Google Cloud's current product and category icons from draw.io's current Google Cloud library (gcp3), product labels, boundary styles, typography, and visual conventions without distorting product meaning or implying false isolation.
---

# Google Cloud Icons and Visual Language

Use this Skill whenever a Google Cloud product, resource, project boundary, network scope, or Google Cloud visual style is shown.

`drawio-core-generation` decides which icon library is current and how boundaries nest. Its provider reference and the `diagram-validation-and-evidence` catalog are the source for every icon style. This Skill adds the pack's house style on top: sizes, typography, labels, boundaries, badges and the legend.

## Icons

- Google updated its product iconography in early 2025. The current set is small: 19 core product icons and 26 product category icons. draw.io's current library for it is "Google Cloud Platform <current year>" (library ID `gcp3`, shapes `mxgraph.gcp3.<name>`).
- Copy every Google Cloud icon style whole from that library, as `check_drawio.py --find "<product or category>"` from `diagram-validation-and-evidence` prints it. The catalog lists the library's own names, so search a core product by its name (`--find "Cloud SQL"`) and any other product by its category (`--find "Google Cloud Networking"` for Cloud NAT): a search for a product that has no icon of its own finds nothing. Keep `fillColor=#4285f4` on a core product icon and `fillColor=#9aa0a6` on a category icon: without it the icon draws incompletely. Change only the house typography and size. Never retype a style from memory, invent a shape name or recolour an icon.
- Use the core product icon when the product has one: AI Hypercomputer, AlloyDB, Anthos, Apigee, BigQuery, Cloud Run, Cloud SQL, Spanner, Cloud Storage, Compute Engine, Google Distributed Cloud, GKE, Hyperdisk, Looker, Mandiant, Google Security Operations, Security Command Center, Google Threat Intelligence and Vertex AI.
- Every other product uses the icon of its product category, and the label carries the product name: Cloud NAT, Cloud DNS and Cloud Load Balancing all draw the Networking icon, so the label is the only thing that tells them apart. A category icon without a product name in its label is a defect. The provider reference lists the category of common products; when a product is not listed there, confirm its category in Google's product icon guide and record the source.
- Gemini has no official icon. Draw it as a labelled neutral shape and record the choice. Never borrow the Vertex AI icon or a category icon for it.
- Confirm every name with `check_drawio.py --strict`. Legacy names (`mxgraph.gcp2.*`, `mxgraph.gcp.*`, the embedded "GCP Icons" images) and unknown names fail.
- Keep the palette's proportions. The library's icons are not all square, so the house size is the palette size scaled until the longer side is 48 px, for example 48x47.75 for Cloud Run and 34.95x48 for the Compute category; each icon has its own ratio, so take it from the catalog. Do not force an icon to 48x48: a stretched icon is a distorted icon, and `check_visual.py` reports it.
- Parent every icon directly to the boundary it really sits in. Do not rotate, crop or flip an icon, and do not use a Google Cloud icon to represent a custom application, team or generic component.

## Current and legacy icons

| Set | In draw.io | Use |
|---|---|---|
| Core product and category icons (2025 onwards) | "Google Cloud Platform <current year>" (`mxgraph.gcp3.*`) | All new work |
| Pre-2025 product icons and product cards | "Google Cloud Platform" (`mxgraph.gcp2.*`), also opened for the old ID `gcp` | Legacy: keep only in an existing diagram that the task does not ask to change |
| Legacy console icons | "GCP Icons", embedded SVG images | Legacy, the same |
| Oldest shapes | `mxgraph.gcp.*` | Legacy, the same |

Google's own icon page is the authority for which icons are current. A draw.io library, and any community library that repackages Google's icons for draw.io, is a convenience copy and not a Google-maintained source: check it against Google's page before relying on it, and do not embed images from a library that carries no licence or attribution.

## Other providers and non-cloud systems

AWS and Azure components use their own provider's current library, as `drawio-core-generation` describes, at the same house size. Only custom applications, teams and third-party or on-premises systems get labelled neutral shapes. Record any approximate mapping.

## Boundaries

The Google Cloud library has no boundary shapes, so every boundary is a plain labelled container in the house style: organization > folder > project, and inside a project VPC network > region > subnet > zone. A region frame that is not inside a VPC network frame is a location-only frame for regional resources outside the network. The exact styles are in the visual rules reference. A frame used decoratively sets `container=0` explicitly and has no children.

## Visual language

Use Helvetica, a professional title and subtitle, explicit flow direction, and a numbered step badge plus a right-hand legend for complex diagrams or seven or more primary products. Keep cross-cutting services such as IAM, Cloud Logging, Cloud Monitoring and Secret Manager visually distinct, and do not force them into the primary business flow unless they are part of the requested architecture.

Read [references/google-cloud-visual-rules.md](references/google-cloud-visual-rules.md) when drawing or checking Google Cloud boundaries, containment, typography or dark-mode behavior.

## Editing an existing diagram

In an UPDATE or REPAIR, as `drawio-core-generation` defines them, icon and style work is bounded by the approved change manifest.

- An added cell, and a cell whose icon the request corrects, takes its full style from the current library as above.
- A cell the manifest does not name keeps its style exactly, including a legacy `gcp2` icon, a product card, a recoloured icon and a hand-typed boundary style. Report it as a finding the diagram already had; do not modernize it.
- Correct an icon in an existing diagram as `drawio-visual-quality-and-preservation` describes, with one `set_style` edit of `drawio-xml-authoring` that leaves the cell's ID, label, geometry and edges as they were. Where the legacy icon and the current one have different proportions, a `set_geometry` edit for that cell is named in the manifest as well.
- Replacing legacy icons across a diagram is its own request, with every affected cell named in the manifest.
- `diff_drawio.py` in `diagram-validation-and-evidence` compares the result with the original and fails on any change the manifest does not cover.
